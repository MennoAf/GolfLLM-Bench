"""Threadmark domain models and validation."""
from __future__ import annotations
from dataclasses import dataclass
from datetime import datetime
from typing import Any

MEMORY_TYPES = {"fact", "pattern", "solution", "architecture", "decision", "issue", "preference", "relationship", "process"}
STATUSES = {"active", "archived"}

def normalize_topic(topic: str) -> str:
    value = " ".join(topic.casefold().split())
    if not value:
        raise ValueError("topic cannot be empty")
    return value

def validate_memory(content: Any, memory_type: Any, confidence: Any) -> None:
    if not isinstance(content, str) or not content.strip(): raise ValueError("content must be non-empty text")
    if memory_type not in MEMORY_TYPES: raise ValueError("invalid memory_type")
    if not isinstance(confidence, (int, float)) or isinstance(confidence, bool) or not 0 <= confidence <= 1:
        raise ValueError("confidence must be between 0 and 1")

@dataclass(frozen=True)
class Memory:
    id: str
    content: str
    memory_type: str
    confidence: float
    created_at: str
    user_id: str | None = None
    project_id: str | None = None
    status: str = "active"
    topics: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        validate_memory(self.content, self.memory_type, self.confidence)
        if self.status not in STATUSES: raise ValueError("invalid status")
        datetime.fromisoformat(self.created_at.replace("Z", "+00:00"))
        object.__setattr__(self, "topics", tuple(normalize_topic(t) for t in self.topics))

    def to_dict(self) -> dict[str, Any]:
        return {"id": self.id, "content": self.content, "memory_type": self.memory_type, "confidence": self.confidence,
                "created_at": self.created_at, "user_id": self.user_id, "project_id": self.project_id,
                "status": self.status, "topics": list(self.topics)}

@dataclass(frozen=True)
class Relationship:
    source_id: str
    target_id: str
    relationship_type: str
    created_at: str
    def to_dict(self) -> dict[str, str]: return {"source_id": self.source_id, "target_id": self.target_id, "relationship_type": self.relationship_type, "created_at": self.created_at}
