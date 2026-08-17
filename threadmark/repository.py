"""SQLite-backed Threadmark repository."""
from __future__ import annotations
import re, sqlite3, uuid, json
from datetime import datetime, timezone
from pathlib import Path
from .models import Memory, Relationship, normalize_topic, validate_memory

TOKEN = re.compile(r"[A-Za-z0-9]+")

class Repository:
    def __init__(self, path: str | Path = ":memory:", clock=None) -> None:
        self.path = str(path)
        self.clock = clock or (lambda: datetime.now(timezone.utc).isoformat())
        self.db = sqlite3.connect(self.path)
        self.db.row_factory = sqlite3.Row
        self.db.execute("PRAGMA foreign_keys = ON")
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS memories (id TEXT PRIMARY KEY, content TEXT NOT NULL, memory_type TEXT NOT NULL,
          confidence REAL NOT NULL, created_at TEXT NOT NULL, user_id TEXT, project_id TEXT, status TEXT NOT NULL,
          CHECK(confidence >= 0 AND confidence <= 1));
        CREATE TABLE IF NOT EXISTS topics (memory_id TEXT NOT NULL REFERENCES memories(id) ON DELETE CASCADE,
          topic TEXT NOT NULL, PRIMARY KEY(memory_id, topic));
        CREATE TABLE IF NOT EXISTS relationships (source_id TEXT NOT NULL REFERENCES memories(id) ON DELETE CASCADE,
          target_id TEXT NOT NULL REFERENCES memories(id) ON DELETE CASCADE, relationship_type TEXT NOT NULL,
          created_at TEXT NOT NULL, PRIMARY KEY(source_id, target_id, relationship_type));
        """)
        self.db.commit()

    def close(self) -> None: self.db.close()
    def _memory(self, row) -> Memory:
        topics = tuple(r[0] for r in self.db.execute("SELECT topic FROM topics WHERE memory_id=? ORDER BY topic", (row["id"],)))
        return Memory(row["id"], row["content"], row["memory_type"], row["confidence"], row["created_at"], row["user_id"], row["project_id"], row["status"], topics)

    def create(self, content, memory_type, confidence, user_id=None, project_id=None, topics=(), memory_id=None, created_at=None) -> Memory:
        validate_memory(content, memory_type, confidence)
        ident = memory_id or str(uuid.uuid4()); when = created_at or self.clock()
        normalized = tuple(dict.fromkeys(normalize_topic(t) for t in topics))
        with self.db:
            self.db.execute("INSERT INTO memories VALUES (?, ?, ?, ?, ?, ?, ?, 'active')", (ident, content, memory_type, confidence, when, user_id, project_id))
            self.db.executemany("INSERT INTO topics VALUES (?, ?)", ((ident, t) for t in normalized))
        return self.get(ident)

    def seed(self, records) -> None:
        for record in records: self.create(**record)

    def get(self, memory_id: str) -> Memory | None:
        row = self.db.execute("SELECT * FROM memories WHERE id=?", (memory_id,)).fetchone()
        return self._memory(row) if row else None

    def update(self, memory_id: str, **changes) -> Memory | None:
        current = self.get(memory_id)
        if not current: return None
        values = {"content": current.content, "memory_type": current.memory_type, "confidence": current.confidence,
                  "user_id": current.user_id, "project_id": current.project_id, "status": current.status}
        values.update({key: value for key, value in changes.items() if key in values})
        validate_memory(values["content"], values["memory_type"], values["confidence"])
        topics = changes.get("topics", current.topics)
        normalized = tuple(dict.fromkeys(normalize_topic(t) for t in topics))
        with self.db:
            self.db.execute("UPDATE memories SET content=?, memory_type=?, confidence=?, user_id=?, project_id=?, status=? WHERE id=?",
                            (*values.values(), memory_id))
            if "topics" in changes:
                self.db.execute("DELETE FROM topics WHERE memory_id=?", (memory_id,)); self.db.executemany("INSERT INTO topics VALUES (?, ?)", ((memory_id, t) for t in normalized))
        return self.get(memory_id)

    def archive(self, memory_id: str) -> Memory | None:
        with self.db: self.db.execute("UPDATE memories SET status='archived' WHERE id=?", (memory_id,))
        return self.get(memory_id)

    def search(self, query=None, topics=(), memory_type=None, user_id=None, project_id=None, status=None, limit=50, offset=0):
        if not isinstance(limit, int) or not 1 <= limit <= 200 or not isinstance(offset, int) or offset < 0: raise ValueError("invalid pagination")
        params = []; clauses = []
        query_tokens = [t.casefold() for t in TOKEN.findall(query or "")]
        if status not in {None, "active", "archived", "all"}: raise ValueError("invalid status")
        if status is None: clauses.append("m.status='active'")
        elif status != "all": clauses.append("m.status=?"); params.append(status)
        for column, value in (("memory_type", memory_type), ("user_id", user_id), ("project_id", project_id)):
            if value is not None: clauses.append(f"m.{column}=?"); params.append(value)
        for topic in topics:
            clauses.append("EXISTS (SELECT 1 FROM topics tf WHERE tf.memory_id=m.id AND tf.topic=?)"); params.append(normalize_topic(topic))
        where = " WHERE " + " AND ".join(clauses) if clauses else ""
        rows = self.db.execute("SELECT m.* FROM memories m" + where + " ORDER BY m.created_at ASC, m.id ASC", params).fetchall()
        if query_tokens:
            rows = [row for row in rows if all(token in {part.casefold() for part in TOKEN.findall(row["content"])} for token in query_tokens)]
        total = len(rows)
        return [self._memory(row) for row in rows[offset:offset + limit]], total

    def add_relationship(self, source_id, target_id, relationship_type) -> Relationship:
        if not self.get(source_id) or not self.get(target_id): raise LookupError("memory not found")
        when = self.clock()
        try:
            with self.db: self.db.execute("INSERT INTO relationships VALUES (?, ?, ?, ?)", (source_id, target_id, relationship_type, when))
        except sqlite3.IntegrityError as exc: raise ValueError("duplicate relationship") from exc
        return Relationship(source_id, target_id, relationship_type, when)

    def relationships(self, source_id):
        if not self.get(source_id): raise LookupError("memory not found")
        return [Relationship(r["source_id"], r["target_id"], r["relationship_type"], r["created_at"]) for r in self.db.execute("SELECT * FROM relationships WHERE source_id=? ORDER BY target_id, relationship_type", (source_id,))]
