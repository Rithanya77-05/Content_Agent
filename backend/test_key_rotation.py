"""
Test suite for GroqKeyManager cooldown system + config.groq_api_keys.
Run from backend/: python test_key_rotation.py
No network calls — all Groq interactions are mocked.
"""
from __future__ import annotations

import json
import os
import sys
import threading
import time
import unittest.mock as mock

# ---------------------------------------------------------------------------
# Colour helpers
# ---------------------------------------------------------------------------
PASS = "\033[32mPASS\033[0m"
FAIL = "\033[31mFAIL\033[0m"
_failures = 0


def check(label: str, condition: bool, detail: str = "") -> None:
    global _failures
    if condition:
        print(f"  [{PASS}] {label}")
    else:
        print(f"  [{FAIL}] {label}" + (f"  —  {detail}" if detail else ""))
        _failures += 1


# ---------------------------------------------------------------------------
# Imports
# ---------------------------------------------------------------------------
from app.services.key_manager import (   # noqa: E402
    AllKeysExhaustedError,
    GroqKeyManager,
    _parse_retry_seconds,
    _DEFAULT_COOLDOWN_SECONDS,
)
from app.core.config import Settings     # noqa: E402


# ---------------------------------------------------------------------------
# Mock helpers
# ---------------------------------------------------------------------------

def _make_rate_limit_error(
    header_retry: str | None = None,
    body_message: str | None = None,
) -> object:
    """Build a mock RateLimitError with controllable header and body."""
    import httpx
    from groq import RateLimitError

    headers = {}
    if header_retry is not None:
        headers["retry-after"] = header_retry

    body = {}
    if body_message is not None:
        body = {"error": {"message": body_message}}

    req  = httpx.Request("POST", "https://api.groq.com/")
    resp = httpx.Response(
        429,
        headers=headers,
        content=json.dumps(body).encode(),
        request=req,
    )
    return RateLimitError("rate limit", response=resp, body=body or None)


# ---------------------------------------------------------------------------
# 1. _parse_retry_seconds — all sources
# ---------------------------------------------------------------------------
print("\n1. _parse_retry_seconds")

exc_hdr = _make_rate_limit_error(header_retry="89")
check("header: 89 = 89.0 s", _parse_retry_seconds(exc_hdr) == 89.0)

exc_msg_full = _make_rate_limit_error(body_message="Please try again in 1m29.856s")
check("body: 1m29.856s = 89.856 s",
      abs(_parse_retry_seconds(exc_msg_full) - 89.856) < 0.001)

exc_msg_min = _make_rate_limit_error(body_message="Please try again in 2m")
check("body: 2m = 120.0 s", _parse_retry_seconds(exc_msg_min) == 120.0)

exc_msg_sec = _make_rate_limit_error(body_message="Please try again in 45.5s")
check("body: 45.5s = 45.5 s", _parse_retry_seconds(exc_msg_sec) == 45.5)

exc_none = _make_rate_limit_error()   # no header, no body message
check(f"no info = default {_DEFAULT_COOLDOWN_SECONDS} s",
      _parse_retry_seconds(exc_none) == _DEFAULT_COOLDOWN_SECONDS)

# Header takes priority over body message
exc_both = _make_rate_limit_error(header_retry="30", body_message="Please try again in 2m")
check("header beats body (30 vs 120)", _parse_retry_seconds(exc_both) == 30.0)


# ---------------------------------------------------------------------------
# 2. acquire() — basic happy path
# ---------------------------------------------------------------------------
print("\n2. acquire() — basic happy path")

mgr = GroqKeyManager(["key-A", "key-B", "key-C"])
idx, label, client = mgr.acquire()
check("starts on Key #1", idx == 0 and label == "Key #1")
check("client is Groq instance", client is not None)


# ---------------------------------------------------------------------------
# 3. mark_rate_limited() + acquire() skips cooling key
# ---------------------------------------------------------------------------
print("\n3. mark_rate_limited() + skip on cooldown")

mgr2 = GroqKeyManager(["key-A", "key-B", "key-C"])
idx0, label0, _ = mgr2.acquire()
check("initial key is #1", idx0 == 0)

exc_rl = _make_rate_limit_error(header_retry="60")
cooldown = mgr2.mark_rate_limited(0, exc_rl)
check("cooldown returned is 60 s", cooldown == 60.0)

# Key #1 is now cooling — acquire() must return Key #2
idx1, label1, _ = mgr2.acquire()
check("skips Key #1, returns Key #2", idx1 == 1 and label1 == "Key #2")


# ---------------------------------------------------------------------------
# 4. Cooldown expiry — key returns to pool automatically
# ---------------------------------------------------------------------------
print("\n4. Cooldown expiry (time-travel via mock)")

mgr3 = GroqKeyManager(["key-X", "key-Y"])
exc_short = _make_rate_limit_error(header_retry="1")
mgr3.mark_rate_limited(0, exc_short)

# Immediately after marking: Key #1 is cooling
idx_now, _, _ = mgr3.acquire()
check("Key #1 cooling → acquire returns Key #2", idx_now == 1)

# Fast-forward time past the cooldown
with mock.patch("app.services.key_manager.time") as mock_time:
    mock_time.monotonic.return_value = time.monotonic() + 5.0  # +5 s
    idx_later, label_later, _ = mgr3.acquire()
check("after expiry, Key #1 available again", idx_later == 0 and label_later == "Key #1")


# ---------------------------------------------------------------------------
# 5. All keys cooling → AllKeysExhaustedError with wait time
# ---------------------------------------------------------------------------
print("\n5. All keys cooling → AllKeysExhaustedError")

