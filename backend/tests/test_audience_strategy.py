"""
Tests for the Audience Strategy Agent (Phase 4).

Covers:
- Valid ProductIntelligence in Context
- Missing product_intelligence in Context
- Parser: valid JSON, markdown fences, invalid JSON, schema violations
- Successful Context update after execution
- Missing API key fallback
- API endpoint validation
"""
import json
import pytest
from unittest.mock import patch
from fastapi.testclient import TestClient

from app.main import app
from app.agents.context import Context
from app.agents.exceptions import ExecutionError
from app.agents.models import AgentRequest
from app.agents.audience_strategy.agent import AudienceStrategyAgent, CONTEXT_OUTPUT_KEY, CONTEXT_INPUT_KEY
from app.agents.audience_strategy import parser
from app.agents.audience_strategy.schemas import AudienceStrategy
from app.agents.audience_strategy.strategy import build_user_prompt

client = TestClient(app)

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

_PRODUCT_INTELLIGENCE = {
    "product_name": "FastVector",
    "product_category": "Database / Vector Database",
    "short_description": "An open-source lightweight vector database that runs in WebAssembly.",
    "long_description": "FastVector runs in WebAssembly for edge and browser deployments.",
    "target_problem": "Heavy infrastructure for vector search.",
    "key_features": ["WebAssembly runtime", "Open-source"],
    "benefits": ["No server required"],
    "use_cases": ["Semantic search", "Edge AI"],
    "competitive_advantages": ["Runs in WebAssembly"],
    "technical_stack": ["WebAssembly", "Rust"],
    "supported_platforms": ["Browser", "Node.js"],
    "pricing_model": "Open-source / Free",
    "confidence_score": 0.82,
}

_VALID_STRATEGY = {
    "primary_audience": "Frontend developers building AI-powered web apps",
    "secondary_audiences": ["Edge computing engineers"],
    "buyer_personas": ["JavaScript developer embedding semantic search"],
    "industry": "Software Development",
    "business_size": "Startup to mid-size",
    "decision_makers": ["Engineering Lead", "CTO"],
    "pain_points": ["High infrastructure cost"],
    "motivations": ["Reduce operational overhead"],
    "objections": ["Production-readiness of WebAssembly database"],
    "business_goals": ["Accelerate AI feature delivery"],
    "preferred_platforms": ["GitHub", "Hacker News"],
    "preferred_content_formats": ["Technical blog posts", "Code tutorials"],
    "recommended_tone": "Technical and developer-friendly",
    "messaging_angle": "Run vector search anywhere with zero infrastructure",
    "value_proposition": "The only vector database running entirely in WebAssembly",
    "call_to_action_style": "Try it now / Star on GitHub",
    "technical_level": "High",
    "customer_journey_stage": "Awareness to Consideration",
    "confidence_score": 0.85,
}

_VALID_JSON = json.dumps(_VALID_STRATEGY)


def _context_with_product() -> Context:
    return Context({CONTEXT_INPUT_KEY: _PRODUCT_INTELLIGENCE})


def _make_request() -> AgentRequest:
    return AgentRequest(
        agent_name="audience_strategy",
        user_input=json.dumps(_PRODUCT_INTELLIGENCE),
    )


# ---------------------------------------------------------------------------
# Strategy layer tests
# ---------------------------------------------------------------------------

class TestStrategyLayer:
    def test_build_user_prompt_returns_json_string(self):
        result = build_user_prompt(_PRODUCT_INTELLIGENCE)
        parsed = json.loads(result)
        assert parsed["product_name"] == "FastVector"

    def test_build_user_prompt_is_pretty_printed(self):
        result = build_user_prompt(_PRODUCT_INTELLIGENCE)
        assert "\n" in result  # pretty-printed, not compact


# ---------------------------------------------------------------------------
# Parser tests
# ---------------------------------------------------------------------------

class TestParser:
    def test_parses_clean_json(self):
        result = parser.parse(_VALID_JSON)
        assert isinstance(result, AudienceStrategy)
        assert result.primary_audience == "Frontend developers building AI-powered web apps"
        assert result.confidence_score == 0.85

    def test_strips_json_code_fence(self):
        fenced = f"```json\n{_VALID_JSON}\n```"
        result = parser.parse(fenced)
        assert result.primary_audience == "Frontend developers building AI-powered web apps"

    def test_strips_plain_code_fence(self):
        fenced = f"```\n{_VALID_JSON}\n```"
        result = parser.parse(fenced)
        assert result.confidence_score == 0.85

    def test_raises_on_empty_string(self):
        with pytest.raises(ExecutionError, match="empty"):
            parser.parse("")

    def test_raises_on_whitespace_only(self):
        with pytest.raises(ExecutionError, match="empty"):
            parser.parse("   ")

    def test_raises_on_invalid_json(self):
        with pytest.raises(ExecutionError, match="not valid JSON"):
            parser.parse("{not: valid json}")

    def test_raises_on_schema_violation(self):
        bad = dict(_VALID_STRATEGY, confidence_score=99.0)
        with pytest.raises(ExecutionError, match="schema"):
            parser.parse(json.dumps(bad))

    def test_empty_optional_fields_accepted(self):
        minimal = {
            "primary_audience": "",
            "secondary_audiences": [],
            "buyer_personas": [],
            "industry": "",
            "business_size": "",
            "decision_makers": [],
            "pain_points": [],
            "motivations": [],
            "objections": [],
            "business_goals": [],
            "preferred_platforms": [],
            "preferred_content_formats": [],
            "recommended_tone": "",
            "messaging_angle": "",
            "value_proposition": "",
            "call_to_action_style": "",
            "technical_level": "",
            "customer_journey_stage": "",
            "confidence_score": 0.0,
        }
        result = parser.parse(json.dumps(minimal))
        assert result.primary_audience == ""
        assert result.pain_points == []


