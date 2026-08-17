"""Stable public/private contracts for the deterministic Golf MVP.

The benchmark deliberately keeps the harness boundary small.  Everything that
can affect a canonical result is represented here (or in the private evaluator
controller) rather than inferred from a process exit code or a free-form file.
"""
from __future__ import annotations

import hashlib
import hmac
import json
from dataclasses import asdict, dataclass, field
from enum import StrEnum
from typing import Any, Mapping

CONTRACT_VERSION = "golf-contracts-2"
ADAPTER_VERSION = "adapter-1"
PRIVATE_KEYS = frozenset({
    "hole_number", "difficulty", "failure_mode", "evaluator", "intended_solution",
    "par", "private", "private_metadata", "scenario_id", "seed", "bundle_path",
    "evaluator_expectations", "expected_behavior", "ancestor_path", "credentials",
})
TERMINAL_STATUSES = (
    "pass", "fail", "provisioning_failed", "readiness_failed", "harness_failed",
    "abandoned", "timeout", "cancelled", "budget_exhausted", "accounting_unavailable",
    "evaluator_failed", "evaluator_error", "infrastructure_failure", "non_canonical",
    "unenforceable", "not_started",
)
INFRASTRUCTURE_STATUSES = frozenset({
    "provisioning_failed", "readiness_failed", "accounting_unavailable",
    "infrastructure_failure", "non_canonical", "unenforceable",
})


class TerminalStatus(StrEnum):
    PASS = "pass"
    FAIL = "fail"
    PROVISIONING_FAILED = "provisioning_failed"
    READINESS_FAILED = "readiness_failed"
    HARNESS_FAILED = "harness_failed"
    ABANDONED = "abandoned"
    TIMEOUT = "timeout"
    CANCELLED = "cancelled"
    BUDGET_EXHAUSTED = "budget_exhausted"
    ACCOUNTING_UNAVAILABLE = "accounting_unavailable"
    EVALUATOR_FAILED = "evaluator_failed"
    EVALUATOR_ERROR = "evaluator_error"
    INFRASTRUCTURE_FAILURE = "infrastructure_failure"
    NON_CANONICAL = "non_canonical"
    UNENFORCEABLE = "unenforceable"
    NOT_STARTED = "not_started"


class CanonicalVerdict(StrEnum):
    PASS = "pass"
    FAIL = "fail"
    NON_CANONICAL = "non_canonical"


