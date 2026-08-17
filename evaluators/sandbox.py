"""Minimal evaluator sandbox with explicit unsupported-control classification."""
from __future__ import annotations
from dataclasses import dataclass
import os, signal, subprocess, tempfile
from pathlib import Path
from golf.policy import Classification, HostCapabilities

@dataclass(frozen=True)
class SandboxResult:
    status: str
    classification: Classification
    returncode: int | None
    stdout: str
    stderr: str

class EvaluatorSandbox:
    def __init__(self, timeout_s: float = 5.0, capabilities: HostCapabilities | None = None):
        self.timeout_s = timeout_s; self.capabilities = capabilities or HostCapabilities.detect()
    def run(self, command: tuple[str, ...], cwd: str | Path) -> SandboxResult:
        if not self.capabilities.process_group or not self.capabilities.descendant_cleanup:
            return SandboxResult("unenforceable", Classification.UNENFORCEABLE, None, "", "process controls unavailable")
        try:
            process = subprocess.Popen(command, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, start_new_session=True)
            try: out, err = process.communicate(timeout=self.timeout_s)
            except subprocess.TimeoutExpired:
                os.killpg(process.pid, signal.SIGKILL); out, err = process.communicate(); return SandboxResult("timeout", Classification.CANONICAL, process.returncode, out, err)
            return SandboxResult("pass" if process.returncode == 0 else "fail", Classification.CANONICAL, process.returncode, out, err)
        except OSError as exc: return SandboxResult("infrastructure_failure", Classification.NON_CANONICAL, None, "", str(exc))
