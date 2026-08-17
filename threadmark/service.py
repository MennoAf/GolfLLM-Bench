"""Threadmark service facade used by the HTTP layer and evaluators."""
from .repository import Repository

class ThreadmarkService:
    def __init__(self, repository: Repository): self.repository = repository
    def create_memory(self, data): return self.repository.create(data["content"], data["memory_type"], data["confidence"], data.get("user_id"), data.get("project_id"), data.get("topics", ()))
    def list_memories(self, **filters): return self.repository.search(**filters)
    def patch_memory(self, memory_id, data): return self.repository.update(memory_id, **data)