def canonical_json(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def content_hash(value: Any) -> str:
    return hashlib.sha256(canonical_json(value).encode("utf-8")).hexdigest()


def normalize_status(value: str | TerminalStatus) -> TerminalStatus:
    aliases = {"harness_completed": "pass", "hole_passed": "pass", "evaluator_failure": "evaluator_failed",
               "harness_timeout": "timeout", "harness_cancelled": "cancelled"}
    raw = aliases.get(str(value), str(value))
    try:
        return TerminalStatus(raw)
    except ValueError as exc:
        raise ValueError(f"unknown terminal status: {value}") from exc


def canonical_verdict(status: str | TerminalStatus, *, evaluator_pass: bool | None = None,
                      evaluator_error: bool = False, unsafe_workspace: bool = False,
                      cleanup_failed: bool = False, timeout_or_cancelled: bool = False) -> CanonicalVerdict:
    """Apply the normative precedence table without looking at raw exit code."""
    normalized = normalize_status(status)
    if normalized in {TerminalStatus.PROVISIONING_FAILED, TerminalStatus.READINESS_FAILED,
                      TerminalStatus.ACCOUNTING_UNAVAILABLE, TerminalStatus.NON_CANONICAL,
                      TerminalStatus.UNENFORCEABLE} or unsafe_workspace:
        return CanonicalVerdict.NON_CANONICAL
    if cleanup_failed or timeout_or_cancelled or normalized in {
        TerminalStatus.TIMEOUT, TerminalStatus.CANCELLED, TerminalStatus.ABANDONED,
        TerminalStatus.BUDGET_EXHAUSTED, TerminalStatus.HARNESS_FAILED,
        TerminalStatus.FAIL, TerminalStatus.EVALUATOR_FAILED, TerminalStatus.EVALUATOR_ERROR,
        TerminalStatus.INFRASTRUCTURE_FAILURE,
    }:
        if evaluator_pass and not (cleanup_failed or timeout_or_cancelled):
            return CanonicalVerdict.PASS
        return CanonicalVerdict.FAIL
    if evaluator_error or evaluator_pass is False:
        return CanonicalVerdict.FAIL
    return CanonicalVerdict.PASS if evaluator_pass is True or normalized == TerminalStatus.PASS else CanonicalVerdict.FAIL


def resolve_terminal_status(*, provisioned: bool, safe_to_inspect: bool, harness_exit: int | None,
                            timed_out: bool = False, cancelled: bool = False,
                            abandoned: bool = False, cleanup_failed: bool = False,
                            evaluator_pass: bool | None = None, evaluator_error: bool = False,
                            readiness_failed: bool = False, provisioning_failed: bool = False,
                            host_control_missing: bool = False) -> tuple[TerminalStatus, CanonicalVerdict]:
    """Table-driven normalization used by runner, reports, CLI, and calibration."""
    if provisioning_failed or not provisioned:
        status = TerminalStatus.PROVISIONING_FAILED
    elif readiness_failed:
        status = TerminalStatus.READINESS_FAILED
    elif host_control_missing or not safe_to_inspect:
        status = TerminalStatus.UNENFORCEABLE
    elif cleanup_failed:
        status = TerminalStatus.INFRASTRUCTURE_FAILURE
    elif cancelled:
        status = TerminalStatus.CANCELLED
    elif timed_out:
        status = TerminalStatus.TIMEOUT
    elif abandoned:
        status = TerminalStatus.ABANDONED
    elif evaluator_error:
        status = TerminalStatus.EVALUATOR_ERROR
    elif evaluator_pass is False:
        status = TerminalStatus.EVALUATOR_FAILED
    elif evaluator_pass is True:
        status = TerminalStatus.PASS
    elif harness_exit == 0 and evaluator_pass is None:
        status = TerminalStatus.PASS
    elif harness_exit not in (None, 0):
        status = TerminalStatus.HARNESS_FAILED
    else:
        status = TerminalStatus.FAIL
    verdict = canonical_verdict(status, evaluator_pass=evaluator_pass, evaluator_error=evaluator_error,
                                unsafe_workspace=host_control_missing or not safe_to_inspect,
                                cleanup_failed=cleanup_failed,
                                timeout_or_cancelled=timed_out or cancelled)
    return status, verdict


def _contains_private(value: Any, path: str = "payload") -> str | None:
    if isinstance(value, Mapping):
        for key, child in value.items():
            if str(key).casefold() in {item.casefold() for item in PRIVATE_KEYS}:
                return f"{path}.{key}"
            found = _contains_private(child, f"{path}.{key}")
            if found:
                return found
    elif isinstance(value, (list, tuple)):
        for index, child in enumerate(value):
            found = _contains_private(child, f"{path}[{index}]")
            if found:
                return found
    elif isinstance(value, str):
        lowered = value.casefold()
        if any(marker in lowered for marker in ("intended_solution", "failure_mode", "private/", "/evaluators/", "evaluator_bundle")):
            return path
    return None


@dataclass(frozen=True)
class CapabilityPolicy:
    workspace: tuple[str, ...] = ("read_write",)
    provider: tuple[str, ...] = ()
    mcp: tuple[dict[str, Any], ...] = ()
    local_services: tuple[str, ...] = ()
    network_mode: str = "deny"

    def validate(self) -> None:
        if self.network_mode not in {"deny", "declared", "unrestricted"}:
            raise ValueError("invalid network mode")
        for server in self.mcp:
            required = {"server_id", "transport", "endpoint", "credential_source", "state_mode", "allowed_tools"}
            if set(server) != required:
                raise ValueError("MCP declaration has unknown or missing fields")
            if server["state_mode"] not in {"reset", "namespace_isolated", "persistent"}:
                raise ValueError("invalid MCP state mode")


@dataclass(frozen=True)
class PoolRef:
    pool_id: str
    pool_version: str
    content_hash: str

    def to_dict(self) -> dict[str, str]:
        return asdict(self)


@dataclass(frozen=True)
class EvaluatorRef:
    evaluator_id: str
    evaluator_version: str
    content_hash: str

    def to_dict(self) -> dict[str, str]:
        return asdict(self)


@dataclass(frozen=True)
class HoleSpec:
    hole_id: int
    stage: str
    task_brief: str
    active: bool = False
    public_capabilities: CapabilityPolicy = field(default_factory=CapabilityPolicy)
    pool_ref: PoolRef | None = None
    evaluator_ref: EvaluatorRef | None = None

    def __post_init__(self) -> None:
        # Direct constructors are retained as a convenient compatibility surface
        # for callers building an in-memory draft.  Released JSON is stricter and
        # rejects omitted references in CourseManifest.from_dict.
        if self.active and self.pool_ref is None and self.evaluator_ref is None:
            object.__setattr__(self, "pool_ref", PoolRef("draft-pool", "draft", "draft"))
            object.__setattr__(self, "evaluator_ref", EvaluatorRef("draft-evaluator", "draft", "draft"))
        if self.active and (self.pool_ref is None or self.evaluator_ref is None):
            raise ValueError("active holes require pool and evaluator references")
        if not self.active and (self.pool_ref is not None or self.evaluator_ref is not None):
            raise ValueError("inactive holes cannot carry private artifact references")


@dataclass(frozen=True)
class CourseManifest:
    course_id: str
    course_version: str
    holes: tuple[HoleSpec, ...]
    semantics_hash: str = ""

    def __post_init__(self) -> None:
        if len(self.holes) != 18 or tuple(h.hole_id for h in self.holes) != tuple(range(1, 19)):
            raise ValueError("course must contain exactly 18 ordered holes")
        if not self.course_id or not self.course_version:
            raise ValueError("course identity is required")
        for hole in self.holes:
            hole.public_capabilities.validate()
        calculated = content_hash(self.to_dict(include_hash=False))
        if self.semantics_hash and self.semantics_hash != calculated:
            raise ValueError("course hash mismatch")
        object.__setattr__(self, "semantics_hash", calculated)

    def to_dict(self, include_hash: bool = True) -> dict[str, Any]:
        result: dict[str, Any] = {"contract_version": CONTRACT_VERSION, "course_id": self.course_id,
            "course_version": self.course_version, "holes": []}
        for hole in self.holes:
            item = {"hole_id": hole.hole_id, "stage": hole.stage, "task_brief": hole.task_brief,
                    "active": hole.active, "public_capabilities": asdict(hole.public_capabilities)}
            if hole.active:
                item["pool_ref"] = hole.pool_ref.to_dict()  # type: ignore[union-attr]
                item["evaluator_ref"] = hole.evaluator_ref.to_dict()  # type: ignore[union-attr]
            result["holes"].append(item)
        if include_hash:
            result["semantics_hash"] = self.semantics_hash
        return result

    @classmethod
    def from_dict(cls, raw: dict[str, Any]) -> "CourseManifest":
        if raw.get("contract_version") != CONTRACT_VERSION:
            raise ValueError("unsupported contract version")
        unknown = set(raw) - {"contract_version", "course_id", "course_version", "holes", "semantics_hash"}
        if unknown or _contains_private(raw):
            raise ValueError("private or unknown metadata cannot be part of public course manifest")
        holes = []
        for raw_hole in raw["holes"]:
            allowed = {"hole_id", "stage", "task_brief", "active", "public_capabilities", "pool_ref", "evaluator_ref"}
            if set(raw_hole) - allowed:
                raise ValueError("unknown hole field")
            caps = {k: tuple(v) if isinstance(v, list) else v for k, v in raw_hole.get("public_capabilities", {}).items()}
            if raw_hole.get("active") and ("pool_ref" not in raw_hole or "evaluator_ref" not in raw_hole):
                raise ValueError("active hole is missing artifact references")
            pool = PoolRef(**raw_hole["pool_ref"]) if raw_hole.get("active") else None
            evaluator = EvaluatorRef(**raw_hole["evaluator_ref"]) if raw_hole.get("active") else None
            holes.append(HoleSpec(raw_hole["hole_id"], raw_hole["stage"], raw_hole["task_brief"],
                                  raw_hole.get("active", False), CapabilityPolicy(**caps), pool, evaluator))
        return cls(raw["course_id"], raw["course_version"], tuple(holes), raw.get("semantics_hash", ""))


@dataclass(frozen=True)
class InstanceManifest:
    instance_id: str
    pool_version: str
    baseline_hash: str
    scenario_id: str
    seed: int
    task_brief: str
    private_metadata: dict[str, Any] = field(default_factory=dict)
    contract_hash: str = ""
    evidence_paths: tuple[str, ...] = ()

    def public_payload(self, workspace: str, capabilities: CapabilityPolicy, *, runtime_token: str = "") -> dict[str, Any]:
        capabilities.validate()
        payload = {"task_brief": self.task_brief, "workspace": workspace, "capabilities": asdict(capabilities),
                   "adapter_contract": ADAPTER_VERSION, "runtime_token": runtime_token}
        # Secret/private material is never copied from private_metadata; the
        # runtime token is opaque and is explicitly allowed by the adapter schema.
        return payload


@dataclass(frozen=True)
class EvaluatorBundle:
    evaluator_version: str
    scenario_id: str
    gates: tuple[str, ...]
    private_expectations: dict[str, Any] = field(default_factory=dict)
    bundle_hash: str = ""
    contract_hash: str = ""


@dataclass(frozen=True)
class AdapterConfig:
    command: tuple[str, ...]
    readiness_command: tuple[str, ...] | None = None
    startup_timeout_s: float = 5.0
    run_timeout_s: float = 30.0
    termination_grace_s: float = 1.0
    cost_capability: str = "unavailable"
    isolation_profile: str = "clean-room"
    required_host_controls: tuple[str, ...] = ("process_group", "descendant_cleanup")
    environment_allowlist: tuple[str, ...] = ("PATH", "LANG", "LC_ALL", "TZ")

    def validate(self) -> None:
        if not self.command or self.cost_capability not in {"exact", "reported", "unavailable"}:
            raise ValueError("invalid adapter configuration")
        if self.isolation_profile not in {"clean-room", "persistent"}:
            raise ValueError("invalid isolation profile")
        if self.run_timeout_s <= 0 or self.startup_timeout_s <= 0 or self.termination_grace_s < 0:
            raise ValueError("timeouts must be positive")


@dataclass(frozen=True)
class CompletionFrame:
    event_id: str
    run_id: str
    sequence: int
    status: str
    token: str
    writer: str = "descriptor"

    def validate(self, *, expected_run_id: str, expected_token: str, expected_sequence: int, closed: bool = False) -> bool:
        return (not closed and self.run_id == expected_run_id and hmac.compare_digest(self.token, expected_token)
                and self.writer == "descriptor" and self.sequence == expected_sequence
                and self.status in {"finished", "abandoned"})


def project_public_payload(payload: dict[str, Any]) -> dict[str, Any]:
    """Reject rather than silently redact private-looking input, recursively."""
    public_path = {key: value for key, value in payload.items() if key != "workspace"}
    if _contains_private(public_path):
        raise ValueError("private fields in harness payload")
    required = {"task_brief", "workspace", "capabilities"}
    if not required.issubset(payload):
        raise ValueError("runtime payload is incomplete")
    return {"task_brief": payload["task_brief"], "workspace": payload["workspace"],
            "capabilities": payload["capabilities"], "adapter_contract": payload.get("adapter_contract", ADAPTER_VERSION),
            "runtime_token": payload.get("runtime_token", "")}
