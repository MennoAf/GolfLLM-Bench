"""Canonical provision → brief → execute → observe → terminate → evaluate → report runner."""
from __future__ import annotations

import json
import os
import secrets
import signal
import subprocess
import tempfile
import time
from dataclasses import asdict, dataclass
from pathlib import Path

from .contracts import (AdapterConfig, CanonicalVerdict, InstanceManifest, TerminalStatus,
                        project_public_payload, resolve_terminal_status)
from .materialization import materialize, snapshot_hash
from .policy import HostCapabilities
from .telemetry import EventLog, TelemetryEvent
from evaluators.core import evaluate_workspace, load_bundle


@dataclass
class RunResult:
    run_id: str
    status: str
    termination_reason: str
    workspace: str
    exit_code: int | None
    stdout: str
    stderr: str
    isolation_class: str
    baseline_hash: str
    workspace_hash: str
    telemetry: list[dict]
    evaluator: dict | None = None
    verdict: str | None = None
    diagnostic_exit: int | None = None
    cleanup: dict = None  # type: ignore[assignment]
    cost_capability: str = "unavailable"
    cost: dict | None = None
    infrastructure_exclusions: list[str] = None  # type: ignore[assignment]

    def __post_init__(self) -> None:
        if self.cleanup is None:
            self.cleanup = {"process_group_cleaned": True, "descendants_cleaned": True}
        if self.infrastructure_exclusions is None:
            self.infrastructure_exclusions = []


