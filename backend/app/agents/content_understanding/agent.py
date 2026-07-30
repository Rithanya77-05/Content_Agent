from __future__ import annotations

from typing import Any

from app.agents.base import BaseAgent
from app.agents.context import Context
from app.agents.exceptions import ExecutionError
from app.agents.models import AgentRequest
from app.agents.content_understanding import parser
from app.agents.content_understanding.prompts import PROMPT_NAME
from app.agents.prompt_manager import prompt_manager
from app.agents.content_understanding.examples import FEW_SHOT_EXAMPLE
from app.services import llm

# Context key used by all downstream agents to read this agent's output.
CONTEXT_KEY = "product_intelligence"

AGENT_VERSION = "1.0"


class ContentUnderstandingAgent(BaseAgent):
    """
    Converts raw product text into structured ProductIntelligence.

    Responsibilities (this agent only):
    - Build the system prompt
    - Call the LLM
    - Parse and validate the response
    - Store the result in Context under CONTEXT_KEY

    Does NOT perform: marketing strategy, SEO, audience selection,
    content generation, or trend research.
    """

    name = "content_understanding"

    def execute(self, request: AgentRequest, context: Context) -> dict[str, Any]:
        system_prompt = prompt_manager.render(
            PROMPT_NAME,
            few_shot_example=FEW_SHOT_EXAMPLE,
        )

        raw_response = llm.chat_completion(
            system_prompt=system_prompt,
            user_prompt=request.user_input,
        )

        if not raw_response:
            raise ExecutionError(
                "LLM returned an empty response. Check GROQ_API_KEY.",
                agent_name=self.name,
            )

        product_intelligence = parser.parse(raw_response)

        # Write into shared context so downstream agents can consume it
        # without re-calling the LLM.
        context.set(CONTEXT_KEY, product_intelligence.model_dump())

        return {
            "version": AGENT_VERSION,
            CONTEXT_KEY: product_intelligence.model_dump(),
        }
