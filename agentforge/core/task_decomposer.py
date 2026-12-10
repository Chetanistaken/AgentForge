from collections import deque
from dataclasses import dataclass, field
from uuid import uuid4

from agentforge.core.exceptions import (
    CircularDependencyError,
    DecompositionError,
    DependencyError,
)
from agentforge.core.planner import Plan
from agentforge.core.state import TaskStatus


@dataclass
class SubTask:
    description: str
    subtask_id: str = field(default_factory=lambda: str(uuid4()))
    dependencies: list[str] = field(default_factory=list)
    status: TaskStatus = TaskStatus.PENDING
    assigned_agent: str | None = None


class TaskDecomposer:
    def __init__(self) -> None:
        self.subtasks: dict[str, SubTask] = {}

    def add_subtask(self, subtask: SubTask) -> None:
        if subtask.subtask_id in self.subtasks:
            raise DecompositionError("Subtask ID already exists.")

        self.subtasks[subtask.subtask_id] = subtask

    def get_subtask(self, subtask_id: str) -> SubTask:
        if subtask_id not in self.subtasks:
            raise DecompositionError(
                f"Subtask '{subtask_id}' not found."
            )

        return self.subtasks[subtask_id]

    def get_all_subtasks(self) -> list[SubTask]:
        return list(self.subtasks.values())

    def decompose(self, plan: Plan) -> list[SubTask]:
        """Convert the steps in a plan into subtasks."""

        new_subtasks = [
            SubTask(
                description=step.description,
                subtask_id=step.step_id,
                dependencies=list(step.dependencies),
                assigned_agent=step.assigned_agent,
            )
            for step in plan.steps
        ]

        new_ids = [subtask.subtask_id for subtask in new_subtasks]

        if len(new_ids) != len(set(new_ids)):
            raise DecompositionError("Plan contains duplicate step IDs.")

        if any(subtask_id in self.subtasks for subtask_id in new_ids):
            raise DecompositionError(
                "One or more subtask IDs already exist."
            )

        # Validate before modifying the registry.
        candidate_subtasks = dict(self.subtasks)

        for subtask in new_subtasks:
            candidate_subtasks[subtask.subtask_id] = subtask

        self._validate_subtasks(candidate_subtasks)

        self.subtasks.update(
            {subtask.subtask_id: subtask for subtask in new_subtasks}
        )

        return new_subtasks

    def validate_dependencies(self) -> None:
        self._validate_subtasks(self.subtasks)

    @staticmethod
    def _validate_subtasks(subtasks: dict[str, SubTask]) -> None:
        for subtask in subtasks.values():
            for dependency in subtask.dependencies:
                if dependency not in subtasks:
                    raise DependencyError(
                        f"Dependency '{dependency}' does not exist."
                    )

                if dependency == subtask.subtask_id:
                    raise DependencyError(
                        "A subtask cannot depend on itself."
                    )

    def get_execution_order(self) -> list[SubTask]:
        """Return subtasks in dependency-safe execution order."""

        self.validate_dependencies()

        in_degree = {
            subtask_id: 0
            for subtask_id in self.subtasks
        }

        dependents: dict[str, list[str]] = {
            subtask_id: []
            for subtask_id in self.subtasks
        }

        for subtask in self.subtasks.values():
            for dependency in subtask.dependencies:
                in_degree[subtask.subtask_id] += 1
                dependents[dependency].append(subtask.subtask_id)

        ready = deque(
            subtask_id
            for subtask_id, degree in in_degree.items()
            if degree == 0
        )

        execution_order: list[SubTask] = []

        while ready:
            current_id = ready.popleft()
            execution_order.append(self.subtasks[current_id])

            for dependent_id in dependents[current_id]:
                in_degree[dependent_id] -= 1

                if in_degree[dependent_id] == 0:
                    ready.append(dependent_id)

        if len(execution_order) != len(self.subtasks):
            raise CircularDependencyError(
                "Circular dependency detected."
            )

        return execution_order