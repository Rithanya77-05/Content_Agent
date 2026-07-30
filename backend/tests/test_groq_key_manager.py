from types import SimpleNamespace

import pytest

from app.services.key_manager import GroqKeyManager, _parse_retry_seconds


class DummyResponse:
    def __init__(self, headers=None):
        self.headers = headers or {}


def test_parse_retry_seconds_from_groq_message():
    exc = SimpleNamespace(
        response=DummyResponse(),
        body={"error": {"message": "Please try again in 1m29.856s"}},
    )

    assert _parse_retry_seconds(exc) == pytest.approx(89.856)


def test_acquire_skips_cooling_down_key():
    manager = GroqKeyManager(["key-1", "key-2"])
    exc = SimpleNamespace(
        response=DummyResponse(),
        body={"error": {"message": "Please try again in 1s"}},
    )

    manager.mark_rate_limited(0, exc)
    index, label, _ = manager.acquire()

    assert index == 1
    assert label == "Key #2"
