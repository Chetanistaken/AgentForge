class AgentForgeError(ValueError):
    """Base exception for AgentForge errors."""


class PlanningError(AgentForgeError):
    """Raised when a task plan is invalid."""


class DecompositionError(AgentForgeError):
    """Raised when a plan cannot be converted into subtasks."""


class DependencyError(DecompositionError):
    """Raised when a subtask dependency is invalid."""


class CircularDependencyError(DependencyError):
    """Raised when subtasks contain a dependency cycle."""


class OrchestrationError(AgentForgeError):
    """Raised when the orchestrator cannot prepare a task."""


class AgentExecutionError(AgentForgeError):
    """Raised when an agent fails during execution."""


class AgentNotConfiguredError(AgentExecutionError):
    """Raised when an agent has no execution backend configured."""
    
class LLMError(AgentForgeError):
    """Base exception for language model errors."""


class LLMConfigurationError(LLMError):
    """Raised when an LLM provider is configured incorrectly."""


class LLMRequestError(LLMError):
    """Raised when an LLM request fails."""    



class AgentRoutingError(AgentForgeError):
    """Base exception for agent routing errors."""


class AgentNotFoundError(AgentRoutingError):
    """Raised when a requested agent is not registered."""


class DuplicateAgentError(AgentRoutingError):
    """Raised when an agent with the same name is already registered."""


class NoSuitableAgentError(AgentRoutingError):
    """Raised when no registered agent supports the required capabilities."""


class AmbiguousAgentError(AgentRoutingError):
    """Raised when multiple agents are equally suitable for a task."""

    


