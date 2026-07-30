from __future__ import annotations

import time
from typing import Any

from app.agents.context import Context
from app.agents.exceptions import RegistryError
from app.agents.models import AgentRequest, AgentResponse
from app.agents.registry import AgentRegistry, registry as _default_registry
from app.core.logging import get_logger

logger = get_logger(__name__)


class AgentExecutor:
    """
    Entry point for running any registered agent by name.

    Responsibilities:
    - Resolve the agent class from the registry
    - Instantiate and run it with the provided request
    - Measure total wall-clock execution time
    - Guarantee an AgentResponse is always returned (never raises)
    """

    def __init__(self, registry: AgentRegistry | None = None) -> None:
        self._registry = registry or _default_registry

    def run(
        self,
        request: AgentRequest,
        context: Context | None = None,
        extra: dict[str, Any] | None = None,
    ) -> AgentResponse:
        ctx = context if context is not None else Context(request.context)

        if extra:
            ctx.update(extra)

        start = time.perf_counter()

        try:
            agent_cls = self._registry.get(request.agent_name)
        except RegistryError as exc:
            elapsed = time.perf_counter() - start
            logger.error("Executor could not resolve agent '%s': %s", request.agent_name, exc)
            return AgentResponse(
                request_id=request.request_id,
                agent_name=request.agent_name,
                success=False,
                execution_time=round(elapsed, 4),
                error=str(exc),
            )

        agent = agent_cls()
        response = agent.run(request, ctx)

        # Overwrite execution_time with the wall-clock total measured here.
        response.execution_time = round(time.perf_counter() - start, 4)
        return response


# Module-level singleton.
executor = AgentExecutor()
