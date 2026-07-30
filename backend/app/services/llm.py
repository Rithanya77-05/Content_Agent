"""
LLM service — Groq chat completion with cooldown-aware key rotation.

Public surface (unchanged):
    chat_completion(system_prompt, user_prompt, model, temperature) -> str

Rotation behaviour
------------------
Before every attempt:
  - Call manager.acquire() to get the first non-cooling-down key.
  - If all keys are cooling down, acquire() raises AllKeysExhaustedError
    immediately — no wasted HTTP request is made.

On RateLimitError (HTTP 429):
  - Call manager.mark_rate_limited(index, exc) to record the cooldown.
  - Loop back to acquire() for the next available key.

On any other error:
  - Raise RuntimeError immediately — no rotation, no retry.
"""
from __future__ import annotations

from groq import (
    AuthenticationError,
    NotFoundError,
    RateLimitError,
    APIConnectionError,
    APIStatusError,
)

from app.core.config import settings
from app.core.logging import get_logger
from app.services.key_manager import AllKeysExhaustedError, GroqKeyManager

logger = get_logger(__name__)

# Module-level manager — initialised once at import time.
_manager: GroqKeyManager = GroqKeyManager(settings.groq_api_keys)


def chat_completion(
    system_prompt: str,
    user_prompt: str,
    model: str = "llama-3.3-70b-versatile",
    temperature: float = 0.0,
) -> str:
    """
    Send a chat completion request to Groq and return the raw response string.

    Iterates over all configured keys at most once per call.
    Keys that are still in cooldown are skipped without making an HTTP request.
    """
    for attempt in range(_manager.key_count):
        # --- pre-flight: get the first available (non-cooling-down) key ---
        try:
            index, label, client = _manager.acquire()
        except AllKeysExhaustedError as exc:
            raise RuntimeError(str(exc)) from exc

        logger.info(
            "Using Groq %s (attempt %d/%d) | model=%s",
            label, attempt + 1, _manager.key_count, model,
        )

        try:
            response = client.chat.completions.create(
                model=model,
                temperature=temperature,
                response_format={"type": "json_object"},
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user",   "content": user_prompt},
                ],
            )
            content = response.choices[0].message.content or ""
            logger.info(
                "Request succeeded using Groq %s | model=%s | chars=%d",
                label, model, len(content),
            )
            return content

        except RateLimitError as exc:
            cooldown = _manager.mark_rate_limited(index, exc)
            logger.warning(
                "Groq %s rate-limited. Cooldown: %.0f s. Trying next key.",
                label, cooldown,
            )
            # Loop — acquire() will skip this key until cooldown expires.

        except AuthenticationError as exc:
            raise RuntimeError(
                f"Groq authentication failed on {label} — "
                f"check that the key is valid. Detail: {exc}"
            ) from exc

        except NotFoundError as exc:
            raise RuntimeError(
                f"Model '{model}' not found on your Groq account. Detail: {exc}"
            ) from exc

        except APIConnectionError as exc:
            raise RuntimeError(
                f"Network error connecting to Groq API. Detail: {exc}"
            ) from exc

        except APIStatusError as exc:
            raise RuntimeError(
                f"Groq API error (HTTP {exc.status_code}). Detail: {exc}"
            ) from exc

        except Exception as exc:
            logger.error("Unexpected LLM error on %s: %s", label, exc)
            raise RuntimeError(f"Unexpected LLM error: {exc}") from exc

    # acquire() already raises AllKeysExhaustedError before we get here,
    # but keep this as a safety net.
    raise RuntimeError(
        "All configured Groq API keys have reached their rate limit."
    )
