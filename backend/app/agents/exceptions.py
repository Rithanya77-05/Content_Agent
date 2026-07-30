class AgentError(Exception):
    """Base exception for all agent framework errors."""

    def __init__(self, message: str, agent_name: str | None = None):
        self.agent_name = agent_name
        super().__init__(message)


class ValidationError(AgentError):
    """Raised when AgentRequest input fails validation."""


class ExecutionError(AgentError):
    """Raised when an agent's execute() method fails."""


class PromptError(AgentError):
    """Raised when a prompt template is missing or rendering fails."""


class RegistryError(AgentError):
    """Raised on duplicate registration or unknown agent lookup."""
