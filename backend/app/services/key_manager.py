"""
Thread-safe Groq API key manager with cooldown tracking.

Responsibilities
----------------
- Hold a pre-built Groq client per key (never recreated).
- On HTTP 429: record a per-key cooldown deadline parsed from the error.
- On every request: skip keys that are still cooling down.
- When all keys are cooling down: raise AllKeysExhaustedError with the
  time until the soonest key recovers.
- Expire cooldowns automatically — no manual reset required.

Public API (consumed only by llm.py)
--------------------------------------
    manager.acquire()                  -> (index, label, client)
    manager.mark_rate_limited(i, exc)  -> records cooldown, returns seconds
    manager.key_count                  -> int
"""
from __future__ import annotations

import re
import threading
import time
from dataclasses import dataclass, field
from typing import Any, Optional

from groq import Groq, RateLimitError

from app.core.logging import get_logger

logger = get_logger(__name__)

# Default cooldown when no retry-after information is available.
_DEFAULT_COOLDOWN_SECONDS: float = 120.0

# Regex patterns for Groq's "Please try again in Xm Y.Zs" message format.
# Handles: "1m29.856s", "29.856s", "2m", "90s", "1m29s"
_RETRY_MINUTES_PATTERN = re.compile(r"(?P<minutes>\d+)\s*m", re.IGNORECASE)
_RETRY_SECONDS_PATTERN = re.compile(r"(?P<seconds>\d+(?:\.\d+)?)\s*s", re.IGNORECASE)


# ---------------------------------------------------------------------------
# Exceptions
# ---------------------------------------------------------------------------

class AllKeysExhaustedError(RuntimeError):
    """Raised when every configured Groq API key is on cooldown."""


# ---------------------------------------------------------------------------
# Internal state per key
# ---------------------------------------------------------------------------

@dataclass
class _KeyState:
    key: str
    client: Groq
    # Monotonic timestamp after which this key is available again.
    # None means the key is currently active (no cooldown).
    available_at: Optional[float] = field(default=None)
    cooldown_seconds: Optional[float] = field(default=None)
    cooldown_started_at: Optional[float] = field(default=None)

    def is_available(self) -> bool:
        if self.available_at is None:
            return True
        if time.monotonic() >= self.available_at:
            self.available_at = None
            self.cooldown_seconds = None
            self.cooldown_started_at = None
            return True
        return False

    def seconds_until_available(self) -> float:
        if self.available_at is None:
            return 0.0
        remaining = self.available_at - time.monotonic()
        return max(0.0, remaining)


# ---------------------------------------------------------------------------
# Retry-after parser
# ---------------------------------------------------------------------------

def _parse_retry_seconds(exc: Any) -> float:
    """
    Extract the retry-after duration from a Groq RateLimitError.

    Sources tried in order:
      1. retry-after HTTP response header  (numeric seconds)
      2. error body message text           ("Please try again in 1m29.856s")
      3. str(exc) fallback                 (same pattern)
      4. _DEFAULT_COOLDOWN_SECONDS         (120 s)
    """
    # --- Source 1: retry-after header ---
    try:
        header_val = exc.response.headers.get("retry-after", "").strip()
        if header_val:
            return float(header_val)
    except Exception:
        pass

    # --- Sources 2 & 3: text message ---
    candidates: list[str] = []
    try:
        if isinstance(exc.body, dict):
            msg = exc.body.get("error", {}).get("message", "")
            if msg:
                candidates.append(msg)
    except Exception:
        pass
    candidates.append(str(exc))

    for text in candidates:
        # Find "try again in …" substring first to avoid false matches.
        snippet_match = re.search(r"try again in\s+(.+)$", text, re.IGNORECASE)
        snippet = snippet_match.group(1) if snippet_match else text

        minutes_match = _RETRY_MINUTES_PATTERN.search(snippet)
        seconds_match = _RETRY_SECONDS_PATTERN.search(snippet)
        minutes = float(minutes_match.group("minutes")) if minutes_match else 0.0
        seconds = float(seconds_match.group("seconds")) if seconds_match else 0.0
        total = minutes * 60 + seconds
        if total > 0:
            return total

    return _DEFAULT_COOLDOWN_SECONDS


