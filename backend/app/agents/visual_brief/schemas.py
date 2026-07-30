from __future__ import annotations

from pydantic import BaseModel, Field


class VisualBriefResult(BaseModel):
    """
    Structured visual design instructions for downstream image-generation models.
    The agent transforms optimized marketing content into visual briefs.
    All fields are optional — the agent must never invent unsupported claims.
    """

    hero_image_prompt: str = ""
    linkedin_banner_prompt: str = ""
    twitter_image_prompt: str = ""
    instagram_post_prompt: str = ""
    instagram_carousel_prompt: str = ""
    blog_feature_image_prompt: str = ""
    newsletter_header_prompt: str = ""
    thumbnail_prompt: str = ""
    infographic_prompt: str = ""

    illustration_style: str = ""
    photography_style: str = ""
    color_palette: list[str] = Field(default_factory=list)
    typography: str = ""
    layout_recommendations: list[str] = Field(default_factory=list)
    icon_style: str = ""
    branding_guidelines: str = ""
    visual_cta: str = ""
    negative_prompt: str = ""
    image_dimensions: dict[str, str] = Field(default_factory=dict)

    confidence_score: float = Field(default=0.0, ge=0.0, le=1.0)


class VisualBriefRequest(BaseModel):
    """
    API request body for the visual-brief endpoint.
    All six upstream dicts must be supplied so the endpoint is independently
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
    seo_optimized_content: dict = Field(
        ...,
        description="Structured SEOOptimizationResult dict from the seo-optimizer agent.",
    )
