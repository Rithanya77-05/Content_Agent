from __future__ import annotations

import json
from typing import Any


def build_user_prompt(
    product_intelligence: dict[str, Any],
    audience_strategy: dict[str, Any],
    trend_research: dict[str, Any],
    content_plan: dict[str, Any],
    generated_content: dict[str, Any],
    seo_optimized_content: dict[str, Any],
) -> str:
    """
    Combine all six upstream context objects into the user-prompt string
    sent to the LLM.

    Keeping this transformation outside the agent makes it independently
    testable and keeps agent.py focused on orchestration only.
    """
    payload = {
        "product_intelligence": product_intelligence,
        "audience_strategy": audience_strategy,
        "trend_research": trend_research,
        "content_plan": content_plan,
        "generated_content": generated_content,
        "seo_optimized_content": seo_optimized_content,
    }
    return json.dumps(payload, indent=0, separators=(",", ":"))
