import pytest

from agentforge.core.events import EventType
from agentforge.core.exceptions import (
    OrchestrationError,
    PlanningError,
)
from agentforge.core.orchestrator import Orchestrator
from agentforge.core.state import TaskStatus


def test_prepare_task_creates_plan_and_subtasks() -> None:
    orchestrator = Orchestrator()

    result = orchestrator.prepare_task(
        task_id="task-1",
        description="Build a website",
        steps=["Research", "Design", "Develop"],
    )

    assert result.task.status == TaskStatus.PLANNING
    assert result.plan.task_id == "task-1"
    assert len(result.subtasks) == 3
    assert len(result.execution_order) == 3


def test_prepare_task_records_lifecycle_events() -> None:
    orchestrator = Orchestrator()

    result = orchestrator.prepare_task(
        task_id="task-2",
        description="Write documentation",
        steps=["Research", "Write"],
    )

    event_types = [event.event_type for event in result.task.events]

    assert event_types == [
        EventType.TASK_CREATED,
        EventType.TASK_PLANNING,
    ]


def test_get_task_state() -> None:
    orchestrator = Orchestrator()

    orchestrator.prepare_task(
        task_id="task-3",
        description="Run research",
        steps=["Find sources"],
    )

    task = orchestrator.get_task_state("task-3")

    assert task.task_id == "task-3"


def test_duplicate_task_id_is_rejected() -> None:
    orchestrator = Orchestrator()

    orchestrator.prepare_task(
        task_id="task-4",
        description="First task",
        steps=["Research"],
    )

    with pytest.raises(OrchestrationError):
        orchestrator.prepare_task(
            task_id="task-4",
            description="Duplicate task",
            steps=["Research"],
        )


def test_invalid_plan_marks_task_as_failed() -> None:
    orchestrator = Orchestrator()

    with pytest.raises(PlanningError):
        orchestrator.prepare_task(
            task_id="task-5",
            description="",
            steps=["Research"],
        )

    task = orchestrator.get_task_state("task-5")

    assert task.status == TaskStatus.FAILED
    assert task.error is not None
    assert task.events[-1].event_type == EventType.TASK_FAILED


def test_unknown_task_raises_error() -> None:
    orchestrator = Orchestrator()

    with pytest.raises(OrchestrationError):
        orchestrator.get_task_state("missing-task")