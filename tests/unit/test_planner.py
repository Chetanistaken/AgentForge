import pytest

from agentforge.core.exceptions import PlanningError
from agentforge.core.planner import Planner, PlanStep


def test_create_plan_with_string_steps() -> None:
    planner = Planner()

    plan = planner.create_plan(
        task_id="task-1",
        description="Build a website",
        steps=["Research", "Design", "Develop"],
    )

    assert plan.task_id == "task-1"
    assert plan.description == "Build a website"
    assert len(plan.steps) == 3
    assert plan.steps[0].description == "Research"


def test_create_plan_with_structured_steps() -> None:
    planner = Planner()
    first_step = PlanStep(description="Research")
    second_step = PlanStep(
        description="Develop",
        dependencies=[first_step.step_id],
    )

    plan = planner.create_plan(
        task_id="task-2",
        description="Build a website",
        steps=[first_step, second_step],
    )

    assert plan.steps[1].dependencies == [first_step.step_id]


@pytest.mark.parametrize(
    ("task_id", "description", "steps"),
    [
        ("", "Valid description", ["Step"]),
        ("task-1", "", ["Step"]),
        ("task-1", "Valid description", []),
        ("task-1", "Valid description", [""]),
    ],
)
def test_create_plan_rejects_invalid_input(
    task_id: str,
    description: str,
    steps: list[str],
) -> None:
    with pytest.raises(PlanningError):
        Planner().create_plan(task_id, description, steps)


def test_create_plan_rejects_duplicate_step_ids() -> None:
    planner = Planner()
    step = PlanStep(description="Research")

    with pytest.raises(PlanningError):
        planner.create_plan(
            task_id="task-1",
            description="Build a website",
            steps=[step, step],
        )