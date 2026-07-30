from __future__ import annotations

from typing import Any

from app.agents.base import BaseAgent
from app.agents.context import Context
from app.agents.exceptions import ExecutionError, ValidationError
from app.agents.models import AgentRequest
from app.agents.audience_strategy import parser
from app.agents.audience_strategy.prompts import PROMPT_NAME
from app.agents.audience_strategy.strategy import build_user_prompt
from app.agents.audience_strategy.examples import FEW_SHOT_EXAMPLE
from app.agents.prompt_manager import prompt_manager
from app.services import llm

CONTEXT_INPUT_KEY = "product_intelligence"
CONTEXT_OUTPUT_KEY = "audience_strategy"
AGENT_VERSION = "1.0"


class AudienceStrategyAgent(BaseAgent):
    """
    Infers target audience and messaging strategy from structured ProductIntelligence.

    Reads ONLY from context.get("product_intelligence").
    Never reads raw user input.
    Writes result to context.set("audience_strategy", ...).

    Does NOT perform: content generation, SEO, trend research, or content planning.
    """

    name = "audience_strategy"

    def validate_input(self, request: AgentRequest) -> None:
        # user_input is a placeholder — this agent operates entirely on Context.
        # We accept any non-empty string (the API layer supplies the serialised
        # product_intelligence as user_input so AgentRequest stays valid).
        if not request.user_input or not request.user_input.strip():
            raise ValidationError(
                "user_input must not be empty.", agent_name=self.name
            )

    def execute(self, request: AgentRequest, context: Context) -> dict[str, Any]:
        product_intelligence = context.get(CONTEXT_INPUT_KEY)
        if not product_intelligence:
            raise ExecutionError(
                "product_intelligence is missing from Context. "
                "Run the content_understanding agent first.",
                agent_name=self.name,
            )

        system_prompt = prompt_manager.render(
            PROMPT_NAME,
            few_shot_example=FEW_SHOT_EXAMPLE,
        )
        user_prompt = build_user_prompt(product_intelligence)

        raw_response = llm.chat_completion(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
        )

        if not raw_response:
            raise ExecutionError(
                "LLM returned an empty response. Check GROQ_API_KEY.",
                agent_name=self.name,
            )

        audience_strategy = parser.parse(raw_response)

        context.set(CONTEXT_OUTPUT_KEY, audience_strategy.model_dump())

        return {
            "version": AGENT_VERSION,
            CONTEXT_OUTPUT_KEY: audience_strategy.model_dump(),
        }