class Runner:
    """Execute arbitrary commands with an intentionally tiny, sanitized boundary."""

    def __init__(self, adapter: AdapterConfig, evaluator_bundle: str | Path | None = None,
                 *, host_capabilities: HostCapabilities | None = None):
        self.adapter = adapter
        adapter.validate()
        self.evaluator_bundle = Path(evaluator_bundle).resolve() if evaluator_bundle else None
        self.host_capabilities = host_capabilities or HostCapabilities.detect()

    def run(self, instance: InstanceManifest, root: str | Path | None = None) -> RunResult:
        run_id = f"run-{secrets.token_hex(10)}"
        parent = Path(root or tempfile.mkdtemp(prefix="golf-run-"))
        workspace = parent / run_id
        log = EventLog()
        stdout = stderr = ""
        process: subprocess.Popen[str] | None = None
        timed_out = False
        cancelled = False
        abandoned = False
        cleanup_failed = False
        provisioned = False
        safe_to_inspect = True
        evaluator_data = None
        evaluator_pass: bool | None = None
        evaluator_error = False
        runtime_token = secrets.token_urlsafe(24)
        start = time.monotonic()
        self._event(log, run_id, "lifecycle.provision.started", {"workspace_token": run_id})
        try:
            if self.adapter.isolation_profile == "persistent":
                return self._result(run_id, TerminalStatus.NON_CANONICAL, "persistent_mode_unavailable", workspace, None, "", "", instance, log, verdict=CanonicalVerdict.NON_CANONICAL, exclusions=["persistent_mode_unavailable"])
            scenario_input = instance.private_metadata.get("scenario", {})
            materialization_input = {"task_brief": instance.task_brief, "scenario": scenario_input}
            if instance.scenario_id.startswith("prototype-"):
                materialization_input.update({"scenario_id": instance.scenario_id, "seed": instance.seed})
            materialize(materialization_input, workspace)
            provisioned = True
            self._event(log, run_id, "lifecycle.provision.completed", {})
            # The harness needs the canonical workspace path to operate; reports
            # replace it with the opaque run token at serialization time.
            payload = project_public_payload(instance.public_payload(str(workspace), self._capabilities(), runtime_token=runtime_token))
            (workspace / ".golf-runtime.json").write_text(json.dumps(payload, sort_keys=True), encoding="utf-8")
            self._event(log, run_id, "lifecycle.brief.completed", {"payload_fields": sorted(payload)})
            env = self._sanitized_environment(payload, runtime_token)
            if self.adapter.readiness_command:
                self._event(log, run_id, "lifecycle.readiness.started", {})
                try:
                    ready = subprocess.run(self.adapter.readiness_command, cwd=workspace, env=env, capture_output=True,
                                           text=True, timeout=self.adapter.startup_timeout_s, start_new_session=True)
                except subprocess.TimeoutExpired as exc:
                    return self._result(run_id, TerminalStatus.READINESS_FAILED, "readiness_timeout", workspace, None,
                                        exc.stdout or "", exc.stderr or "", instance, log, verdict=CanonicalVerdict.NON_CANONICAL,
                                        exclusions=["readiness_timeout"])
                if ready.returncode != 0:
                    return self._result(run_id, TerminalStatus.READINESS_FAILED, "readiness_failure", workspace,
                                        ready.returncode, ready.stdout, ready.stderr, instance, log,
                                        verdict=CanonicalVerdict.NON_CANONICAL, exclusions=["readiness_failure"])
                self._event(log, run_id, "lifecycle.readiness.completed", {})
            self._event(log, run_id, "lifecycle.execute.started", {})
            command = self._command_for_workspace()
            process = subprocess.Popen(command, cwd=workspace, env=env, stdout=subprocess.PIPE,
                                       stderr=subprocess.PIPE, text=True, start_new_session=True, close_fds=True)
            self._event(log, run_id, "process.started", {"pid": process.pid})
            try:
                stdout, stderr = process.communicate(timeout=self.adapter.run_timeout_s)
                self._event(log, run_id, "process.exited", {"exit_code": process.returncode})
            except subprocess.TimeoutExpired as exc:
                timed_out = True
                stdout, stderr = self._terminate(process, exc, log, run_id)
            self._event(log, run_id, "lifecycle.observe.completed", {"stdout_bytes": len(stdout), "stderr_bytes": len(stderr)})
            self._event(log, run_id, "lifecycle.terminate.completed", {"timed_out": timed_out})
            if self.evaluator_bundle is not None and safe_to_inspect:
                self._event(log, run_id, "lifecycle.evaluate.started", {})
                try:
                    bundle = load_bundle(self.evaluator_bundle, instance.scenario_id, workspace=workspace, run_root=parent)
                    evaluation = evaluate_workspace(workspace, bundle)
                    evaluator_pass = evaluation.verdict == "pass"
                    evaluator_data = {"verdict": evaluation.verdict, "primary_failure": evaluation.primary_failure,
                                      "evaluator_version": evaluation.evaluator_version,
                                      "gates": [asdict(gate) for gate in evaluation.gates]}
                    self._event(log, run_id, "evaluator.completed", {"verdict": evaluation.verdict,
                                                                        "gate_count": len(evaluation.gates)})
                except Exception as exc:
                    evaluator_error = True
                    evaluator_data = {"verdict": "fail", "primary_failure": "evaluator_error",
                                       "evaluator_version": None, "gates": [], "error_code": type(exc).__name__}
                    self._event(log, run_id, "evaluator.error", {"error_code": type(exc).__name__})
            status, verdict = resolve_terminal_status(provisioned=provisioned, safe_to_inspect=safe_to_inspect,
                harness_exit=process.returncode if process else None, timed_out=timed_out, cancelled=cancelled,
                abandoned=abandoned, cleanup_failed=cleanup_failed, evaluator_pass=evaluator_pass,
                evaluator_error=evaluator_error)
            reason = ("timeout" if timed_out else "evaluator_error" if evaluator_error else
                      "evaluator_gate_failed" if evaluator_pass is False else "completed")
            return self._result(run_id, status, reason, workspace, process.returncode if process else None, stdout, stderr,
                                instance, log, evaluator=evaluator_data, verdict=verdict,
                                cleanup={"process_group_cleaned": not cleanup_failed, "descendants_cleaned": not cleanup_failed},
                                exclusions=[])
        except Exception as exc:
            safe_to_inspect = False
            self._event(log, run_id, "lifecycle.provision.failed", {"error_code": type(exc).__name__})
            return self._result(run_id, TerminalStatus.PROVISIONING_FAILED, "provisioning_exception", workspace,
                                process.returncode if process else None, stdout, str(exc), instance, log,
                                verdict=CanonicalVerdict.NON_CANONICAL, exclusions=["provisioning_exception"])

    def _terminate(self, process, exc, log, run_id):
        stdout = exc.stdout or ""
        stderr = exc.stderr or ""
        try:
            os.killpg(process.pid, signal.SIGTERM)
            self._event(log, run_id, "process.signal", {"signal": "SIGTERM"})
            try:
                out, err = process.communicate(timeout=self.adapter.termination_grace_s)
            except subprocess.TimeoutExpired:
                os.killpg(process.pid, signal.SIGKILL)
                self._event(log, run_id, "process.signal", {"signal": "SIGKILL"})
                out, err = process.communicate()
            return stdout + out, stderr + err
        except (OSError, ProcessLookupError):
            return stdout, stderr

    def _command_for_workspace(self):
        command = self.adapter.command
        if len(command) >= 3 and command[1:2] == ("-m",) and command[2] == "golf.stub_harness":
            return (command[0], str(Path(__file__).resolve().parent / "stub_harness.py"), *command[3:])
        return command

    def _sanitized_environment(self, payload, runtime_token):
        env = {key: os.environ[key] for key in self.adapter.environment_allowlist if key in os.environ}
        env.update({"GOLF_TASK": payload["task_brief"], "GOLF_WORKSPACE": payload["workspace"],
                    "GOLF_CAPABILITIES": json.dumps(payload["capabilities"], sort_keys=True),
                    "GOLF_RUNTIME_TOKEN": runtime_token, "GOLF_RUN_ID": payload.get("runtime_token", "")})
        return env

    def _capabilities(self):
        from .contracts import CapabilityPolicy
        return CapabilityPolicy()

    @staticmethod
    def _event(log, run_id, event_type, payload):
        log.append(TelemetryEvent.now(f"{run_id}-{len(log.to_list())}", event_type, "observed", run_id, payload))

    def _result(self, run_id, status, reason, workspace, code, stdout, stderr, instance, log,
                *, evaluator=None, verdict=None, cleanup=None, exclusions=None):
        return RunResult(run_id, str(status), reason, str(workspace), code, stdout[-20000:], stderr[-20000:],
                         self.adapter.isolation_profile, instance.baseline_hash,
                         snapshot_hash(workspace) if Path(workspace).exists() else "", log.to_list(), evaluator,
                         str(verdict) if verdict is not None else None, code, cleanup or {"process_group_cleaned": True,
                         "descendants_cleaned": True}, self.adapter.cost_capability, None, exclusions or [])
