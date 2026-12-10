
import pytest

from agentforge.core.task_decomposer import SubTask, TaskDecomposer


def test_add_and_get_subtask():
    decomposer = TaskDecomposer()
    subtask = SubTask("Design database")

    decomposer.add_subtask(subtask)

    assert decomposer.get_subtask(subtask.subtask_id) is subtask


def test_get_all_subtasks():
    decomposer = TaskDecomposer()
    first = SubTask("Design database")
    second = SubTask("Build frontend")

    decomposer.add_subtask(first)
    decomposer.add_subtask(second)

    assert len(decomposer.get_all_subtasks()) == 2


def test_duplicate_subtask_id():
    decomposer = TaskDecomposer()
    subtask = SubTask("Design database")

    decomposer.add_subtask(subtask)

    with pytest.raises(ValueError):
        decomposer.add_subtask(subtask)


def test_missing_dependency():
    decomposer = TaskDecomposer()
    subtask = SubTask(
        "Build backend",
        dependencies=["missing-task"],
    )

    decomposer.add_subtask(subtask)

    with pytest.raises(ValueError, match="does not exist"):
        decomposer.validate_dependencies()


def test_self_dependency():
    decomposer = TaskDecomposer()
    subtask = SubTask("Build backend")

    subtask.dependencies.append(subtask.subtask_id)
    decomposer.add_subtask(subtask)

    with pytest.raises(ValueError, match="cannot depend on itself"):
        decomposer.validate_dependencies()


def test_execution_order():
    decomposer = TaskDecomposer()

    database = SubTask("Design database")
    backend = SubTask(
        "Build backend",
        dependencies=[database.subtask_id],
    )
    frontend = SubTask("Build frontend")
    integration = SubTask(
        "Integrate application",
        dependencies=[backend.subtask_id, frontend.subtask_id],
    )

    for subtask in [database, backend, frontend, integration]:
        decomposer.add_subtask(subtask)

    order = decomposer.get_execution_order()
    positions = {
        subtask.description: index
        for index, subtask in enumerate(order)
    }

    assert positions["Design database"] < positions["Build backend"]
    assert positions["Build backend"] < positions["Integrate application"]
    assert positions["Build frontend"] < positions["Integrate application"]


def test_circular_dependency():
    decomposer = TaskDecomposer()

    first = SubTask("Task A")
    second = SubTask("Task B", dependencies=[first.subtask_id])

    first.dependencies.append(second.subtask_id)

    decomposer.add_subtask(first)
    decomposer.add_subtask(second)

    with pytest.raises(ValueError, match="Circular dependency"):
        decomposer.get_execution_order()

