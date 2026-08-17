"""Immutable released manifest registry and serialization helpers."""
from __future__ import annotations
from dataclasses import dataclass
from pathlib import Path
import json
from .contracts import CourseManifest, content_hash

@dataclass(frozen=True)
class ReleasedManifest:
    manifest_id: str
    kind: str
    version: str
    payload: dict
    payload_hash: str

    @classmethod
    def create(cls, manifest_id: str, kind: str, version: str, payload: dict) -> "ReleasedManifest":
        return cls(manifest_id, kind, version, payload, content_hash(payload))

    def verify(self) -> None:
        if content_hash(self.payload) != self.payload_hash:
            raise ValueError("released manifest content hash mismatch")

class ManifestRegistry:
    def __init__(self) -> None:
        self._released: dict[str, ReleasedManifest] = {}

    def publish(self, manifest: ReleasedManifest) -> ReleasedManifest:
        manifest.verify()
        existing = self._released.get(manifest.manifest_id)
        if existing and (existing.payload_hash != manifest.payload_hash or existing.version != manifest.version):
            raise ValueError("released manifest IDs are immutable")
        self._released.setdefault(manifest.manifest_id, manifest)
        return self._released[manifest.manifest_id]

    def get(self, manifest_id: str) -> ReleasedManifest:
        try: manifest = self._released[manifest_id]
        except KeyError as exc: raise KeyError("unknown released manifest") from exc
        manifest.verify(); return manifest

def write_released(path: str | Path, manifest: ReleasedManifest) -> None:
    path = Path(path)
    if path.exists():
        old = json.loads(path.read_text(encoding="utf-8")); old_manifest = ReleasedManifest(**old); old_manifest.verify()
        if old_manifest.payload_hash != manifest.payload_hash: raise ValueError("published manifest path is write-once")
        return
    manifest.verify(); path.parent.mkdir(parents=True, exist_ok=True); path.write_text(json.dumps(manifest.__dict__, sort_keys=True, indent=2), encoding="utf-8")

def load_course(path: str | Path) -> CourseManifest:
    raw = json.loads(Path(path).read_text(encoding="utf-8")); return CourseManifest.from_dict(raw)


def validate_references(course: CourseManifest, pools: dict[tuple[str, str], ReleasedManifest],
                        evaluators: dict[tuple[str, str], ReleasedManifest]) -> None:
    """Validate active hole references by immutable ID/version/hash."""
    for hole in course.holes:
        if not hole.active:
            if hole.pool_ref or hole.evaluator_ref:
                raise ValueError("inactive hole carries artifact reference")
            continue
        assert hole.pool_ref and hole.evaluator_ref
        pool = pools.get((hole.pool_ref.pool_id, hole.pool_ref.pool_version))
        evaluator = evaluators.get((hole.evaluator_ref.evaluator_id, hole.evaluator_ref.evaluator_version))
        if pool is None or pool.payload_hash != hole.pool_ref.content_hash:
            raise ValueError(f"pool reference mismatch for hole {hole.hole_id}")
        if evaluator is None or evaluator.payload_hash != hole.evaluator_ref.content_hash:
            raise ValueError(f"evaluator reference mismatch for hole {hole.hole_id}")
