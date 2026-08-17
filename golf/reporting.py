"""Safe, versioned compact and detailed report serialization."""
from __future__ import annotations

import hashlib
import json
import re
from dataclasses import asdict, is_dataclass
from pathlib import Path
from typing import Any

from .contracts import CanonicalVerdict, content_hash, normalize_status

REPORT_VERSION = "golf-report-2"
_SECRET = re.compile(r"(?i)(api[_-]?key|token|secret|password)\s*[:=]\s*[^\s,]+")


def _redact(value: str) -> str:
    return _SECRET.sub(r"\1=[REDACTED]", value)[-20000:]


def report_for_run(result, *, course_version="course-1", pool_version="pool-1", evaluator_version="evaluator-1",
                   adapter_version="adapter-1", pricing_version="pricing-1"):
    data = asdict(result) if is_dataclass(result) else (dict(result) if isinstance(result, dict) else vars(result))
    status = normalize_status(data.get("status", "fail")).value
    verdict = data.get("verdict") or (CanonicalVerdict.PASS.value if status == "pass" else CanonicalVerdict.FAIL.value)
    run_token = data.get("run_id", "run-unknown")
    evaluator = data.get("evaluator")
    if evaluator:
        evaluator = {"verdict": evaluator.get("verdict"), "primary_failure": evaluator.get("primary_failure"),
                     "evaluator_version": evaluator.get("evaluator_version"),
                     "gates": [{key: gate.get(key) for key in ("name", "status", "reason_code", "evidence")} for gate in evaluator.get("gates", [])]}
    payload = {"report_version": REPORT_VERSION, "run_id": run_token, "status": status, "terminal_status": status,
        "verdict": verdict, "termination_reason": data.get("termination_reason"), "diagnostic_exit": data.get("diagnostic_exit", data.get("exit_code")),
        "course_version": course_version, "pool_version": pool_version, "evaluator_version": evaluator_version,
        "adapter_version": adapter_version, "pricing_version": pricing_version, "capability_score": 1 if verdict == "pass" else 0,
        "inference_cost_usd": (data.get("cost") or {}).get("cost_usd") if data.get("cost") else None,
        "cost_capability": data.get("cost_capability", "unavailable"),
        "cost_comparability": "exact" if data.get("cost_capability") == "exact" else "reported" if data.get("cost_capability") == "reported" else "unavailable",
        "cost_uncertainty": (data.get("cost") or {}).get("uncertainty", {"lower": 0.0, "upper": 0.0}),
        "isolation_class": data.get("isolation_class", "clean-room"),
        "workspace_token": run_token, "workspace_hash": data.get("workspace_hash", ""), "baseline_hash": data.get("baseline_hash", ""),
        "evaluator": evaluator, "telemetry": data.get("telemetry", []), "cleanup": data.get("cleanup", {}),
        "infrastructure_exclusions": data.get("infrastructure_exclusions", []),
        "diagnostic": {"stdout": _redact(data.get("stdout", "")), "stderr": _redact(data.get("stderr", ""))}}
    payload["artifact_hashes"] = {"course": content_hash({"course_version": course_version}),
        "pool": content_hash({"pool_version": pool_version}), "evaluator": content_hash({"evaluator_version": evaluator_version}),
        "baseline": payload["baseline_hash"], "adapter": content_hash({"adapter_version": adapter_version}),
        "pricing": content_hash({"pricing_version": pricing_version})}
    payload["report_hash"] = content_hash(payload)
    return payload


def compact_report(payload: dict[str, Any]) -> dict[str, Any]:
    return {key: payload[key] for key in ("report_version", "run_id", "course_version", "pool_version", "capability_score",
                                           "inference_cost_usd", "cost_capability", "cost_comparability", "isolation_class", "report_hash")}


def verify_report(payload: dict[str, Any]) -> bool:
    expected = payload.get("report_hash")
    return bool(expected) and expected == content_hash({key: value for key, value in payload.items() if key != "report_hash"})


def write_report(result, path: str | Path, **versions):
    payload = report_for_run(result, **versions)
    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.exists():
        existing = json.loads(destination.read_text(encoding="utf-8"))
        if existing != payload:
            raise ValueError("report path is write-once")
        return payload
    destination.write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")
    return payload
