from __future__ import annotations

from pydantic import BaseModel, Field


class ContentCreatorResult(BaseModel):
    """
    Fully generated marketing content produced from the Content Plan.
    All fields are optional — the agent must never invent strategy.
    """

    blog_title: str = ""
    blog_intro: str = ""
    blog_body: str = ""
    blog_conclusion: str = ""

    linkedin_post: str = ""

    twitter_thread: list[str] = Field(default_factory=list)

    newsletter_subject: str = ""
    newsletter_body: str = ""

    landing_page_headline: str = ""
    landing_page_subheadline: str = ""
    landing_page_cta: str = ""

    instagram_caption: str = ""

    youtube_description: str = ""

    meta_title: str = ""
    meta_description: str = ""

    call_to_action: str = ""

    confidence_score: float = Field(default=0.0, ge=0.0, le=1.0)


class ContentCreatorRequest(BaseModel):
    """
    API request body for the content-creator endpoint.
    All four upstream dicts must be supplied so the endpoint is independently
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
