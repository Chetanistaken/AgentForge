
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Protocol
from uuid import uuid4


@dataclass(frozen=True)
class AuditEvent:
    """A structured record of a security or execution event."""

    event_type: str
    principal: str
    tool_name: str
    outcome: str
    request_id: str | None = None
    details: dict[str, str] = field(default_factory=dict)
    event_id: str = field(default_factory=lambda: str(uuid4()))
    timestamp: datetime = field(
        default_factory=lambda: datetime.now(UTC)
    )


class AuditLogger(Protocol):
    """Interface implemented by audit event storage backends."""

    def log(self, event: AuditEvent) -> None:
        """Store an audit event."""
        ...


class InMemoryAuditLogger:
    """Stores audit events in memory for testing and local execution."""

    def __init__(self) -> None:
        self._events: list[AuditEvent] = []

    def log(self, event: AuditEvent) -> None:
        if not isinstance(event, AuditEvent):
            raise TypeError("event must be an AuditEvent instance.")

        self._events.append(event)

    def get_events(self) -> tuple[AuditEvent, ...]:
        """Return an immutable snapshot of recorded events."""
        return tuple(self._events)

    def find_events(
        self,
        *,
        principal: str | None = None,
        tool_name: str | None = None,
        event_type: str | None = None,
        outcome: str | None = None,
    ) -> tuple[AuditEvent, ...]:
        """Filter audit events using optional fields."""
        return tuple(
            event
            for event in self._events
            if (principal is None or event.principal == principal)
            and (tool_name is None or event.tool_name == tool_name)
            and (event_type is None or event.event_type == event_type)
            and (outcome is None or event.outcome == outcome)
        )

    def clear(self) -> None:
        """Clear stored events."""
        self._events.clear()

    def __len__(self) -> int:
        return len(self._events)
