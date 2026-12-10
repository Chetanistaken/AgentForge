
from datetime import UTC, datetime

from agentforge.core.exceptions import (
    MemoryNotFoundError,
    MemoryValidationError,
)
from agentforge.memory.models import MemoryEntry, MemoryType
from agentforge.memory.retrieval import (
    KeywordMemoryRetriever,
    MemoryMatch,
)
from agentforge.memory.store import MemoryStore


class MemoryManager:
    """Coordinates memory storage and retrieval."""

    def __init__(
        self,
        store: MemoryStore,
        retriever: KeywordMemoryRetriever | None = None,
    ) -> None:
        self.store = store
        self.retriever = retriever or KeywordMemoryRetriever()

    def remember(
        self,
        content: str,
        memory_type: MemoryType = MemoryType.LONG_TERM,
        conversation_id: str | None = None,
        metadata: dict[str, str] | None = None,
        owner_id: str | None = None,
    ) -> MemoryEntry:
        entry = MemoryEntry(
            content=content,
            memory_type=memory_type,
            conversation_id=conversation_id,
            owner_id=owner_id,
            metadata=metadata or {},
        )

        self.store.add(entry)
        return entry

    def get(self, memory_id: str) -> MemoryEntry:
        entry = self.store.get(memory_id)

        if entry is None:
            raise MemoryNotFoundError(
                f"Memory '{memory_id}' was not found."
            )

        return entry

    def recall(
        self,
        query: str,
        memory_type: MemoryType | None = None,
        conversation_id: str | None = None,
        owner_id: str | None = None,
        limit: int = 5,
    ) -> list[MemoryMatch]:
        if limit < 1:
            raise MemoryValidationError("Limit must be at least 1.")

        memories = self.store.list_memories(
            memory_type=memory_type,
            conversation_id=conversation_id,
            owner_id=owner_id,
        )

        return self.retriever.retrieve(query, memories, limit)

    def update(
        self,
        memory_id: str,
        content: str | None = None,
        metadata: dict[str, str] | None = None,
    ) -> MemoryEntry:
        entry = self.get(memory_id)

        if content is not None:
            if not content.strip():
                raise MemoryValidationError(
                    "Memory content cannot be empty."
                )
            entry.content = content

        if metadata is not None:
            entry.metadata = metadata

        entry.updated_at = datetime.now(UTC)
        self.store.update(entry)

        return entry

    def forget(self, memory_id: str) -> None:
        if not self.store.delete(memory_id):
            raise MemoryNotFoundError(
                f"Memory '{memory_id}' was not found."
            )

    def clear(
        self,
        memory_type: MemoryType | None = None,
        conversation_id: str | None = None,
        owner_id: str | None = None,
    ) -> int:
        return self.store.clear(
            memory_type=memory_type,
            conversation_id=conversation_id,
            owner_id=owner_id,
        )

    def get_conversation_context(
        self,
        conversation_id: str,
        limit: int = 20,
    ) -> list[MemoryEntry]:
        if not conversation_id.strip():
            raise MemoryValidationError(
                "Conversation ID cannot be empty."
            )

        if limit < 1:
            raise MemoryValidationError("Limit must be at least 1.")

        entries = self.store.list_memories(
            memory_type=MemoryType.SHORT_TERM,
            conversation_id=conversation_id,
        )

        entries.sort(key=lambda entry: entry.created_at)

        return entries[-limit:]
