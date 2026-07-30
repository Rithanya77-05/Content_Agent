from __future__ import annotations

import json
from typing import Any

from fastapi import APIRouter
from pydantic import BaseModel, Field

from app.agents.context import Context
from app.agents.executor import executor
from app.agents.models import AgentRequest, AgentResponse
from app.core.logging import get_logger

logger = get_logger(__name__)

router = APIRouter()


class PipelineRequest(BaseModel):
    product_text: str = Field(..., min_length=1, description="Raw product description.")


class PipelineResponse(BaseModel):
    success: bool
    stages: dict[str, Any] = Field(default_factory=dict)
    context: dict[str, Any] = Field(default_factory=dict)
    error: str | None = None


def _run_stage(
    agent_name: str,
    user_input: str,
    context: Context,
    stages: dict[str, Any],
) -> bool:
    """
    Run one agent stage. Returns True on success, False on failure.
    Appends the AgentResponse summary to stages regardless of outcome.
    """
    request = AgentRequest(agent_name=agent_name, user_input=user_input)
    response: AgentResponse = executor.run(request, context=context)

    stages[agent_name] = {
        "success": response.success,
        "execution_time": response.execution_time,
        "error": response.error,
    }

    if not response.success:
        logger.error("Pipeline halted at stage '%s': %s", agent_name, response.error)

    return response.success


@router.post(
    "/run",
    response_model=PipelineResponse,
    summary="Run the full pipeline: Content Understanding → Audience Strategy → Trend Research → Content Planning → Content Creator → SEO Optimizer → Visual Brief.",
)
def run_pipeline(body: PipelineRequest) -> PipelineResponse:
    """
    Execute all seven agents sequentially through a single shared Context.

    Pipeline:
      1. content_understanding  — raw text → product_intelligence
      2. audience_strategy      — product_intelligence → audience_strategy
      3. trend_research         — product_intelligence + audience_strategy → trend_research
      4. content_planner        — all three → content_plan
      5. content_creator        — all four → generated_content
      6. seo_optimizer          — all five → seo_optimized_content
      7. visual_brief           — all six  → visual_brief

    Halts immediately if any stage fails and returns the partial Context
    alongside the per-stage execution summary.
    """
    context = Context()
    stages: dict[str, Any] = {}

    # Stage 1 — Content Understanding
    # user_input is the raw product text; this is the only agent that reads it.
    if not _run_stage("content_understanding", body.product_text, context, stages):
        return PipelineResponse(
            success=False,
            stages=stages,
            context=context.to_dict(),
            error=stages["content_understanding"]["error"],
        )

    # Stages 2-7 use a placeholder user_input; they operate entirely on Context.
    placeholder = "pipeline"

    if not _run_stage("audience_strategy", placeholder, context, stages):
        return PipelineResponse(
            success=False,
            stages=stages,
            context=context.to_dict(),
            error=stages["audience_strategy"]["error"],
        )

    if not _run_stage("trend_research", placeholder, context, stages):
        return PipelineResponse(
            success=False,
            stages=stages,
            context=context.to_dict(),
            error=stages["trend_research"]["error"],
        )

    if not _run_stage("content_planner", placeholder, context, stages):
        return PipelineResponse(
            success=False,
            stages=stages,
            context=context.to_dict(),
            error=stages["content_planner"]["error"],
        )

    if not _run_stage("content_creator", placeholder, context, stages):
        return PipelineResponse(
            success=False,
            stages=stages,
            context=context.to_dict(),
            error=stages["content_creator"]["error"],
        )

    if not _run_stage("seo_optimizer", placeholder, context, stages):
        return PipelineResponse(
            success=False,
            stages=stages,
            context=context.to_dict(),
            error=stages["seo_optimizer"]["error"],
        )

    if not _run_stage("visual_brief", placeholder, context, stages):
        return PipelineResponse(
            success=False,
            stages=stages,
            context=context.to_dict(),
            error=stages["visual_brief"]["error"],
        )

    return PipelineResponse(
        success=True,
        stages=stages,
        context=context.to_dict(),
    )
