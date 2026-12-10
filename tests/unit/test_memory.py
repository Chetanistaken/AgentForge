
from datetime import UTC

import pytest

from agentforge.core.exceptions import (
    DuplicateMemoryError,
    MemoryNotFoundError,
    MemoryStorageError,
    MemoryValidationError,
)
from agentforge.memory import (
    InMemoryMemoryStore,
    JSONMemoryStore,
    KeywordMemoryRetriever,
    MemoryEntry,
    MemoryManager,
    MemoryType,
)


def make_memory(
    content: str = "Python is my preferred programming language.",
    memory_type: MemoryType = MemoryType.LONG_TERM,
    conversation_id: str | None = None,
    memory_id: str = "memory-1",
) -> MemoryEntry:
    return MemoryEntry(
        memory_id=memory_id,
        content=content,
        memory_type=memory_type,
        conversation_id=conversation_id,
    )


# MemoryEntry tests


def test_memory_entry_creation() -> None:
    entry = make_memory()

    assert entry.content == "Python is my preferred programming language."
    assert entry.memory_type == MemoryType.LONG_TERM
    assert entry.memory_id == "memory-1"


def test_memory_entry_rejects_empty_content() -> None:
    with pytest.raises(MemoryValidationError):
        make_memory(content="   ")


def test_short_term_memory_requires_conversation_id() -> None:
    with pytest.raises(MemoryValidationError):
        make_memory(memory_type=MemoryType.SHORT_TERM)


def test_short_term_memory_accepts_conversation_id() -> None:
    entry = make_memory(
        memory_type=MemoryType.SHORT_TERM,
        conversation_id="conversation-1",
    )

    assert entry.conversation_id == "conversation-1"


def test_memory_entry_uses_utc_timestamps() -> None:
    entry = make_memory()

    assert entry.created_at.tzinfo == UTC
    assert entry.updated_at.tzinfo == UTC


# In-memory storage tests


def test_in_memory_store_add_and_get() -> None:
    store = InMemoryMemoryStore()
    entry = make_memory()

    store.add(entry)

    retrieved = store.get(entry.memory_id)

    assert retrieved is not None
    assert retrieved.content == entry.content


def test_in_memory_store_rejects_duplicate_ids() -> None:
    store = InMemoryMemoryStore()
    entry = make_memory()

    store.add(entry)

    with pytest.raises(DuplicateMemoryError):
        store.add(entry)


def test_in_memory_store_returns_independent_copies() -> None:
    store = InMemoryMemoryStore()
    entry = make_memory()
    entry.metadata["category"] = "development"

    store.add(entry)

    retrieved = store.get(entry.memory_id)
    assert retrieved is not None

    retrieved.metadata["category"] = "modified"

    stored = store.get(entry.memory_id)
    assert stored is not None
    assert stored.metadata["category"] == "development"


def test_in_memory_store_filters_by_type() -> None:
    store = InMemoryMemoryStore()

    store.add(make_memory(memory_id="long-1"))
    store.add(
        make_memory(
            memory_id="short-1",
            memory_type=MemoryType.SHORT_TERM,
            conversation_id="conversation-1",
        )
    )

    results = store.list_memories(memory_type=MemoryType.SHORT_TERM)

    assert len(results) == 1
    assert results[0].memory_id == "short-1"


def test_in_memory_store_filters_by_conversation() -> None:
    store = InMemoryMemoryStore()

    store.add(
        make_memory(
            memory_id="first",
            memory_type=MemoryType.SHORT_TERM,
            conversation_id="conversation-1",
        )
    )
    store.add(
        make_memory(
            memory_id="second",
            memory_type=MemoryType.SHORT_TERM,
            conversation_id="conversation-2",
        )
    )

    results = store.list_memories(conversation_id="conversation-1")

    assert len(results) == 1
    assert results[0].memory_id == "first"


def test_in_memory_store_delete() -> None:
    store = InMemoryMemoryStore()
    store.add(make_memory())

    assert store.delete("memory-1") is True
    assert store.get("memory-1") is None
    assert store.delete("memory-1") is False


def test_in_memory_store_clear_with_filters() -> None:
    store = InMemoryMemoryStore()

    store.add(make_memory(memory_id="long-1"))
    store.add(
        make_memory(
            memory_id="short-1",
            memory_type=MemoryType.SHORT_TERM,
            conversation_id="conversation-1",
        )
    )

    removed = store.clear(memory_type=MemoryType.SHORT_TERM)

    assert removed == 1
    assert len(store.list_memories()) == 1


# JSON storage tests


def test_json_store_creates_storage_file(tmp_path) -> None:
    file_path = tmp_path / "memory" / "memories.json"

    JSONMemoryStore(file_path)

    assert file_path.exists()


