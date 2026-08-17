"""Append-only, schema-versioned telemetry with event-id deduplication."""
from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

TELEMETRY_SCHEMA = "telemetry-2"


@dataclass(frozen=True)
class TelemetryEvent:
    event_id: str
    event_type: str
    authority: str
    occurred_at: str
    run_id: str
    payload: dict[str, Any] = field(default_factory=dict)
    schema_version: str = TELEMETRY_SCHEMA

    def __post_init__(self) -> None:
        if self.authority not in {"observed", "reported", "derived"}:
            raise ValueError("invalid telemetry authority")
        if not self.event_id or not self.event_type or not self.run_id:
            raise ValueError("telemetry identity is required")
        datetime.fromisoformat(self.occurred_at.replace("Z", "+00:00"))

    @classmethod
    def now(cls, event_id: str, event_type: str, authority: str, run_id: str,
            payload: dict[str, Any] | None = None) -> "TelemetryEvent":
        return cls(event_id, event_type, authority, datetime.now(timezone.utc).isoformat(), run_id, payload or {})


class EventLog:
    def __init__(self, path: str | Path | None = None) -> None:
        self._events: dict[str, TelemetryEvent] = {}
        self.path = Path(path) if path else None
        if self.path:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            self.path.touch(exist_ok=True)

    def append(self, event: TelemetryEvent) -> bool:
        if event.event_id in self._events:
            return False
        self._events[event.event_id] = event
        if self.path:
            with self.path.open("a", encoding="utf-8") as stream:
                stream.write(json.dumps(asdict(event), sort_keys=True) + "\n")
                stream.flush()
        return True

    def events(self) -> tuple[TelemetryEvent, ...]:
        return tuple(sorted(self._events.values(), key=lambda e: (e.occurred_at, e.event_id)))

    def to_list(self) -> list[dict[str, Any]]:
        return [asdict(event) for event in self.events()]
