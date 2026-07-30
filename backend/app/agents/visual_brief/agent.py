from __future__ import annotations

from typing import Any

from app.agents.base import BaseAgent
from app.agents.context import Context
from app.agents.exceptions import ExecutionError, ValidationError
from app.agents.models import AgentRequest
from app.agents.visual_brief import parser
from app.agents.visual_brief.prompts import PROMPT_NAME
from app.agents.visual_brief.designer import build_user_prompt
from app.agents.visual_brief.examples import FEW_SHOT_EXAMPLE
from app.agents.prompt_manager import prompt_manager
from app.services import llm

CONTEXT_KEY_PRODUCT = "product_intelligence"
CONTEXT_KEY_AUDIENCE = "audience_strategy"
CONTEXT_KEY_TRENDS = "trend_research"
CONTEXT_KEY_PLAN = "content_plan"
CONTEXT_KEY_CONTENT = "generated_content"
CONTEXT_KEY_SEO = "seo_optimized_content"
CONTEXT_OUTPUT_KEY = "visual_brief"
AGENT_VERSION = "1.0"


class VisualBriefAgent(BaseAgent):
    """
    Transforms optimized marketing content into structured visual design instructions.

    Reads ONLY from:
      context.get("product_intelligence")
      context.get("audience_strategy")
      context.get("trend_research")
      context.get("content_plan")
      context.get("generated_content")
      context.get("seo_optimized_content")

    Never reads raw user input.
    Writes result to context.set("visual_brief", ...).

    Does NOT generate images — it produces design instructions for downstream
    image-generation models to consume.
    """

    name = "visual_brief"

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

        content_plan = context.get(CONTEXT_KEY_PLAN)
        if not content_plan:
            raise ExecutionError(
                "content_plan is missing from Context. "
                "Run the content_planner agent first.",
                agent_name=self.name,
            )

        generated_content = context.get(CONTEXT_KEY_CONTENT)
        if not generated_content:
            raise ExecutionError(
                "generated_content is missing from Context. "
                "Run the content_creator agent first.",
                agent_name=self.name,
            )

        seo_optimized_content = context.get(CONTEXT_KEY_SEO)
        if not seo_optimized_content:
            raise ExecutionError(
                "seo_optimized_content is missing from Context. "
                "Run the seo_optimizer agent first.",
                agent_name=self.name,
            )

        system_prompt = prompt_manager.render(
            PROMPT_NAME,
            few_shot_example=FEW_SHOT_EXAMPLE,
        )
        user_prompt = build_user_prompt(
            product_intelligence,
            audience_strategy,
            trend_research,
            content_plan,
            generated_content,
            seo_optimized_content,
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

        result = parser.parse(raw_response)

        context.set(CONTEXT_OUTPUT_KEY, result.model_dump())

        return {
            "version": AGENT_VERSION,
            CONTEXT_OUTPUT_KEY: result.model_dump(),
        }
