
import pytest

from agentforge.core.state import TaskState, TaskStatus


def test_task_initial_state():
    task = TaskState("task-001", "Build an AI agent")

    assert task.status == TaskStatus.PENDING
    assert task.result is None
    assert task.error is None


def test_task_successful_completion():
    task = TaskState("task-002", "Build an AI agent")

    task.start_planning()
    task.start()
    task.complete("Agent built successfully")

    assert task.status == TaskStatus.COMPLETED
    assert task.result == "Agent built successfully"


def test_task_failure():
    task = TaskState("task-003", "Test failure")

    task.start_planning()
    task.fail("LLM provider unavailable")

    assert task.status == TaskStatus.FAILED
    assert task.error == "LLM provider unavailable"


def test_task_cancellation():
    task = TaskState("task-004", "Test cancellation")

    task.cancel()

    assert task.status == TaskStatus.CANCELLED


def test_completed_task_cannot_restart():
    task = TaskState("task-005", "Test invalid transition")

    task.start_planning()
    task.start()
    task.complete("Done")

    with pytest.raises(ValueError):
        task.start()


def test_metadata_is_independent():
    task_one = TaskState("task-006", "Task one")
    task_two = TaskState("task-007", "Task two")

    task_one.metadata["source"] = "API"

    assert "source" not in task_two.metadata
