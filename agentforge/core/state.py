
from dataclasses import dataclass, field
from enum import Enum
from typing import Any

from agentforge.core.events import AgentEvent, EventType


class TaskStatus(str, Enum):
    PENDING = "pending"
    PLANNING = "planning"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


@dataclass
class TaskState:
    task_id: str
    description: str
    status: TaskStatus = TaskStatus.PENDING
    result: Any = None
    error: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)
    events: list[AgentEvent] = field(default_factory=list)

    def __post_init__(self) -> None:
        self._record_event(EventType.TASK_CREATED)

    def _record_event(
        self,
        event_type: EventType,
        payload: dict[str, Any] | None = None,
    ) -> None:
        event = AgentEvent(
            event_type=event_type,
            task_id=self.task_id,
            payload=payload or {},
        )
        self.events.append(event)

    def start_planning(self) -> None:
        if self.status != TaskStatus.PENDING:
            raise ValueError("Only pending tasks can enter planning.")

        self.status = TaskStatus.PLANNING
        self._record_event(EventType.TASK_PLANNING)

    def start(self) -> None:
        if self.status != TaskStatus.PLANNING:
            raise ValueError("Only planning tasks can start running.")

        self.status = TaskStatus.RUNNING
        self._record_event(EventType.TASK_STARTED)

    def complete(self, result: Any = None) -> None:
        if self.status != TaskStatus.RUNNING:
            raise ValueError("Only running tasks can be completed.")

        self.status = TaskStatus.COMPLETED
        self.result = result
        self._record_event(EventType.TASK_COMPLETED)

    def fail(self, error: str) -> None:
        if self.status not in (TaskStatus.PLANNING, TaskStatus.RUNNING):
            raise ValueError("Only active tasks can fail.")

        self.status = TaskStatus.FAILED
        self.error = error
        self._record_event(
            EventType.TASK_FAILED,
            {"error": error},
        )

    def cancel(self) -> None:
        if self.status in (
            TaskStatus.COMPLETED,
            TaskStatus.FAILED,
            TaskStatus.CANCELLED,
        ):
            raise ValueError("Finished tasks cannot be cancelled.")

        self.status = TaskStatus.CANCELLED
        self._record_event(EventType.TASK_CANCELLED)