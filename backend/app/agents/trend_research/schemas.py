from __future__ import annotations

from pydantic import BaseModel, Field


class TrendResearch(BaseModel):
    """
    Structured market intelligence inferred from ProductIntelligence and AudienceStrategy.
    All fields are optional — the agent must never invent unsupported facts.
    """

    trending_topics: list[str] = Field(default_factory=list)
    primary_keywords: list[str] = Field(default_factory=list)
    secondary_keywords: list[str] = Field(default_factory=list)
    long_tail_keywords: list[str] = Field(default_factory=list)
    competitor_positioning: list[str] = Field(default_factory=list)
    market_opportunities: list[str] = Field(default_factory=list)
    search_intent: str = ""
    content_gaps: list[str] = Field(default_factory=list)
    industry_trends: list[str] = Field(default_factory=list)
    recommended_hashtags: list[str] = Field(default_factory=list)
    platform_trends: list[str] = Field(default_factory=list)
    seasonal_opportunities: list[str] = Field(default_factory=list)
    emerging_topics: list[str] = Field(default_factory=list)
    recommended_angles: list[str] = Field(default_factory=list)
    keyword_clusters: list[str] = Field(default_factory=list)
    confidence_score: float = Field(default=0.0, ge=0.0, le=1.0)


class TrendResearchRequest(BaseModel):
    """
    API request body for the trend-research endpoint.
    Both product_intelligence and audience_strategy must be supplied by the
    caller so the endpoint is independently testable without a live pipeline.
    """

    product_intelligence: dict = Field(
        ...,
        description="Structured ProductIntelligence dict from the content-understanding agent.",
    )
    audience_strategy: dict = Field(
        ...,
        description="Structured AudienceStrategy dict from the audience-strategy agent.",
    )
