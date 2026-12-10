
from copy import deepcopy
from typing import Protocol

from agentforge.core.exceptions import DuplicateMemoryError
from agentforge.memory.models import MemoryEntry, MemoryType


class MemoryStore(Protocol):
    """Interface implemented by memory storage backends."""

    def add(self, entry: MemoryEntry) -> None: ...

    def get(self, memory_id: str) -> MemoryEntry | None: ...

    def update(self, entry: MemoryEntry) -> None: ...

    def list_memories(
        self,
        memory_type: MemoryType | None = None,
        conversation_id: str | None = None,
        owner_id: str | None = None,
    ) -> list[MemoryEntry]: ...

    def delete(self, memory_id: str) -> bool: ...

    def clear(
        self,
        memory_type: MemoryType | None = None,
        conversation_id: str | None = None,
        owner_id: str | None = None,
    ) -> int: ...


class InMemoryMemoryStore:
    """Stores memories in application memory."""

    def __init__(self) -> None:
        self._memories: dict[str, MemoryEntry] = {}

    def add(self, entry: MemoryEntry) -> None:
        if entry.memory_id in self._memories:
            raise DuplicateMemoryError(
                f"Memory '{entry.memory_id}' already exists."
            )

        self._memories[entry.memory_id] = deepcopy(entry)

    def get(self, memory_id: str) -> MemoryEntry | None:
        entry = self._memories.get(memory_id)
        return deepcopy(entry) if entry else None

    def update(self, entry: MemoryEntry) -> None:
        if entry.memory_id not in self._memories:
            return

        self._memories[entry.memory_id] = deepcopy(entry)

    def list_memories(
        self,
        memory_type: MemoryType | None = None,
        conversation_id: str | None = None,
        owner_id: str | None = None,
    ) -> list[MemoryEntry]:
        return [
            deepcopy(entry)
            for entry in self._memories.values()
            if (
                memory_type is None
                or entry.memory_type == memory_type
            )
            and (
                conversation_id is None
                or entry.conversation_id == conversation_id
            )
            and (
                owner_id is None
                or entry.owner_id == owner_id
            )
        ]

    def delete(self, memory_id: str) -> bool:
        return self._memories.pop(memory_id, None) is not None

    def clear(
        self,
        memory_type: MemoryType | None = None,
        conversation_id: str | None = None,
        owner_id: str | None = None,
    ) -> int:
        matching = [
            memory_id
            for memory_id, entry in self._memories.items()
            if (
                memory_type is None
                or entry.memory_type == memory_type
            )
            and (
                conversation_id is None
                or entry.conversation_id == conversation_id
            )
            and (
                owner_id is None
                or entry.owner_id == owner_id
            )
        ]

        for memory_id in matching:
            del self._memories[memory_id]

        return len(matching)
