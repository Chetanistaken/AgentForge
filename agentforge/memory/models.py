
from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import Enum
from uuid import uuid4

from agentforge.core.exceptions import MemoryValidationError


class MemoryType(str, Enum):
    SHORT_TERM = "short_term"
    LONG_TERM = "long_term"


@dataclass
class MemoryEntry:
    """Represents one stored memory."""

    content: str
    memory_type: MemoryType
    conversation_id: str | None = None
    owner_id: str | None = None
    metadata: dict[str, str] = field(default_factory=dict)
    memory_id: str = field(default_factory=lambda: str(uuid4()))
    created_at: datetime = field(default_factory=lambda: datetime.now(UTC))
    updated_at: datetime = field(default_factory=lambda: datetime.now(UTC))

    def __post_init__(self) -> None:
        if not isinstance(self.content, str) or not self.content.strip():
            raise MemoryValidationError("Memory content cannot be empty.")

        if not isinstance(self.memory_type, MemoryType):
            raise MemoryValidationError("Invalid memory type.")

        if (
            self.memory_type == MemoryType.SHORT_TERM
            and not self.conversation_id
        ):
            raise MemoryValidationError(
                "Short-term memory requires a conversation ID."
            )

        if (
            self.owner_id is not None
            and (
                not isinstance(self.owner_id, str)
                or not self.owner_id.strip()
            )
        ):
            raise MemoryValidationError(
                "Owner ID must be a non-empty string when provided."
            )

        if not isinstance(self.metadata, dict):
            raise MemoryValidationError("Metadata must be a dictionary.")

        if not all(
            isinstance(key, str) and isinstance(value, str)
            for key, value in self.metadata.items()
        ):
            raise MemoryValidationError(
                "Memory metadata must contain string keys and values."
            )

        if not self.memory_id.strip():
            raise MemoryValidationError("Memory ID cannot be empty.")
