from agentforge.agents.base import BaseAgent


class PlanningAgent(BaseAgent):
    name = "planning"
    description = "Creates structured plans for complex tasks."
    capabilities = (
        "task_planning",
        "step_generation",
        "dependency_analysis",
    )


class ResearchAgent(BaseAgent):
    name = "research"
    description = "Researches topics and gathers relevant information."
    capabilities = (
        "web_research",
        "information_gathering",
        "source_analysis",
        "summarization",
    )


class CodingAgent(BaseAgent):
    name = "coding"
    description = "Handles software development and programming tasks."
    capabilities = (
        "code_generation",
        "code_analysis",
        "debugging",
        "testing",
    )


class AutomationAgent(BaseAgent):
    name = "automation"
    description = "Handles repeatable workflows and automation tasks."
    capabilities = (
        "workflow_automation",
        "task_automation",
        "process_execution",
    )


class VerificationAgent(BaseAgent):
    name = "verification"
    description = "Evaluates and verifies the results of other agents."
    capabilities = (
        "result_validation",
        "quality_assurance",
        "output_verification",
    )