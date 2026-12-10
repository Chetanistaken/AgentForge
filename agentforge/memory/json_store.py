
import json
import os
import tempfile
from datetime import datetime
from pathlib import Path
from threading import RLock
from typing import Any

from agentforge.core.exceptions import (
    DuplicateMemoryError,
    MemoryStorageError,
)
from agentforge.memory.models import MemoryEntry, MemoryType


class JSONMemoryStore:
    """Persists memories in a JSON file."""

    def __init__(self, file_path: str | Path) -> None:
        self.file_path = Path(file_path)
        self._lock = RLock()
        self.file_path.parent.mkdir(parents=True, exist_ok=True)

        if not self.file_path.exists():
            self._write_all([])

    def _read_all(self) -> list[MemoryEntry]:
        try:
            with self.file_path.open("r", encoding="utf-8") as file:
                data = json.load(file)

            if not isinstance(data, list):
                raise TypeError("Memory database must contain a list.")

            return [self._deserialize(item) for item in data]

        except (OSError, json.JSONDecodeError, ValueError, TypeError) as exc:
            raise MemoryStorageError(
                f"Could not read memory storage: {exc}"
            ) from exc

    def _write_all(self, entries: list[MemoryEntry]) -> None:
        temporary_path: str | None = None

        try:
            serialized = [
                self._serialize(entry) for entry in entries
            ]

            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                dir=self.file_path.parent,
                delete=False,
            ) as file:
                temporary_path = file.name
                json.dump(serialized, file, indent=2)

            os.replace(temporary_path, self.file_path)

        except (OSError, TypeError, ValueError) as exc:
            raise MemoryStorageError(
                f"Could not write memory storage: {exc}"
            ) from exc

        finally:
            if temporary_path and os.path.exists(temporary_path):
                os.unlink(temporary_path)

    @staticmethod
    def _serialize(entry: MemoryEntry) -> dict[str, Any]:
        return {
            "memory_id": entry.memory_id,
            "content": entry.content,
            "memory_type": entry.memory_type.value,
            "conversation_id": entry.conversation_id,
            "owner_id": entry.owner_id,
            "metadata": entry.metadata,
            "created_at": entry.created_at.isoformat(),
            "updated_at": entry.updated_at.isoformat(),
            
        }

    @staticmethod
    def _deserialize(data: dict[str, Any]) -> MemoryEntry:
        return MemoryEntry(
            memory_id=data["memory_id"],
            content=data["content"],
            memory_type=MemoryType(data["memory_type"]),
            conversation_id=data.get("conversation_id"),
            owner_id=data.get("owner_id"),
            metadata=data.get("metadata", {}),
            created_at=datetime.fromisoformat(data["created_at"]),
            updated_at=datetime.fromisoformat(data["updated_at"]),
        )

    def add(self, entry: MemoryEntry) -> None:
        with self._lock:
            entries = self._read_all()

            if any(item.memory_id == entry.memory_id for item in entries):
                raise DuplicateMemoryError(
                    f"Memory '{entry.memory_id}' already exists."
                )

            entries.append(entry)
            self._write_all(entries)

    def get(self, memory_id: str) -> MemoryEntry | None:
        with self._lock:
            return next(
                (
                    entry
                    for entry in self._read_all()
                    if entry.memory_id == memory_id
                ),
                None,
            )

    def update(self, entry: MemoryEntry) -> None:
        with self._lock:
            entries = self._read_all()

            for index, existing in enumerate(entries):
                if existing.memory_id == entry.memory_id:
                    entries[index] = entry
                    self._write_all(entries)
                    return

    def list_memories(
    self,
    memory_type: MemoryType | None = None,
    conversation_id: str | None = None,
    owner_id: str | None = None,
) -> list[MemoryEntry]:
        with self._lock:
            return [
                entry
                for entry in self._read_all()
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
        with self._lock:
            entries = self._read_all()
            remaining = [
                entry for entry in entries
                if entry.memory_id != memory_id
            ]

            if len(remaining) == len(entries):
                return False

            self._write_all(remaining)
            return True

    def clear(
    self,
    memory_type: MemoryType | None = None,
    conversation_id: str | None = None,
    owner_id: str | None = None,
) -> int:
        with self._lock:
            entries = self._read_all()
            remaining = [
                entry
                for entry in entries
                if not (
                    (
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
                )
            ]

            removed = len(entries) - len(remaining)

            if removed:
                self._write_all(remaining)

            return removed