def test_json_store_add_and_get(tmp_path) -> None:
    store = JSONMemoryStore(tmp_path / "memories.json")
    entry = make_memory()

    store.add(entry)

    retrieved = store.get(entry.memory_id)

    assert retrieved is not None
    assert retrieved.content == entry.content


def test_json_store_persists_memories_after_reload(tmp_path) -> None:
    file_path = tmp_path / "memories.json"

    first_store = JSONMemoryStore(file_path)
    entry = make_memory()
    first_store.add(entry)

    second_store = JSONMemoryStore(file_path)
    retrieved = second_store.get(entry.memory_id)

    assert retrieved is not None
    assert retrieved.content == entry.content
    assert retrieved.created_at == entry.created_at


def test_json_store_rejects_duplicate_ids(tmp_path) -> None:
    store = JSONMemoryStore(tmp_path / "memories.json")
    entry = make_memory()

    store.add(entry)

    with pytest.raises(DuplicateMemoryError):
        store.add(entry)


def test_json_store_update(tmp_path) -> None:
    store = JSONMemoryStore(tmp_path / "memories.json")
    entry = make_memory()
    store.add(entry)

    entry.content = "Updated memory."
    store.update(entry)

    retrieved = store.get(entry.memory_id)

    assert retrieved is not None
    assert retrieved.content == "Updated memory."


def test_json_store_delete(tmp_path) -> None:
    store = JSONMemoryStore(tmp_path / "memories.json")
    store.add(make_memory())

    assert store.delete("memory-1") is True
    assert store.get("memory-1") is None
    assert store.delete("memory-1") is False


def test_json_store_rejects_invalid_json(tmp_path) -> None:
    file_path = tmp_path / "memories.json"
    file_path.write_text("{invalid json", encoding="utf-8")

    store = JSONMemoryStore(file_path)

    with pytest.raises(MemoryStorageError):
        store.list_memories()


# Retrieval tests


def test_retriever_finds_matching_memory() -> None:
    retriever = KeywordMemoryRetriever()
    entry = make_memory(content="Python programming and software development")

    results = retriever.retrieve("Python programming", [entry])

    assert len(results) == 1
    assert results[0].entry.memory_id == entry.memory_id
    assert results[0].score == 1.0


def test_retriever_ranks_best_match_first() -> None:
    retriever = KeywordMemoryRetriever()

    weak_match = make_memory(
        memory_id="weak",
        content="I enjoy reading books.",
    )
    strong_match = make_memory(
        memory_id="strong",
        content="Python programming is useful for building applications.",
    )

    results = retriever.retrieve(
        "Python programming",
        [weak_match, strong_match],
    )

    assert results[0].entry.memory_id == "strong"


def test_retriever_respects_result_limit() -> None:
    retriever = KeywordMemoryRetriever()
    memories = [
        make_memory(memory_id=f"memory-{index}", content="Python programming")
        for index in range(5)
    ]

    results = retriever.retrieve("Python", memories, limit=2)

    assert len(results) == 2


def test_retriever_returns_empty_for_unmatched_query() -> None:
    retriever = KeywordMemoryRetriever()
    entry = make_memory(content="I enjoy reading books.")

    assert retriever.retrieve("quantum physics", [entry]) == []


def test_retriever_returns_empty_for_blank_query() -> None:
    retriever = KeywordMemoryRetriever()

    assert retriever.retrieve("   ", [make_memory()]) == []


# MemoryManager tests


def test_manager_remember_and_get() -> None:
    manager = MemoryManager(InMemoryMemoryStore())

    entry = manager.remember("I am learning Python.")

    retrieved = manager.get(entry.memory_id)

    assert retrieved.content == "I am learning Python."


def test_manager_recall() -> None:
    manager = MemoryManager(InMemoryMemoryStore())

    manager.remember("I am learning Python programming.")
    manager.remember("I enjoy playing football.")

    results = manager.recall("Python programming")

    assert len(results) == 1
    assert "Python" in results[0].entry.content


def test_manager_update() -> None:
    manager = MemoryManager(InMemoryMemoryStore())
    entry = manager.remember("Original memory.")

    updated = manager.update(
        entry.memory_id,
        content="Updated memory.",
    )

    assert updated.content == "Updated memory."
    assert updated.updated_at >= entry.created_at


def test_manager_update_rejects_empty_content() -> None:
    manager = MemoryManager(InMemoryMemoryStore())
    entry = manager.remember("Original memory.")

    with pytest.raises(MemoryValidationError):
        manager.update(entry.memory_id, content="   ")


def test_manager_forget() -> None:
    manager = MemoryManager(InMemoryMemoryStore())
    entry = manager.remember("Temporary memory.")

    manager.forget(entry.memory_id)

    with pytest.raises(MemoryNotFoundError):
        manager.get(entry.memory_id)


