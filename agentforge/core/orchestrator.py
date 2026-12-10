from dataclasses import dataclass

from agentforge.core.exceptions import AgentForgeError, OrchestrationError
from agentforge.core.planner import Plan, Planner, PlanStep
from agentforge.core.state import TaskState
from agentforge.core.task_decomposer import SubTask, TaskDecomposer


@dataclass
class OrchestrationResult:
    task: TaskState
    plan: Plan
    subtasks: list[SubTask]
    execution_order: list[SubTask]


class Orchestrator:
    def __init__(self, planner: Planner | None = None) -> None:
        self.planner = planner or Planner()
        self.tasks: dict[str, TaskState] = {}

    def prepare_task(
        self,
        task_id: str,
        description: str,
        steps: list[str | PlanStep],
    ) -> OrchestrationResult:
        """Create a task, generate its plan, and decompose it."""

        if task_id in self.tasks:
            raise OrchestrationError(
                f"Task '{task_id}' already exists."
            )

        task = TaskState(
            task_id=task_id,
            description=description,
        )
        self.tasks[task_id] = task

        try:
            task.start_planning()

            plan = self.planner.create_plan(
                task_id=task_id,
                description=description,
                steps=steps,
            )

            decomposer = TaskDecomposer()
            subtasks = decomposer.decompose(plan)
            execution_order = decomposer.get_execution_order()

            return OrchestrationResult(
                task=task,
                plan=plan,
                subtasks=subtasks,
                execution_order=execution_order,
            )

        except AgentForgeError as error:
            if task.status.value == "planning":
                task.fail(str(error))
            raise

    def get_task_state(self, task_id: str) -> TaskState:
        """Retrieve the current state of a task."""

        if task_id not in self.tasks:
            raise OrchestrationError(
                f"Task '{task_id}' does not exist."
            )

        return self.tasks[task_id]