from __future__ import annotations

import json
import re

from pydantic import ValidationError as PydanticValidationError

from app.agents.seo_optimizer.schemas import SEOOptimizationResult
from app.agents.exceptions import ExecutionError

_FENCE_RE = re.compile(r"```(?:json)?\s*(.*?)\s*```", re.DOTALL)


def parse(raw: str) -> SEOOptimizationResult:
    """
    Convert a raw LLM string into a validated SEOOptimizationResult model.

    Steps:
      1. Strip markdown code fences if present.
      2. Parse as JSON.
      3. Validate against SEOOptimizationResult schema.
      4. Raise ExecutionError with a clear message on any failure.
    """
    if not raw or not raw.strip():
        raise ExecutionError(
            "LLM returned an empty response. Ensure GROQ_API_KEY is set.",
            agent_name="seo_optimizer",
        )

    cleaned = _strip_fences(raw.strip())

    try:
        payload = json.loads(cleaned)
    except json.JSONDecodeError as exc:
        raise ExecutionError(
            f"LLM response is not valid JSON: {exc}",
            agent_name="seo_optimizer",
        ) from exc

    try:
        return SEOOptimizationResult.model_validate(payload)
    except PydanticValidationError as exc:
        raise ExecutionError(
            f"LLM response does not match the expected schema: {exc}",
            agent_name="seo_optimizer",
        ) from exc


def _strip_fences(text: str) -> str:
    match = _FENCE_RE.search(text)
    return match.group(1) if match else text
