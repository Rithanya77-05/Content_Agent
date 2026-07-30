from __future__ import annotations

from typing import Any

from app.agents.base import BaseAgent
from app.agents.context import Context
from app.agents.exceptions import ExecutionError, ValidationError
from app.agents.models import AgentRequest
from app.agents.trend_research import parser
from app.agents.trend_research.prompts import PROMPT_NAME
from app.agents.trend_research.research import build_user_prompt
from app.agents.trend_research.examples import FEW_SHOT_EXAMPLE
from app.agents.prompt_manager import prompt_manager
from app.services import llm

CONTEXT_KEY_PRODUCT = "product_intelligence"
CONTEXT_KEY_AUDIENCE = "audience_strategy"
CONTEXT_OUTPUT_KEY = "trend_research"
AGENT_VERSION = "1.0"


class TrendResearchAgent(BaseAgent):
    """
    Identifies market opportunities, SEO opportunities, competitor positioning,
    trending topics, search intent, and content gaps.

    Reads ONLY from:
      context.get("product_intelligence")
      context.get("audience_strategy")

    Never reads raw user input.
    Writes result to context.set("trend_research", ...).

    Does NOT perform: content generation, marketing copy, or content planning.
    """

    name = "trend_research"

    def validate_input(self, request: AgentRequest) -> None:
        # user_input is a structural placeholder — this agent operates entirely
        # on Context. Accept any non-empty string so AgentRequest stays valid.
        if not request.user_input or not request.user_input.strip():
            raise ValidationError(
                "user_input must not be empty.", agent_name=self.name
            )

    def execute(self, request: AgentRequest, context: Context) -> dict[str, Any]:
        product_intelligence = context.get(CONTEXT_KEY_PRODUCT)
        if not product_intelligence:
            raise ExecutionError(
                "product_intelligence is missing from Context. "
                "Run the content_understanding agent first.",
                agent_name=self.name,
            )

        audience_strategy = context.get(CONTEXT_KEY_AUDIENCE)
        if not audience_strategy:
            raise ExecutionError(
                "audience_strategy is missing from Context. "
                "Run the audience_strategy agent first.",
                agent_name=self.name,
            )

        system_prompt = prompt_manager.render(
            PROMPT_NAME,
            few_shot_example=FEW_SHOT_EXAMPLE,
        )
        user_prompt = build_user_prompt(product_intelligence, audience_strategy)

        raw_response = llm.chat_completion(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
        )

        if not raw_response:
            raise ExecutionError(
                "LLM returned an empty response. Check GROQ_API_KEY.",
                agent_name=self.name,
            )

        trend_research = parser.parse(raw_response)

        context.set(CONTEXT_OUTPUT_KEY, trend_research.model_dump())

        return {
            "version": AGENT_VERSION,
            CONTEXT_OUTPUT_KEY: trend_research.model_dump(),
        }
