from dataclasses import dataclass, field
from uuid import uuid4

from agentforge.core.exceptions import PlanningError


@dataclass
class PlanStep:
    description: str
    step_id: str = field(default_factory=lambda: str(uuid4()))
    dependencies: list[str] = field(default_factory=list)
    assigned_agent: str | None = None


@dataclass
class Plan:
    task_id: str
    description: str
    steps: list[PlanStep]
    plan_id: str = field(default_factory=lambda: str(uuid4()))


class Planner:
    def create_plan(
        self,
        task_id: str,
        description: str,
        steps: list[str | PlanStep],
    ) -> Plan:
        if not task_id.strip():
            raise PlanningError("Task ID cannot be empty.")

        if not description.strip():
            raise PlanningError("Plan description cannot be empty.")

        if not steps:
            raise PlanningError("A plan must contain at least one step.")

        structured_steps: list[PlanStep] = []

        for step in steps:
            if isinstance(step, str):
                if not step.strip():
                    raise PlanningError("Plan steps cannot be empty.")
                structured_steps.append(PlanStep(description=step))

            elif isinstance(step, PlanStep):
                if not step.description.strip():
                    raise PlanningError("Plan steps cannot be empty.")
                structured_steps.append(step)

            else:
                raise PlanningError("Every plan step must be a string or PlanStep.")

        step_ids = [step.step_id for step in structured_steps]

        if len(step_ids) != len(set(step_ids)):
            raise PlanningError("Plan step IDs must be unique.")

        return Plan(
            task_id=task_id,
            description=description,
            steps=structured_steps,
        )