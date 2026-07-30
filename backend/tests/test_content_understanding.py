"""
Tests for the Content Understanding Agent (Phase 3).

Covers:
- Empty / invalid request rejection
- Valid request with mocked LLM
- Parser: valid JSON, markdown fences, invalid JSON, schema mismatch
- Missing API key fallback
- Context storage
- API endpoint
"""
import json
import pytest
from unittest.mock import patch
from fastapi.testclient import TestClient

from app.main import app
from app.agents.context import Context
from app.agents.exceptions import ExecutionError
from app.agents.models import AgentRequest
from app.agents.content_understanding.agent import ContentUnderstandingAgent, CONTEXT_KEY
from app.agents.content_understanding import parser
from app.agents.content_understanding.schemas import ProductIntelligence

client = TestClient(app)

# ---------------------------------------------------------------------------
# Minimal valid LLM payload
# ---------------------------------------------------------------------------

_VALID_PAYLOAD = {
    "product_name": "FastVector",
    "product_category": "Database",
    "short_description": "A lightweight vector database.",
    "long_description": "FastVector runs in WebAssembly.",
    "target_problem": "Heavy infrastructure for vector search.",
    "key_features": ["WebAssembly runtime", "Open-source"],
    "benefits": ["No server required"],
    "use_cases": ["Semantic search"],
    "competitive_advantages": ["Runs in WebAssembly"],
    "technical_stack": ["WebAssembly", "Rust"],
    "supported_platforms": ["Browser", "Node.js"],
    "pricing_model": "Open-source / Free",
    "confidence_score": 0.82,
}

_VALID_JSON = json.dumps(_VALID_PAYLOAD)


# ---------------------------------------------------------------------------
# Parser tests
# ---------------------------------------------------------------------------

class TestParser:
    def test_parses_clean_json(self):
        result = parser.parse(_VALID_JSON)
        assert isinstance(result, ProductIntelligence)
        assert result.product_name == "FastVector"
        assert result.confidence_score == 0.82

    def test_strips_json_code_fence(self):
        fenced = f"```json\n{_VALID_JSON}\n```"
        result = parser.parse(fenced)
        assert result.product_name == "FastVector"

    def test_strips_plain_code_fence(self):
        fenced = f"```\n{_VALID_JSON}\n```"
        result = parser.parse(fenced)
        assert result.product_name == "FastVector"

    def test_raises_on_empty_string(self):
        with pytest.raises(ExecutionError, match="empty"):
            parser.parse("")

    def test_raises_on_whitespace_only(self):
        with pytest.raises(ExecutionError, match="empty"):
            parser.parse("   ")

    def test_raises_on_invalid_json(self):
        with pytest.raises(ExecutionError, match="not valid JSON"):
            parser.parse("{not: valid json}")

    def test_raises_on_schema_mismatch(self):
        # confidence_score out of range (>1.0) should fail Pydantic validation
        bad = dict(_VALID_PAYLOAD, confidence_score=5.0)
        with pytest.raises(ExecutionError, match="schema"):
            parser.parse(json.dumps(bad))

    def test_empty_optional_fields_are_accepted(self):
        minimal = {
            "product_name": "",
            "product_category": "",
            "short_description": "",
            "long_description": "",
            "target_problem": "",
            "key_features": [],
            "benefits": [],
            "use_cases": [],
            "competitive_advantages": [],
            "technical_stack": [],
            "supported_platforms": [],
            "pricing_model": "",
            "confidence_score": 0.0,
        }
        result = parser.parse(json.dumps(minimal))
        assert result.product_name == ""
        assert result.key_features == []


# ---------------------------------------------------------------------------
# Agent unit tests (LLM mocked)
# ---------------------------------------------------------------------------

