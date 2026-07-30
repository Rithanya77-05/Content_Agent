from __future__ import annotations

from pydantic import BaseModel, Field


class AudienceStrategy(BaseModel):
    """
    Structured audience and messaging strategy inferred from ProductIntelligence.
    All fields are optional — the agent must never invent missing information.
    """

    primary_audience: str = ""
    secondary_audiences: list[str] = Field(default_factory=list)
    buyer_personas: list[str] = Field(default_factory=list)
    industry: str = ""
    business_size: str = ""
    decision_makers: list[str] = Field(default_factory=list)
    pain_points: list[str] = Field(default_factory=list)
    motivations: list[str] = Field(default_factory=list)
    objections: list[str] = Field(default_factory=list)
    business_goals: list[str] = Field(default_factory=list)
    preferred_platforms: list[str] = Field(default_factory=list)
    preferred_content_formats: list[str] = Field(default_factory=list)
    recommended_tone: str = ""
    messaging_angle: str = ""
    value_proposition: str = ""
    call_to_action_style: str = ""
    technical_level: str = ""
    customer_journey_stage: str = ""
    confidence_score: float = Field(default=0.0, ge=0.0, le=1.0)


class AudienceStrategyRequest(BaseModel):
    """
    API request body for the audience-strategy endpoint.
    product_intelligence must be supplied by the caller (sourced from a prior
    content-understanding run) so the endpoint is independently testable.
    """

    product_intelligence: dict = Field(
        ...,
        description="Structured ProductIntelligence dict produced by the content-understanding agent.",
    )
