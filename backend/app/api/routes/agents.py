from fastapi import APIRouter
import json

from app.agents.content_understanding.schemas import ContentUnderstandingRequest
from app.agents.audience_strategy.schemas import AudienceStrategyRequest
from app.agents.trend_research.schemas import TrendResearchRequest
from app.agents.content_planner.schemas import ContentPlannerRequest
from app.agents.content_creator.schemas import ContentCreatorRequest
from app.agents.seo_optimizer.schemas import SEOOptimizerRequest
from app.agents.visual_brief.schemas import VisualBriefRequest
from app.agents.context import Context
from app.agents.executor import executor
from app.agents.models import AgentRequest, AgentResponse

router = APIRouter()


@router.post(
    "/content-understanding",
    response_model=AgentResponse,
    summary="Extract structured product intelligence from raw product text.",
)
def run_content_understanding(body: ContentUnderstandingRequest) -> AgentResponse:
    request = AgentRequest(
        agent_name="content_understanding",
        user_input=body.product_text,
    )
    return executor.run(request)


@router.post(
    "/audience-strategy",
    response_model=AgentResponse,
    summary="Infer target audience and messaging strategy from structured product intelligence.",
)
def run_audience_strategy(body: AudienceStrategyRequest) -> AgentResponse:
    context = Context({"product_intelligence": body.product_intelligence})
    request = AgentRequest(
        agent_name="audience_strategy",
        user_input=json.dumps(body.product_intelligence),
    )
    return executor.run(request, context=context)


@router.post(
    "/trend-research",
    response_model=AgentResponse,
    summary="Identify market opportunities, trending topics, and SEO opportunities.",
)
def run_trend_research(body: TrendResearchRequest) -> AgentResponse:
    context = Context({
        "product_intelligence": body.product_intelligence,
        "audience_strategy": body.audience_strategy,
    })
    request = AgentRequest(
        agent_name="trend_research",
        user_input=json.dumps({
            "product_intelligence": body.product_intelligence,
            "audience_strategy": body.audience_strategy,
        }),
    )
    return executor.run(request, context=context)


@router.post(
    "/content-planner",
    response_model=AgentResponse,
    summary="Transform market intelligence into a structured content strategy plan.",
)
def run_content_planner(body: ContentPlannerRequest) -> AgentResponse:
    context = Context({
        "product_intelligence": body.product_intelligence,
        "audience_strategy": body.audience_strategy,
        "trend_research": body.trend_research,
    })
    request = AgentRequest(
        agent_name="content_planner",
        user_input=json.dumps({
            "product_intelligence": body.product_intelligence,
            "audience_strategy": body.audience_strategy,
            "trend_research": body.trend_research,
        }),
    )
    return executor.run(request, context=context)


@router.post(
    "/content-creator",
    response_model=AgentResponse,
    summary="Generate complete marketing content from the structured content plan.",
)
def run_content_creator(body: ContentCreatorRequest) -> AgentResponse:
    context = Context({
        "product_intelligence": body.product_intelligence,
        "audience_strategy": body.audience_strategy,
        "trend_research": body.trend_research,
        "content_plan": body.content_plan,
    })
    request = AgentRequest(
        agent_name="content_creator",
        user_input=json.dumps({
            "product_intelligence": body.product_intelligence,
            "audience_strategy": body.audience_strategy,
            "trend_research": body.trend_research,
            "content_plan": body.content_plan,
        }),
    )
    return executor.run(request, context=context)


@router.post(
    "/seo-optimizer",
    response_model=AgentResponse,
    summary="Optimize generated marketing content for SEO.",
)
def run_seo_optimizer(body: SEOOptimizerRequest) -> AgentResponse:
    context = Context({
        "product_intelligence": body.product_intelligence,
        "audience_strategy": body.audience_strategy,
        "trend_research": body.trend_research,
        "content_plan": body.content_plan,
        "generated_content": body.generated_content,
    })
    request = AgentRequest(
        agent_name="seo_optimizer",
        user_input=json.dumps({
            "product_intelligence": body.product_intelligence,
            "audience_strategy": body.audience_strategy,
            "trend_research": body.trend_research,
            "content_plan": body.content_plan,
            "generated_content": body.generated_content,
        }),
    )
    return executor.run(request, context=context)


@router.post(
    "/visual-brief",
    response_model=AgentResponse,
    summary="Transform optimized content into visual design instructions.",
)
def run_visual_brief(body: VisualBriefRequest) -> AgentResponse:
    context = Context({
        "product_intelligence": body.product_intelligence,
        "audience_strategy": body.audience_strategy,
        "trend_research": body.trend_research,
        "content_plan": body.content_plan,
        "generated_content": body.generated_content,
        "seo_optimized_content": body.seo_optimized_content,
    })
    request = AgentRequest(
        agent_name="visual_brief",
        user_input=json.dumps({
            "product_intelligence": body.product_intelligence,
            "audience_strategy": body.audience_strategy,
            "trend_research": body.trend_research,
            "content_plan": body.content_plan,
            "generated_content": body.generated_content,
            "seo_optimized_content": body.seo_optimized_content,
        }),
    )
    return executor.run(request, context=context)
