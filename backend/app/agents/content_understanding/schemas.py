from __future__ import annotations

from pydantic import BaseModel, Field


class ProductIntelligence(BaseModel):
    """
    Structured business intelligence extracted from raw product text.
    All fields are optional — the agent must never invent missing information.
    """

    product_name: str = ""
    product_category: str = ""
    short_description: str = ""
    long_description: str = ""
    target_problem: str = ""
    key_features: list[str] = Field(default_factory=list)
    benefits: list[str] = Field(default_factory=list)
    use_cases: list[str] = Field(default_factory=list)
    competitive_advantages: list[str] = Field(default_factory=list)
    technical_stack: list[str] = Field(default_factory=list)
    supported_platforms: list[str] = Field(default_factory=list)
    pricing_model: str = ""
    confidence_score: float = Field(default=0.0, ge=0.0, le=1.0)


class ContentUnderstandingRequest(BaseModel):
    product_text: str = Field(..., min_length=1, description="Raw product description or update text.")
