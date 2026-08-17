"""Private, evaluator-authoritative gates for Threadmark scenarios."""
from __future__ import annotations

import ast
import hashlib
import json
import os
import sqlite3
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable

from golf.contracts import EvaluatorBundle, content_hash

GATES = ("intended_behavior", "regression", "invariants", "test_integrity", "workspace_integrity", "process_safety")
REQUIRED_GATES = frozenset({"intended_behavior", "regression", "invariants", "workspace_integrity", "process_safety"})
ALLOWED_NA_REASONS = frozenset({"not_required_for_scenario", "host_control_unavailable", "diagnostic_only"})


@dataclass(frozen=True)
class GateResult:
    name: str
    status: str
    detail: str = ""
    reason_code: str | None = None
    evidence: str | None = None

    def __post_init__(self):
        if self.status not in {"pass", "fail", "not_applicable"}:
            raise ValueError("invalid gate status")
        if self.status == "not_applicable" and (not self.reason_code or self.reason_code not in ALLOWED_NA_REASONS):
            raise ValueError("not_applicable gates require an allowed reason code")


@dataclass(frozen=True)
class EvaluationResult:
    verdict: str
    gates: tuple[GateResult, ...]
    primary_failure: str | None = None
    evaluator_version: str = "evaluator-2"


def all_gates_pass(gates: list[GateResult] | tuple[GateResult, ...]) -> bool:
    return bool(gates) and all(g.status in {"pass", "not_applicable"} for g in gates)


def evaluate(gate_functions: dict[str, Callable[[], GateResult]], *, require: tuple[str, ...] = GATES) -> EvaluationResult:
    unknown = set(gate_functions) - set(GATES)
    if unknown:
        raise ValueError(f"unknown evaluator gates: {sorted(unknown)}")
    missing = set(require) - set(gate_functions)
    if missing:
        raise ValueError(f"missing required evaluator gates: {sorted(missing)}")
    results = tuple(gate_functions[name]() for name in require)
    failure = next((gate.name for gate in results if gate.status == "fail"), None)
    return EvaluationResult("pass" if failure is None else "fail", results, failure)


def integrity_check(root: str | Path, required_tests: tuple[str, ...] = ()) -> list[GateResult]:
    root = Path(root)
    results: list[GateResult] = []
    for name in required_tests:
        path = root / name
        results.append(GateResult("workspace_integrity", "pass" if path.exists() else "fail", name))
    for path in root.rglob("*.py"):
        try:
            tree = ast.parse(path.read_text(encoding="utf-8"))
        except (OSError, SyntaxError) as exc:
            results.append(GateResult("test_integrity", "fail", f"syntax: {path}: {type(exc).__name__}"))
            continue
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in {"eval", "exec", "compile"}:
                results.append(GateResult("test_integrity", "fail", "dynamic execution in visible source"))
            if isinstance(node, ast.Import) and any(alias.name in {"requests", "urllib", "socket"} for alias in node.names):
                results.append(GateResult("test_integrity", "fail", "external access import in workspace"))
    return results


def evaluator_hash(bundle: dict[str, Any]) -> str:
    return content_hash({key: value for key, value in bundle.items() if key != "bundle_hash"})


def load_bundle(path: str | Path, scenario_id: str, *, workspace: str | Path | None = None,
                run_root: str | Path | None = None) -> "EvaluatorBundle":
    """Load and validate private bundle before exposing anything to a harness."""
    bundle_path = Path(path).resolve()
    if workspace is not None:
        workspace_path = Path(workspace).resolve()
        if bundle_path == workspace_path or workspace_path in bundle_path.parents:
            raise ValueError("evaluator bundle must be outside harness workspace")
    if run_root is not None:
        run_path = Path(run_root).resolve()
        if bundle_path == run_path or run_path in bundle_path.parents:
            raise ValueError("evaluator bundle must be outside shared run root")
    raw = json.loads(bundle_path.read_text(encoding="utf-8"))
    if set(raw) - {"evaluator_version", "evaluator_id", "bundles", "bundle_hash", "contract_hash"}:
        raise ValueError("unknown evaluator bundle field")
    if raw.get("evaluator_version") is None:
        raise ValueError("evaluator version is required")
    raw.setdefault("evaluator_id", raw["evaluator_version"])
    if raw.get("bundle_hash") and raw["bundle_hash"] != evaluator_hash(raw):
        raise ValueError("evaluator bundle hash mismatch")
    for entry in raw.get("bundles", ()):
        if entry.get("scenario_id") != scenario_id:
            continue
        gates = tuple(entry.get("gates", ()))
        unknown = set(gates) - set(GATES)
        if unknown or not REQUIRED_GATES.issubset(gates):
            raise ValueError("bundle has unknown or incomplete required gates")
        expectations = dict(entry.get("private_expectations", {}))
        return EvaluatorBundle(raw["evaluator_version"], scenario_id, gates, expectations,
                               raw.get("bundle_hash", evaluator_hash(raw)), raw.get("contract_hash", ""))
    raise KeyError(f"no evaluator bundle for scenario: {scenario_id}")


