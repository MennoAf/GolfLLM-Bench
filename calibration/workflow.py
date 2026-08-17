"""Deterministic calibration aggregation and expansion gate."""
from __future__ import annotations
import hashlib, json
from dataclasses import dataclass
from pathlib import Path

SCHEMA = "calibration-2"
EXCLUSION_TAXONOMY = "terminal-status-1"
PROTOTYPES = {"prototype-investigation", "prototype-verification", "prototype-recovery"}

def _canonical(payload): return json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
def artifact_hash(payload): return hashlib.sha256(_canonical({k: v for k, v in payload.items() if k != "artifact_hash"}).encode()).hexdigest()

def aggregate(runs: list[dict], *, course_version: str, pool_version: str, evaluator_version: str, reviewer: str,
              verdict: str = "pending", scenario_seeds: dict[str, list[int]] | None = None,
              decision_timestamp: str | None = None) -> dict:
    scenario_seeds = scenario_seeds or {}
    meaningful = [run for run in runs if run.get("status") not in {"provisioning_failed", "readiness_failed", "accounting_unavailable", "infrastructure_failure", "non_canonical", "unenforceable"}]
    passes = sum(run.get("verdict") == "pass" for run in meaningful)
    failures: dict[str, int] = {}
    for run in meaningful:
        category = run.get("failure_mode") or run.get("primary_failure") or "none"
        failures[category] = failures.get(category, 0) + 1
    payload = {"schema": SCHEMA, "calibration_scope": "threadmark-three-prototype-mvp",
      "course_version": course_version, "pool_version": pool_version, "evaluator_version": evaluator_version,
      "run_class": "deterministic-stub", "runs": len(runs), "meaningful_runs": len(meaningful),
      "pass_rate": passes / len(meaningful) if meaningful else 0.0,
      "successful_run_costs": [run.get("cost_usd") for run in meaningful if run.get("verdict") == "pass" and run.get("cost_usd") is not None],
      "failure_distribution": failures, "variance": run_variance(meaningful),
      "rework_diagnostics": {"retries": sum(run.get("retries", 0) for run in meaningful)}, "model_harness_sensitivity": {},
      "infrastructure_exclusions": len(runs) - len(meaningful), "exclusion_taxonomy_version": EXCLUSION_TAXONOMY,
      "scenario_seeds": scenario_seeds, "scenario_ids": sorted(PROTOTYPES),
      "observed_intended_evidence": [run.get("evidence_path") for run in meaningful if run.get("evidence_path")],
      "run_report_hashes": [run.get("report_hash") for run in runs if run.get("report_hash")],
      "reviewer": reviewer, "decision_timestamp": decision_timestamp, "reviewer_verdict": verdict}
    payload["artifact_hash"] = artifact_hash(payload); return payload

def run_variance(runs):
    values = [float(run.get("cost_usd")) for run in runs if run.get("cost_usd") is not None]
    if len(values) < 2: return 0.0
    mean = sum(values) / len(values); return sum((value - mean) ** 2 for value in values) / len(values)

def write_artifact(path: str | Path, artifact: dict) -> None:
    path = Path(path); expected = artifact_hash(artifact)
    if artifact.get("artifact_hash") != expected: raise ValueError("invalid calibration hash")
    if path.exists():
        existing = json.loads(path.read_text(encoding="utf-8"))
        if existing != artifact: raise ValueError("calibration artifact is write-once")
        return
    path.parent.mkdir(parents=True, exist_ok=True); path.write_text(json.dumps(artifact, sort_keys=True, indent=2), encoding="utf-8")

def validate_expansion(path: str | Path, *, course_version: str, pool_version: str, evaluator_version: str) -> bool:
    artifact = json.loads(Path(path).read_text(encoding="utf-8"))
    if artifact.get("artifact_hash") != artifact_hash(artifact):
        return False
    if artifact.get("schema") != SCHEMA or artifact.get("reviewer_verdict") != "approved":
        return False
    if set(artifact.get("scenario_ids", ())) != PROTOTYPES:
        return False
    if not artifact.get("reviewer") or not artifact.get("decision_timestamp"):
        return False
    seeds = artifact.get("scenario_seeds", {})
    if set(seeds) != PROTOTYPES or not all(seeds[name] for name in PROTOTYPES):
        return False
    return (artifact.get("course_version"), artifact.get("pool_version"), artifact.get("evaluator_version")) == (course_version, pool_version, evaluator_version)
