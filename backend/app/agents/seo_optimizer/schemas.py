from __future__ import annotations

from pydantic import BaseModel, Field


class SEOOptimizationResult(BaseModel):
    """
    SEO-optimized content produced by improving the generated_content output.
    The agent optimizes — it never regenerates or reinvents strategy.
    All fields are optional; the agent must never invent unsupported claims.
    """

    optimized_blog: str = ""
    optimized_linkedin: str = ""
    optimized_newsletter: str = ""
    optimized_landing_page: str = ""

    optimized_meta_title: str = ""
    optimized_meta_description: str = ""

    optimized_keywords: list[str] = Field(default_factory=list)
    keyword_density: dict[str, float] = Field(default_factory=dict)

    internal_link_suggestions: list[str] = Field(default_factory=list)
    external_link_suggestions: list[str] = Field(default_factory=list)

    heading_improvements: list[str] = Field(default_factory=list)
    image_alt_text: list[str] = Field(default_factory=list)

    seo_score: int = Field(default=0, ge=0, le=100)
    readability_score: int = Field(default=0, ge=0, le=100)

    improvement_summary: str = ""

    confidence_score: float = Field(default=0.0, ge=0.0, le=1.0)


class SEOOptimizerRequest(BaseModel):
    """
    API request body for the seo-optimizer endpoint.
    All five upstream dicts must be supplied so the endpoint is independently
    testable without a live pipeline.
    """

    product_intelligence: dict = Field(
        ...,
        description="Structured ProductIntelligence dict from the content-understanding agent.",
    )
    audience_strategy: dict = Field(
        ...,
        description="Structured AudienceStrategy dict from the audience-strategy agent.",
    )
    trend_research: dict = Field(
        ...,
        description="Structured TrendResearch dict from the trend-research agent.",
    )
    content_plan: dict = Field(
        ...,
        description="Structured ContentPlan dict from the content-planner agent.",
    )
    generated_content: dict = Field(
        ...,
        description="Structured ContentCreatorResult dict from the content-creator agent.",
    )