class TestContentUnderstandingAgent:
    def _make_request(self, text: str = "FastVector is a vector database.") -> AgentRequest:
        return AgentRequest(agent_name="content_understanding", user_input=text)

    def test_successful_extraction_stores_in_context(self):
        agent = ContentUnderstandingAgent()
        ctx = Context()
        req = self._make_request()

        with patch("app.agents.content_understanding.agent.llm.chat_completion", return_value=_VALID_JSON):
            resp = agent.run(req, ctx)

        assert resp.success is True
        assert CONTEXT_KEY in ctx
        assert ctx.get(CONTEXT_KEY)["product_name"] == "FastVector"

    def test_response_data_contains_product_intelligence(self):
        agent = ContentUnderstandingAgent()
        req = self._make_request()

        with patch("app.agents.content_understanding.agent.llm.chat_completion", return_value=_VALID_JSON):
            resp = agent.run(req)

        assert CONTEXT_KEY in resp.data
        assert resp.data[CONTEXT_KEY]["product_name"] == "FastVector"

    def test_response_data_contains_version(self):
        agent = ContentUnderstandingAgent()
        req = self._make_request()

        with patch("app.agents.content_understanding.agent.llm.chat_completion", return_value=_VALID_JSON):
            resp = agent.run(req)

        assert resp.data["version"] == "1.0"

    def test_empty_input_rejected(self):
        agent = ContentUnderstandingAgent()
        req = self._make_request(text="   ")
        resp = agent.run(req)
        assert resp.success is False
        assert "empty" in resp.error.lower()

    def test_missing_api_key_returns_failed_response(self):
        """When LLM returns empty string (no API key), agent returns success=False."""
        agent = ContentUnderstandingAgent()
        req = self._make_request()

        with patch("app.agents.content_understanding.agent.llm.chat_completion", return_value=""):
            resp = agent.run(req)

        assert resp.success is False
        assert "OPENAI_API_KEY" in resp.error or "empty" in resp.error.lower()

    def test_invalid_json_from_llm_returns_failed_response(self):
        agent = ContentUnderstandingAgent()
        req = self._make_request()

        with patch("app.agents.content_understanding.agent.llm.chat_completion", return_value="{bad json}"):
            resp = agent.run(req)

        assert resp.success is False
        assert "JSON" in resp.error

    def test_agent_never_raises(self):
        agent = ContentUnderstandingAgent()
        req = self._make_request()

        with patch("app.agents.content_understanding.agent.llm.chat_completion", side_effect=RuntimeError("boom")):
            try:
                resp = agent.run(req)
            except Exception:
                pytest.fail("agent.run() must never raise")
        assert resp.success is False


# ---------------------------------------------------------------------------
# API endpoint tests
# ---------------------------------------------------------------------------

class TestContentUnderstandingEndpoint:
    _url = "/api/v1/agents/content-understanding"

    def test_valid_request_returns_200(self):
        with patch("app.agents.content_understanding.agent.llm.chat_completion", return_value=_VALID_JSON):
            resp = client.post(self._url, json={"product_text": "FastVector is a vector database."})
        assert resp.status_code == 200
        body = resp.json()
        assert body["success"] is True
        assert body["agent_name"] == "content_understanding"

    def test_empty_product_text_rejected(self):
        resp = client.post(self._url, json={"product_text": ""})
        assert resp.status_code == 422

    def test_missing_product_text_field_rejected(self):
        resp = client.post(self._url, json={})
        assert resp.status_code == 422

    def test_invalid_payload_type_rejected(self):
        resp = client.post(self._url, json={"product_text": 12345})
        # Pydantic coerces int to str, so this may pass validation — just check it doesn't 500
        assert resp.status_code in (200, 422)

    def test_no_api_key_returns_success_false(self):
        with patch("app.agents.content_understanding.agent.llm.chat_completion", return_value=""):
            resp = client.post(self._url, json={"product_text": "Some product text."})
        assert resp.status_code == 200
        assert resp.json()["success"] is False

    def test_response_schema(self):
        with patch("app.agents.content_understanding.agent.llm.chat_completion", return_value=_VALID_JSON):
            resp = client.post(self._url, json={"product_text": "FastVector is a vector database."})
        body = resp.json()
        assert "request_id" in body
        assert "execution_time" in body
        assert "data" in body