def test_manager_forget_rejects_unknown_id() -> None:
    manager = MemoryManager(InMemoryMemoryStore())

    with pytest.raises(MemoryNotFoundError):
        manager.forget("unknown-memory")


def test_manager_clear() -> None:
    manager = MemoryManager(InMemoryMemoryStore())

    manager.remember("Long-term memory.")
    manager.remember(
        "Temporary conversation memory.",
        memory_type=MemoryType.SHORT_TERM,
        conversation_id="conversation-1",
    )

    removed = manager.clear(memory_type=MemoryType.SHORT_TERM)

    assert removed == 1
    assert len(manager.store.list_memories()) == 1


def test_manager_conversation_context_is_isolated() -> None:
    manager = MemoryManager(InMemoryMemoryStore())

    manager.remember(
        "First conversation message.",
        memory_type=MemoryType.SHORT_TERM,
        conversation_id="conversation-1",
    )
    manager.remember(
        "Second conversation message.",
        memory_type=MemoryType.SHORT_TERM,
        conversation_id="conversation-2",
    )

    context = manager.get_conversation_context("conversation-1")

    assert len(context) == 1
    assert context[0].conversation_id == "conversation-1"


def test_manager_conversation_context_respects_limit() -> None:
    manager = MemoryManager(InMemoryMemoryStore())

    for index in range(5):
        manager.remember(
            f"Message {index}",
            memory_type=MemoryType.SHORT_TERM,
            conversation_id="conversation-1",
        )

    context = manager.get_conversation_context(
        "conversation-1",
        limit=2,
    )

    assert len(context) == 2
    assert context[0].content == "Message 3"
    assert context[1].content == "Message 4"


def test_manager_rejects_invalid_context_limit() -> None:
    manager = MemoryManager(InMemoryMemoryStore())

    with pytest.raises(MemoryValidationError):
        manager.get_conversation_context("conversation-1", limit=0)


def test_manager_rejects_empty_conversation_id() -> None:
    manager = MemoryManager(InMemoryMemoryStore())

    with pytest.raises(MemoryValidationError):
        manager.get_conversation_context("   ")


def test_memory_entry_accepts_owner_id() -> None:
    entry = MemoryEntry(
        content="User prefers Python.",
        memory_type=MemoryType.LONG_TERM,
        owner_id="user-1",
    )

    assert entry.owner_id == "user-1"


def test_memory_entry_rejects_blank_owner_id() -> None:
    with pytest.raises(MemoryValidationError):
        MemoryEntry(
            content="User prefers Python.",
            memory_type=MemoryType.LONG_TERM,
            owner_id="   ",
        )


def test_store_filters_memories_by_owner() -> None:
    store = InMemoryMemoryStore()

    store.add(
        MemoryEntry(
            content="User one prefers Python.",
            memory_type=MemoryType.LONG_TERM,
            owner_id="user-1",
        )
    )
    store.add(
        MemoryEntry(
            content="User two prefers Java.",
            memory_type=MemoryType.LONG_TERM,
            owner_id="user-2",
        )
    )

    results = store.list_memories(owner_id="user-1")

    assert len(results) == 1
    assert results[0].owner_id == "user-1"
    assert "Python" in results[0].content


def test_manager_recalls_only_owner_memories() -> None:
    manager = MemoryManager(InMemoryMemoryStore())

    manager.remember(
        "User one uses Python programming.",
        memory_type=MemoryType.LONG_TERM,
        owner_id="user-1",
    )
    manager.remember(
        "User two uses Python programming.",
        memory_type=MemoryType.LONG_TERM,
        owner_id="user-2",
    )

    results = manager.recall(
        query="Python programming",
        memory_type=MemoryType.LONG_TERM,
        owner_id="user-1",
    )

    assert len(results) == 1
    assert results[0].entry.owner_id == "user-1"


def test_json_store_persists_owner_id(tmp_path) -> None:
    file_path = tmp_path / "memories.json"

    store = JSONMemoryStore(file_path)

    entry = MemoryEntry(
        content="User prefers Python.",
        memory_type=MemoryType.LONG_TERM,
        owner_id="user-123",
    )

    store.add(entry)

    reloaded_store = JSONMemoryStore(file_path)
    retrieved = reloaded_store.get(entry.memory_id)

    assert retrieved is not None
    assert retrieved.owner_id == "user-123"


def test_manager_clear_only_removes_selected_owner() -> None:
    manager = MemoryManager(InMemoryMemoryStore())

    manager.remember(
        "User one memory.",
        memory_type=MemoryType.LONG_TERM,
        owner_id="user-1",
    )
    manager.remember(
        "User two memory.",
        memory_type=MemoryType.LONG_TERM,
        owner_id="user-2",
    )

    removed = manager.clear(owner_id="user-1")

    assert removed == 1
    remaining = manager.store.list_memories()

    assert len(remaining) == 1
    assert remaining[0].owner_id == "user-2"
