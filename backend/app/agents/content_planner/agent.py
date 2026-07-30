from __future__ import annotations

from typing import Any

from app.agents.base import BaseAgent
from app.agents.context import Context
from app.agents.exceptions import ExecutionError, ValidationError
from app.agents.models import AgentRequest
from app.agents.content_planner import parser
from app.agents.content_planner.prompts import PROMPT_NAME
from app.agents.content_planner.planner import build_user_prompt
from app.agents.content_planner.examples import FEW_SHOT_EXAMPLE
from app.agents.prompt_manager import prompt_manager
from app.services import llm

CONTEXT_KEY_PRODUCT = "product_intelligence"
CONTEXT_KEY_AUDIENCE = "audience_strategy"
CONTEXT_KEY_TRENDS = "trend_research"
CONTEXT_OUTPUT_KEY = "content_plan"
AGENT_VERSION = "1.0"


class ContentPlannerAgent(BaseAgent):
    """
    Transforms market intelligence into a structured content strategy.

    Reads ONLY from:
      context.get("product_intelligence")
      context.get("audience_strategy")
      context.get("trend_research")

    Never reads raw user input.
    Writes result to context.set("content_plan", ...).

    Does NOT generate: final marketing copy, finished blog posts,
    finished social posts, or any other final content.
    """

    name = "content_planner"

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

        trend_research = context.get(CONTEXT_KEY_TRENDS)
        if not trend_research:
            raise ExecutionError(
                "trend_research is missing from Context. "
                "Run the trend_research agent first.",
                agent_name=self.name,
            )

        system_prompt = prompt_manager.render(
            PROMPT_NAME,
            few_shot_example=FEW_SHOT_EXAMPLE,
        )
        user_prompt = build_user_prompt(
            product_intelligence, audience_strategy, trend_research
        )

        raw_response = llm.chat_completion(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
        )

        if not raw_response:
            raise ExecutionError(
                "LLM returned an empty response. Check GROQ_API_KEY.",
                agent_name=self.name,
            )

        content_plan = parser.parse(raw_response)

        context.set(CONTEXT_OUTPUT_KEY, content_plan.model_dump())

        return {
            "version": AGENT_VERSION,
            CONTEXT_OUTPUT_KEY: content_plan.model_dump(),
        }
