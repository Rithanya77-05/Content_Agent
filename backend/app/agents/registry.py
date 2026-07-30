from __future__ import annotations

from typing import TYPE_CHECKING
from app.agents.exceptions import RegistryError

if TYPE_CHECKING:
    from app.agents.base import BaseAgent


class AgentRegistry:
    """
    Central catalog of all registered agent classes.
    Agents are stored by name and instantiated on demand.
    """

    def __init__(self) -> None:
        self._agents: dict[str, type[BaseAgent]] = {}

    def register(self, agent_cls: type[BaseAgent]) -> None:
        name = agent_cls.name
        if not name:
            raise RegistryError("Agent class must define a non-empty 'name' attribute.")
        if name in self._agents:
            raise RegistryError(f"Agent '{name}' is already registered.")
        self._agents[name] = agent_cls

    def get(self, name: str) -> type[BaseAgent]:
        if name not in self._agents:
            raise RegistryError(f"Agent '{name}' is not registered.")
        return self._agents[name]

    def list_agents(self) -> list[str]:
        return list(self._agents.keys())

    def is_registered(self, name: str) -> bool:
        return name in self._agents


# Module-level singleton.
registry = AgentRegistry()