mgr4 = GroqKeyManager(["key-1", "key-2"])
mgr4.mark_rate_limited(0, _make_rate_limit_error(header_retry="90"))
mgr4.mark_rate_limited(1, _make_rate_limit_error(header_retry="60"))

try:
    mgr4.acquire()
    check("raises AllKeysExhaustedError", False, "no exception raised")
except AllKeysExhaustedError as e:
    msg = str(e)
    check("raises AllKeysExhaustedError", True)
    check("message mentions 'rate-limited'", "rate-limited" in msg.lower())
    check("message includes wait seconds",
          any(c.isdigit() for c in msg))


# ---------------------------------------------------------------------------
# 6. Empty key list
# ---------------------------------------------------------------------------
print("\n6. Empty key list")

try:
    GroqKeyManager([])
    check("raises on empty list", False)
except AllKeysExhaustedError:
    check("raises on empty list", True)


# ---------------------------------------------------------------------------
# 7. Single key — cooldown then exhaustion
# ---------------------------------------------------------------------------
print("\n7. Single key cooldown")

mgr5 = GroqKeyManager(["solo"])
mgr5.mark_rate_limited(0, _make_rate_limit_error(header_retry="30"))
try:
    mgr5.acquire()
    check("single key cooling → AllKeysExhaustedError", False)
except AllKeysExhaustedError as e:
    check("single key cooling → AllKeysExhaustedError", True)
    check("message has wait time", "30" in str(e) or "29" in str(e))


# ---------------------------------------------------------------------------
# 8. status() snapshot
# ---------------------------------------------------------------------------
print("\n8. status() snapshot")

mgr6 = GroqKeyManager(["k1", "k2", "k3"])
mgr6.mark_rate_limited(1, _make_rate_limit_error(header_retry="45"))
snap = mgr6.status()
check("snapshot has 3 entries", len(snap) == 3)
check("Key #1 is active",   snap[0]["state"] == "active")
check("Key #2 is cooldown", snap[1]["state"] == "cooldown")
check("Key #2 remaining ≈ 45 s",
      44 <= snap[1]["cooldown_remaining_seconds"] <= 46)
check("Key #3 is active",   snap[2]["state"] == "active")


# ---------------------------------------------------------------------------
# 9. config.groq_api_keys — deduplication
# ---------------------------------------------------------------------------
print("\n9. config.groq_api_keys deduplication")

os.environ["GROQ_API_KEY"]   = "gsk_same"
os.environ["GROQ_API_KEY_1"] = "gsk_same"
os.environ["GROQ_API_KEY_2"] = "gsk_other"
os.environ["GROQ_API_KEY_3"] = ""
s = Settings()
deduped = s.groq_api_keys
check("duplicate removed",          len(deduped) == 2, f"got {len(deduped)}")
check("numbered key comes first",   deduped[0] == "gsk_same")
check("second key present",         deduped[1] == "gsk_other")


# ---------------------------------------------------------------------------
# 10. config.groq_api_keys — legacy-only fallback
# ---------------------------------------------------------------------------
print("\n10. Legacy GROQ_API_KEY fallback")

for i in range(1, 11):
    os.environ.pop(f"GROQ_API_KEY_{i}", None)
os.environ["GROQ_API_KEY"] = "gsk_legacy"
s2 = Settings()
check("legacy key returned", s2.groq_api_keys == ["gsk_legacy"])


# ---------------------------------------------------------------------------
# 11. Thread safety — concurrent mark_rate_limited on same key
# ---------------------------------------------------------------------------
print("\n11. Thread safety — concurrent mark_rate_limited")

mgr7   = GroqKeyManager(["t1", "t2", "t3"])
errors: list[str] = []
barrier = threading.Barrier(20)


def _worker():
    try:
        barrier.wait()
        mgr7.mark_rate_limited(0, _make_rate_limit_error(header_retry="30"))
    except Exception as exc:
        errors.append(str(exc))


threads = [threading.Thread(target=_worker) for _ in range(20)]
for t in threads:
    t.start()
for t in threads:
    t.join()

check("no errors under concurrent mark", len(errors) == 0, str(errors))
# Key #1 must be on cooldown; preferred index must have advanced
idx_after, label_after, _ = mgr7.acquire()
check("preferred index advanced past Key #1", idx_after != 0,
      f"got {label_after}")


# ---------------------------------------------------------------------------
# 12. Thread safety — concurrent acquire() all see a valid key
# ---------------------------------------------------------------------------
print("\n12. Thread safety — concurrent acquire()")

mgr8    = GroqKeyManager(["a", "b", "c"])
results: list[tuple[int, str]] = []
lock8   = threading.Lock()
barrier2 = threading.Barrier(15)


def _acquire_worker():
    barrier2.wait()
    try:
        idx, lbl, _ = mgr8.acquire()
        with lock8:
            results.append((idx, lbl))
    except AllKeysExhaustedError:
        with lock8:
            results.append((-1, "exhausted"))


threads2 = [threading.Thread(target=_acquire_worker) for _ in range(15)]
for t in threads2:
    t.start()
for t in threads2:
    t.join()

check("all 15 threads got a result",  len(results) == 15)
check("no exhausted results",         all(r[0] != -1 for r in results))
check("all indices are valid (0-2)",  all(0 <= r[0] <= 2 for r in results))


# ---------------------------------------------------------------------------
# Summary
# ---------------------------------------------------------------------------
print()
if _failures == 0:
    print("All tests passed.")
else:
    print(f"{_failures} test(s) FAILED.")
    sys.exit(1)
