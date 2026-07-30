from __future__ import annotations

import json
from typing import Any


def build_user_prompt(
    product_intelligence: dict[str, Any],
    audience_strategy: dict[str, Any],
) -> str:
    """
    Combine ProductIntelligence and AudienceStrategy into the user-prompt
    string sent to the LLM.

    Keeping this transformation outside the agent makes it independently
    testable and keeps agent.py focused on orchestration only.
    """
    payload = {
        "product_intelligence": product_intelligence,
        "audience_strategy": audience_strategy,
    }
    return json.dumps(payload, indent=2)
