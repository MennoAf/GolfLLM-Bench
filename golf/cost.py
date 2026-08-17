"""Protocol-backed inference accounting and exact budget guards."""
from __future__ import annotations

import json
import os
import secrets
import threading
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

COST_SCHEMA = "cost-channel-1"


@dataclass(frozen=True)
class CostEvent:
    event_id: str
    run_id: str
    cost_usd: float
    provider: str = "unknown"
    model: str = "unknown"
    tokens: int = 0
    authority: str = "observed"
    late: bool = False

    def __post_init__(self):
        if self.cost_usd < 0 or self.tokens < 0:
            raise ValueError("cost and tokens cannot be negative")
        if self.authority not in {"observed", "reported", "derived"}:
            raise ValueError("invalid cost authority")


class CostChannel:
    """Append-only JSONL protocol; only this trusted writer can seal exact runs."""

    def __init__(self, run_id: str, path: str | Path, capability: str = "exact", token: str | None = None):
        if capability not in {"exact", "reported", "unavailable"}:
            raise ValueError("invalid cost capability")
        self.run_id = run_id
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.capability = capability
        self.token = token or secrets.token_urlsafe(24)
        self.events: dict[str, dict[str, Any]] = {}
        self.reservations: dict[str, float] = {}
        self.reserved = self.completed = 0.0
        self.sequence = 0
        self.closed = False
        self.non_exact_reason: str | None = None
        self._lock = threading.RLock()

    def _write(self, frame: dict[str, Any]) -> None:
        with self.path.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(frame, sort_keys=True) + "\n")
            stream.flush()
            os.fsync(stream.fileno())

    def _frame(self, kind: str, **fields) -> dict[str, Any]:
        self.sequence += 1
        return {"schema": COST_SCHEMA, "event_id": f"{self.run_id}-{self.sequence}", "sequence": self.sequence,
                "kind": kind, "run_id": self.run_id, "authority": "observed", "timestamp": time.time(), **fields}

    def reserve(self, request_id: str, amount: float | None, provider: str, model: str) -> bool:
        with self._lock:
            self._guard(provider, model, request_id)
            if request_id in self.reservations:
                return True
            amount = 1.0 if amount is None else float(amount)
            if amount < 0:
                raise ValueError("reservation cannot be negative")
            self.reservations[request_id] = amount
            self.reserved += amount
            self._write(self._frame("reserve", request_id=request_id, estimate_or_cap=amount, provider=provider, model=model))
            return True

    def commit(self, request_id: str, actual_cost: float, tokens: int, provider: str, model: str) -> bool:
        with self._lock:
            self._guard(provider, model, request_id)
            if request_id in self.events:
                return False
            if request_id not in self.reservations:
                self.non_exact_reason = "unknown_request"
                raise ValueError("commit for unknown request")
            amount = float(actual_cost)
            if amount < 0 or tokens < 0:
                raise ValueError("invalid commit")
            if amount > self.reservations[request_id]:
                self.non_exact_reason = "commit_exceeds_reservation"
                raise ValueError("commit exceeds active reservation")
            self.events[request_id] = {"cost_usd": amount, "tokens": tokens, "provider": provider, "model": model}
            self.completed += amount
            self.reserved -= self.reservations.pop(request_id)
            self._write(self._frame("commit", request_id=request_id, actual_cost=amount, tokens=tokens, provider=provider, model=model))
            return True

    def release(self, request_id: str, unused_amount: float, provider: str, model: str) -> bool:
        with self._lock:
            self._guard(provider, model, request_id)
            if request_id not in self.reservations:
                return False
            unused = float(unused_amount)
            if unused < 0 or unused > self.reservations[request_id]:
                raise ValueError("invalid release")
            self.reserved -= unused
            self.reservations.pop(request_id)
            self._write(self._frame("release", request_id=request_id, unused_amount=unused, provider=provider, model=model))
            return True

    def abort(self, request_id: str, reason: str, provider: str, model: str) -> bool:
        with self._lock:
            self._guard(provider, model, request_id)
            self.reservations.pop(request_id, None)
            self._write(self._frame("abort", request_id=request_id, reason=reason, provider=provider, model=model))
            return True

    def close(self) -> None:
        with self._lock:
            if self.closed:
                return
            if self.reservations:
                self.non_exact_reason = "in_flight_requests"
            self.closed = True
            self._write(self._frame("close"))

    def _guard(self, provider, model, request_id):
        if self.closed:
            raise ValueError("cost channel is closed")
        if not provider or not model or not request_id:
            raise ValueError("provider, model, and request_id are required")
        if self.capability == "unavailable":
            raise RuntimeError("cost accounting unavailable")

    @property
    def exact(self) -> bool:
        return self.capability == "exact" and self.closed and not self.non_exact_reason and not self.reservations

    def uncertainty(self) -> dict[str, float]:
        if self.capability == "exact" and self.exact:
            return {"lower": self.completed, "upper": self.completed}
        return {"lower": self.completed, "upper": self.completed + self.reserved}


class CostLedger:
    """Compatibility facade over the protocol channel's accounting semantics."""
    def __init__(self, capability: str = "unavailable"):
        self.capability = capability
        self.events: dict[str, CostEvent] = {}
        self.reserved = 0.0
        self.completed = 0.0
        self.channel: CostChannel | None = None

    @property
    def comparable(self):
        return self.capability != "unavailable"

    @property
    def classification(self):
        return {"exact": "enforceable", "reported": "best_effort_uncertain", "unavailable": "non_comparable"}[self.capability]

    def add(self, event: CostEvent) -> bool:
        if self.capability == "unavailable" or event.event_id in self.events:
            return False
        self.events[event.event_id] = event
        self.reserved = max(0.0, self.reserved - event.cost_usd)
        self.completed += event.cost_usd
        return True

    def uncertainty(self) -> dict[str, float]:
        if self.capability == "exact":
            return {"lower": self.completed, "upper": self.completed}
        if self.capability == "reported":
            return {"lower": self.completed, "upper": self.completed + self.reserved}
        return {"lower": 0.0, "upper": 0.0}


class CourseBudget:
    def __init__(self, budget_usd: float | None, ledger: CostLedger):
        if budget_usd is not None and budget_usd < 0:
            raise ValueError("budget must be non-negative")
        self.budget_usd = budget_usd
        self.ledger = ledger
        self.completed_holes = 0
        self.exhausted = False
        self.preflight_failed = budget_usd is not None and ledger.capability == "unavailable"

    def can_start(self, estimate: float = 0.0) -> bool:
        if self.budget_usd is None:
            return True
        if self.preflight_failed or self.exhausted:
            return False
        return self.ledger.completed + self.ledger.reserved + estimate <= self.budget_usd

    def reserve(self, amount: float) -> None:
        if not self.can_start(amount):
            self.exhausted = True
            raise RuntimeError("budget exhausted")
        self.ledger.reserved += amount

    def finish_hole(self, success: bool) -> None:
        if success:
            self.completed_holes += 1

    def report(self) -> dict[str, Any]:
        return {"budget_usd": self.budget_usd, "completed_holes": self.completed_holes, "exhausted": self.exhausted,
                "preflight_failed": self.preflight_failed, "cost_capability": self.ledger.capability,
                "classification": self.ledger.classification, "uncertainty": self.ledger.uncertainty()}