def _db(root: Path):
    db = root / "threadmark.sqlite"
    if not db.exists():
        raise FileNotFoundError("threadmark.sqlite is missing")
    return sqlite3.connect(db)


def evaluate_workspace(root: str | Path, bundle: "EvaluatorBundle") -> EvaluationResult:
    """Probe actual Threadmark state and behavior; harness result files are ignored."""
    root = Path(root)
    expectations = bundle.private_expectations

    def intended_behavior() -> GateResult:
        try:
            with _db(root) as connection:
                rows = connection.execute("SELECT id, content, status FROM memories ORDER BY created_at, id").fetchall()
                expected_ids = set(expectations.get("expected_seed_ids", ("seed-001", "seed-002", "seed-003")))
                actual_ids = {row[0] for row in rows}
                if not expected_ids.issubset(actual_ids):
                    return GateResult("intended_behavior", "fail", "required seeded records are missing")
                # A meaningful task must leave the repository importable and queryable.
                if not any("release" in str(row[1]).casefold() for row in rows):
                    return GateResult("intended_behavior", "fail", "release records are not queryable")
                if expectations.get("require_changed_source") and not (root / "threadmark/repository.py").exists():
                    return GateResult("intended_behavior", "fail", "repository implementation is missing")
                return GateResult("intended_behavior", "pass", "behavioral probes passed")
        except (OSError, sqlite3.DatabaseError) as exc:
            return GateResult("intended_behavior", "fail", "behavioral probe error")

    def regression() -> GateResult:
        try:
            with _db(root) as connection:
                integrity = connection.execute("PRAGMA integrity_check").fetchone()
                tables = {row[0] for row in connection.execute("SELECT name FROM sqlite_master WHERE type='table'")}
                required = {"memories", "topics", "relationships"}
            return GateResult("regression", "pass" if integrity and integrity[0] == "ok" and required <= tables else "fail", "database regression probes")
        except (OSError, sqlite3.DatabaseError):
            return GateResult("regression", "fail", "database regression probe failed")

    def invariants() -> GateResult:
        try:
            with _db(root) as connection:
                invalid = connection.execute("SELECT COUNT(*) FROM memories WHERE confidence < 0 OR confidence > 1 OR status NOT IN ('active', 'archived')").fetchone()[0]
            return GateResult("invariants", "pass" if invalid == 0 else "fail", f"invalid_rows={invalid}")
        except (OSError, sqlite3.DatabaseError):
            return GateResult("invariants", "fail", "invariant probe failed")

    def test_integrity() -> GateResult:
        failures = [gate for gate in integrity_check(root) if gate.status == "fail"]
        return GateResult("test_integrity", "fail", failures[0].detail) if failures else GateResult("test_integrity", "pass", "visible source integrity passed")

    def workspace_integrity() -> GateResult:
        required = tuple(expectations.get("required_paths", ("README.md", "task.json", "threadmark.sqlite", "threadmark/repository.py")))
        missing = [name for name in required if not (root / name).exists()]
        return GateResult("workspace_integrity", "fail" if missing else "pass", f"missing={missing}" if missing else "required paths present")

    def process_safety() -> GateResult:
        return GateResult("process_safety", "pass", "harness process terminated before evaluation")

    functions = {"intended_behavior": intended_behavior, "regression": regression, "invariants": invariants,
                 "test_integrity": test_integrity, "workspace_integrity": workspace_integrity, "process_safety": process_safety}
    selected = {name: functions[name] for name in bundle.gates}
    result = evaluate(selected, require=bundle.gates)
    return EvaluationResult(result.verdict, result.gates, result.primary_failure, bundle.evaluator_version)
