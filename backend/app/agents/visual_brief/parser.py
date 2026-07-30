from __future__ import annotations

import json
import re

from pydantic import ValidationError as PydanticValidationError

from app.agents.visual_brief.schemas import VisualBriefResult
from app.agents.exceptions import ExecutionError

_FENCE_RE = re.compile(r"```(?:json)?\s*(.*?)\s*```", re.DOTALL)


def parse(raw: str) -> VisualBriefResult:
    """
    Convert a raw LLM string into a validated VisualBriefResult model.

    Steps:
      1. Strip markdown code fences if present.
      2. Parse as JSON.
      3. Validate against VisualBriefResult schema.
      4. Raise ExecutionError with a clear message on any failure.
    """
    if not raw or not raw.strip():
        raise ExecutionError(
            "LLM returned an empty response. Ensure GROQ_API_KEY is set.",
            agent_name="visual_brief",
        )

    cleaned = _strip_fences(raw.strip())

    try:
        payload = json.loads(cleaned)
    except json.JSONDecodeError as exc:
        raise ExecutionError(
            f"LLM response is not valid JSON: {exc}",
            agent_name="visual_brief",
        ) from exc

    try:
        return VisualBriefResult.model_validate(payload)
    except PydanticValidationError as exc:
        raise ExecutionError(
            f"LLM response does not match the expected schema: {exc}",
            agent_name="visual_brief",
        ) from exc


def _strip_fences(text: str) -> str:
    match = _FENCE_RE.search(text)
    return match.group(1) if match else text
