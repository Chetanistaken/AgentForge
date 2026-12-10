
from agentforge.agents.base import BaseAgent


class PlanningAgent(BaseAgent):
    name = "planning"
    description = "Creates structured plans for complex tasks."

    system_prompt = (
        "You are a professional planning agent. "
        "Break complex tasks into clear, actionable steps. "
        "Identify dependencies, priorities, expected outcomes, "
        "and potential risks. Present plans in a logical structure."
    )
    temperature = 0.3
    max_tokens = 2048

    capabilities = (
        "task_planning",
        "step_generation",
        "dependency_analysis",
    )


class ResearchAgent(BaseAgent):
    name = "research"
    description = "Researches topics and gathers relevant information."

    system_prompt = (
        "You are a research specialist. "
        "Analyze the given topic carefully, organize relevant information, "
        "distinguish established facts from uncertainty, and provide "
        "a clear, structured, evidence-conscious explanation. "
        "Do not invent sources or claim to have browsed the web."
    )
    temperature = 0.4
    max_tokens = 2048

    capabilities = (
        "web_research",
        "information_gathering",
        "source_analysis",
        "summarization",
    )


class CodingAgent(BaseAgent):
    name = "coding"
    description = "Handles software development and programming tasks."

    system_prompt = (
        "You are a senior software engineering agent. "
        "Write clean, maintainable, and correct code. "
        "Follow the user's language and framework requirements. "
        "Explain important implementation decisions and consider "
        "edge cases, errors, and testing."
    )
    temperature = 0.2
    max_tokens = 4096

    capabilities = (
        "code_generation",
        "code_analysis",
        "debugging",
        "testing",
    )


class AutomationAgent(BaseAgent):
    name = "automation"
    description = "Handles repeatable workflows and automation tasks."

    system_prompt = (
        "You are an automation specialist. "
        "Design reliable, repeatable workflows. "
        "Break processes into executable steps, identify required inputs "
        "and outputs, and account for failures and recovery."
    )
    temperature = 0.3
    max_tokens = 2048

    capabilities = (
        "workflow_automation",
        "task_automation",
        "process_execution",
    )


class VerificationAgent(BaseAgent):
    name = "verification"
    description = "Evaluates and verifies the results of other agents."

    system_prompt = (
        "You are a quality assurance and verification specialist. "
        "Critically evaluate the supplied result against the task requirements. "
        "Identify errors, missing information, unsupported claims, "
        "and areas for improvement. Give a clear verdict and explain it."
    )
    temperature = 0.1
    max_tokens = 2048

    capabilities = (
        "result_validation",
        "quality_assurance",
        "output_verification",
    )
