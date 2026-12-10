
from dataclasses import dataclass, field
from enum import Enum
from typing import Any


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


    def start_planning(self) -> None:
        if self.status != TaskStatus.PENDING:
            raise ValueError("Only pending tasks can enter planning.")

        self.status = TaskStatus.PLANNING

    
    def start(self) -> None:
        if self.status != TaskStatus.PLANNING:
            raise ValueError("Only planning tasks can start running.")

        self.status = TaskStatus.RUNNING

    def complete(self, result: Any = None) -> None:
        if self.status != TaskStatus.RUNNING:
            raise ValueError("Only running tasks can be completed.")

        self.status = TaskStatus.COMPLETED
        self.result = result

    def fail(self, error: str) -> None:
        if self.status not in (TaskStatus.PLANNING, TaskStatus.RUNNING):
            raise ValueError("Only active tasks can fail.")

        self.status = TaskStatus.FAILED
        self.error = error

    def cancel(self) -> None:
        if self.status in (
            TaskStatus.COMPLETED,
            TaskStatus.FAILED,
            TaskStatus.CANCELLED,
        ):
            raise ValueError("Finished tasks cannot be cancelled.")

        self.status = TaskStatus.CANCELLED