# ---------------------------------------------------------------------------
# Agent unit tests (LLM mocked)
# ---------------------------------------------------------------------------

class TestAudienceStrategyAgent:
    def test_successful_inference_stores_in_context(self):
        agent = AudienceStrategyAgent()
        ctx = _context_with_product()
        req = _make_request()

        with patch("app.agents.audience_strategy.agent.llm.chat_completion", return_value=_VALID_JSON):
            resp = agent.run(req, ctx)

        assert resp.success is True
        assert CONTEXT_OUTPUT_KEY in ctx
        assert ctx.get(CONTEXT_OUTPUT_KEY)["primary_audience"] == "Frontend developers building AI-powered web apps"

    def test_response_data_contains_audience_strategy(self):
        agent = AudienceStrategyAgent()
        ctx = _context_with_product()
        req = _make_request()

        with patch("app.agents.audience_strategy.agent.llm.chat_completion", return_value=_VALID_JSON):
            resp = agent.run(req, ctx)

        assert CONTEXT_OUTPUT_KEY in resp.data
        assert resp.data[CONTEXT_OUTPUT_KEY]["industry"] == "Software Development"

    def test_response_data_contains_version(self):
        agent = AudienceStrategyAgent()
        ctx = _context_with_product()
        req = _make_request()

        with patch("app.agents.audience_strategy.agent.llm.chat_completion", return_value=_VALID_JSON):
            resp = agent.run(req, ctx)

        assert resp.data["version"] == "1.0"

    def test_missing_product_intelligence_returns_failed_response(self):
        agent = AudienceStrategyAgent()
        ctx = Context()  # empty — no product_intelligence
        req = _make_request()

        resp = agent.run(req, ctx)

        assert resp.success is False
        assert "product_intelligence" in resp.error

    def test_does_not_overwrite_existing_context_keys(self):
        agent = AudienceStrategyAgent()
        ctx = _context_with_product()
        ctx.set("some_other_key", "preserved_value")
        req = _make_request()

        with patch("app.agents.audience_strategy.agent.llm.chat_completion", return_value=_VALID_JSON):
            agent.run(req, ctx)

        assert ctx.get("some_other_key") == "preserved_value"
        assert ctx.get(CONTEXT_INPUT_KEY) == _PRODUCT_INTELLIGENCE  # input untouched

    def test_missing_api_key_returns_failed_response(self):
        agent = AudienceStrategyAgent()
        ctx = _context_with_product()
        req = _make_request()

        with patch("app.agents.audience_strategy.agent.llm.chat_completion", return_value=""):
            resp = agent.run(req, ctx)

        assert resp.success is False
        assert "OPENAI_API_KEY" in resp.error or "empty" in resp.error.lower()

    def test_invalid_json_from_llm_returns_failed_response(self):
        agent = AudienceStrategyAgent()
        ctx = _context_with_product()
        req = _make_request()

        with patch("app.agents.audience_strategy.agent.llm.chat_completion", return_value="{bad json}"):
            resp = agent.run(req, ctx)

        assert resp.success is False
        assert "JSON" in resp.error

    def test_agent_never_raises(self):
        agent = AudienceStrategyAgent()
        ctx = _context_with_product()
        req = _make_request()

        with patch("app.agents.audience_strategy.agent.llm.chat_completion", side_effect=RuntimeError("boom")):
            try:
                resp = agent.run(req, ctx)
            except Exception:
                pytest.fail("agent.run() must never raise")

        assert resp.success is False

    def test_empty_user_input_rejected(self):
        agent = AudienceStrategyAgent()
        ctx = _context_with_product()
        req = AgentRequest(agent_name="audience_strategy", user_input="   ")

        resp = agent.run(req, ctx)

        assert resp.success is False
        assert "empty" in resp.error.lower()


# ---------------------------------------------------------------------------
# API endpoint tests
# ---------------------------------------------------------------------------

class TestAudienceStrategyEndpoint:
    _url = "/api/v1/agents/audience-strategy"

    def test_valid_request_returns_200(self):
        with patch("app.agents.audience_strategy.agent.llm.chat_completion", return_value=_VALID_JSON):
            resp = client.post(self._url, json={"product_intelligence": _PRODUCT_INTELLIGENCE})

        assert resp.status_code == 200
        body = resp.json()
        assert body["success"] is True
        assert body["agent_name"] == "audience_strategy"

    def test_missing_product_intelligence_field_rejected(self):
        resp = client.post(self._url, json={})
        assert resp.status_code == 422

    def test_no_api_key_returns_success_false(self):
        with patch("app.agents.audience_strategy.agent.llm.chat_completion", return_value=""):
            resp = client.post(self._url, json={"product_intelligence": _PRODUCT_INTELLIGENCE})

        assert resp.status_code == 200
        assert resp.json()["success"] is False

    def test_response_schema(self):
        with patch("app.agents.audience_strategy.agent.llm.chat_completion", return_value=_VALID_JSON):
            resp = client.post(self._url, json={"product_intelligence": _PRODUCT_INTELLIGENCE})

        body = resp.json()
        assert "request_id" in body
        assert "execution_time" in body
        assert "data" in body

    def test_audience_strategy_written_to_response_data(self):
        with patch("app.agents.audience_strategy.agent.llm.chat_completion", return_value=_VALID_JSON):
            resp = client.post(self._url, json={"product_intelligence": _PRODUCT_INTELLIGENCE})

        data = resp.json()["data"]
        assert CONTEXT_OUTPUT_KEY in data
        assert data[CONTEXT_OUTPUT_KEY]["primary_audience"] == "Frontend developers building AI-powered web apps"