# ---------------------------------------------------------------------------
# Key manager
# ---------------------------------------------------------------------------

class GroqKeyManager:
    """
    Manages a pool of Groq API keys with per-key cooldown tracking.

    Thread-safety
    -------------
    All mutable state (_states, _preferred_index) is protected by a single
    RLock.  acquire() and mark_rate_limited() are the only writers.

    acquire() scans the key list starting from _preferred_index and returns
    the first key whose cooldown has expired (or was never set).  It does NOT
    advance _preferred_index on success — the same key is reused until it
    hits a rate limit, which matches Groq's per-key daily quota model.

    mark_rate_limited() sets the cooldown deadline for a specific key index
    and advances _preferred_index to the next available key so the next
    acquire() call skips the cooling-down key immediately.
    """

    def __init__(self, keys: list[str]) -> None:
        if not keys:
            raise AllKeysExhaustedError(
                "No Groq API keys are configured. "
                "Set GROQ_API_KEY or GROQ_API_KEY_1 … GROQ_API_KEY_N in backend/.env"
            )

        self._states: list[_KeyState] = [
            _KeyState(key=k, client=Groq(api_key=k)) for k in keys
        ]
        self._preferred_index: int = 0
        self._lock: threading.RLock = threading.RLock()

        logger.info(
            "Groq key manager initialised with %d key(s). Starting on Key #1.",
            len(keys),
        )

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    @property
    def key_count(self) -> int:
        return len(self._states)

    def acquire(self) -> tuple[int, str, Groq]:
        """
        Return (index, label, client) for the first available key.

        Scans from _preferred_index, wrapping around once, so recently
        recovered keys are considered before giving up.

        Raises AllKeysExhaustedError if every key is still cooling down,
        with the number of seconds until the soonest key recovers.
        """
        with self._lock:
            n = len(self._states)

            for offset in range(n):
                idx   = (self._preferred_index + offset) % n
                state = self._states[idx]

                was_on_cooldown = state.available_at is not None
                if state.is_available():
                    if was_on_cooldown:
                        logger.info("Key #%d cooldown expired. Returning to active pool.", idx + 1)
                    label = f"Key #{idx + 1}"
                    self._preferred_index = idx
                    return idx, label, state.client

            # All keys are cooling down — find the soonest recovery.
            soonest = min(s.seconds_until_available() for s in self._states)
            raise AllKeysExhaustedError(
                f"All Groq API keys are temporarily rate-limited. "
                f"Next key becomes available in {soonest:.0f} seconds."
            )

    def mark_rate_limited(self, index: int, exc: RateLimitError) -> float:
        """
        Record a cooldown for the key at `index` and advance _preferred_index.

        Returns the cooldown duration in seconds (for logging).
        """
        with self._lock:
            cooldown = _parse_retry_seconds(exc)
            state    = self._states[index]
            label    = f"Key #{index + 1}"

            state.available_at = time.monotonic() + cooldown
            state.cooldown_seconds = cooldown
            state.cooldown_started_at = time.monotonic()
            logger.warning(
                "Key #%d hit rate limit. Cooldown: %.0f seconds.",
                index + 1, cooldown,
            )

            # Re-check the same key on the next acquire attempt. If it is
            # still cooling down, acquire() will skip it and move to the next
            # available key; once its cooldown expires, it becomes eligible
            # again before we continue scanning forward.
            self._preferred_index = index

            return cooldown

    def status(self) -> list[dict]:
        """Return a snapshot of all key states (for diagnostics / health endpoint)."""
        with self._lock:
            now = time.monotonic()
            result = []
            for i, s in enumerate(self._states):
                if s.available_at is None or now >= s.available_at:
                    state_str = "active"
                    remaining = 0.0
                else:
                    state_str = "cooldown"
                    remaining = round(s.available_at - now, 1)
                result.append({
                    "key_index":  i + 1,
                    "state":      state_str,
                    "cooldown_remaining_seconds": remaining,
                })
            return result
