from __future__ import annotations

from pydantic import BaseModel, Field


class ContentPlan(BaseModel):
    """
    Structured content strategy inferred from ProductIntelligence, AudienceStrategy,
    and TrendResearch. All fields are optional — the agent must never invent content.
    """

    campaign_objective: str = ""
    campaign_theme: str = ""
    storytelling_angle: str = ""
    content_pillars: list[str] = Field(default_factory=list)
    recommended_platforms: list[str] = Field(default_factory=list)
    publishing_sequence: list[str] = Field(default_factory=list)
    posting_schedule: str = ""
    hook_strategy: str = ""
    cta_strategy: str = ""
    blog_outline: list[str] = Field(default_factory=list)
    social_content_plan: list[str] = Field(default_factory=list)
    newsletter_outline: list[str] = Field(default_factory=list)
    landing_page_structure: list[str] = Field(default_factory=list)
    keyword_allocation: list[str] = Field(default_factory=list)
    hashtag_allocation: list[str] = Field(default_factory=list)
    platform_priorities: list[str] = Field(default_factory=list)
    success_metrics: list[str] = Field(default_factory=list)
    estimated_content_count: int = Field(default=0, ge=0)
    confidence_score: float = Field(default=0.0, ge=0.0, le=1.0)


class ContentPlannerRequest(BaseModel):
    """
    API request body for the content-planner endpoint.
    All three upstream dicts must be supplied so the endpoint is independently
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
