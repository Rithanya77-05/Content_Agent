from __future__ import annotations

import json
from typing import Any


def build_user_prompt(product_intelligence: dict[str, Any]) -> str:
    """
    Serialise the ProductIntelligence dict into the user-prompt string
    sent to the LLM.

    Keeping this transformation outside the agent makes it independently
    testable and keeps agent.py focused on orchestration only.
    """
    return json.dumps(product_intelligence, indent=2)
