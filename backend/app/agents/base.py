from __future__ import annotations

import abc
from typing import Any

from app.agents.context import Context
from app.agents.exceptions import AgentError, ExecutionError, ValidationError
from app.agents.models import AgentRequest, AgentResponse
from app.core.logging import get_logger


class BaseAgent(abc.ABC):
    """
    Abstract base class for every agent in the Autonomous Content Studio.

    Lifecycle (orchestrated by run()):
        1. validate_input()  — assert required fields are present
        2. preprocess()      — normalize / enrich input before execution
        3. execute()         — core agent logic (must be implemented)
        4. postprocess()     — clean / format the raw output
        5. handle_error()    — called only when an exception is raised
    """

    # Subclasses MUST set this to a unique, non-empty string.
    name: str = ""

    def __init__(self) -> None:
        if not self.name:
            raise AgentError(f"{self.__class__.__name__} must define a 'name' class attribute.")
        self.logger = get_logger(f"agent.{self.name}")

    # ------------------------------------------------------------------
    # Lifecycle hooks — override as needed
    # ------------------------------------------------------------------

    def validate_input(self, request: AgentRequest) -> None:
        """Raise ValidationError if the request is not acceptable."""
        if not request.user_input or not request.user_input.strip():
            raise ValidationError("user_input must not be empty.", agent_name=self.name)

    def preprocess(self, request: AgentRequest, context: Context) -> AgentRequest:
        """Enrich or normalize the request before execution. Returns the (possibly modified) request."""
        return request

    @abc.abstractmethod
    def execute(self, request: AgentRequest, context: Context) -> dict[str, Any]:
        """
        Core agent logic. Must be implemented by every subclass.
        Returns a plain dict that becomes AgentResponse.data.
        """

    def postprocess(self, data: dict[str, Any], context: Context) -> dict[str, Any]:
        """Clean or reformat the raw output from execute(). Returns the final data dict."""
        return data

    def handle_error(self, exc: Exception, request: AgentRequest) -> None:
        """Called when any lifecycle step raises. Override to add custom recovery logic."""
        self.logger.error("Agent '%s' failed on request '%s': %s", self.name, request.request_id, exc)

    # ------------------------------------------------------------------
    # Orchestrator — do not override
    # ------------------------------------------------------------------

    def run(self, request: AgentRequest, context: Context | None = None) -> AgentResponse:
        """
        Executes the full agent lifecycle and always returns an AgentResponse.
        Never raises — exceptions are caught, logged, and surfaced in the response.
        """
        import time

        ctx = context if context is not None else Context()
        start = time.perf_counter()

        try:
            self.validate_input(request)
            request = self.preprocess(request, ctx)
            raw = self.execute(request, ctx)
            data = self.postprocess(raw, ctx)
            elapsed = time.perf_counter() - start
            self.logger.info("Agent '%s' completed in %.3fs", self.name, elapsed)
            return AgentResponse(
                request_id=request.request_id,
                agent_name=self.name,
                success=True,
                execution_time=round(elapsed, 4),
                data=data,
            )
        except (ValidationError, ExecutionError, AgentError) as exc:
            self.handle_error(exc, request)
            elapsed = time.perf_counter() - start
            return AgentResponse(
                request_id=request.request_id,
                agent_name=self.name,
                success=False,
                execution_time=round(elapsed, 4),
                error=str(exc),
            )
        except Exception as exc:
            self.handle_error(exc, request)
            elapsed = time.perf_counter() - start
            return AgentResponse(
                request_id=request.request_id,
                agent_name=self.name,
                success=False,
                execution_time=round(elapsed, 4),
                error=f"Unexpected error: {exc}",
            )
