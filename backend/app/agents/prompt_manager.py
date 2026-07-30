from __future__ import annotations

from string import Template
from app.agents.exceptions import PromptError


class PromptManager:
    """
    Stores prompt templates and renders them with variable substitution.
    Keeps all prompt strings out of agent business logic.
    """

    def __init__(self) -> None:
        self._templates: dict[str, str] = {}

    def register(self, name: str, template: str) -> None:
        """Register a named prompt template."""
        self._templates[name] = template

    def get(self, name: str) -> str:
        """Return the raw template string."""
        if name not in self._templates:
            raise PromptError(f"Prompt template '{name}' not found.")
        return self._templates[name]

    def render(self, template_name: str, **variables: str) -> str:
        """
        Render a template by substituting $variable placeholders.
        Uses Python's string.Template for safe substitution.
        """
        raw = self.get(template_name)
        try:
            return Template(raw).substitute(variables)
        except (KeyError, ValueError) as exc:
            raise PromptError(f"Failed to render prompt '{template_name}': {exc}") from exc

    def list_prompts(self) -> list[str]:
        return list(self._templates.keys())


# Module-level singleton — agents import this directly.
prompt_manager = PromptManager()
