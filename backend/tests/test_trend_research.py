"""
Tests for the Trend Research Agent (Phase 5).

Covers:
- Valid Context (both product_intelligence and audience_strategy present)
- Missing product_intelligence in Context
- Missing audience_strategy in Context
- Parser: valid JSON, markdown fences, invalid JSON, schema violations
- Successful Context update after execution
- Missing API key fallback
- Agent never raises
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
from app.agents.trend_research.agent import (
    TrendResearchAgent,
    CONTEXT_OUTPUT_KEY,
    CONTEXT_KEY_PRODUCT,
    CONTEXT_KEY_AUDIENCE,
)
from app.agents.trend_research import parser
from app.agents.trend_research.schemas import TrendResearch
from app.agents.trend_research.research import build_user_prompt

client = TestClient(app)

# ---------------------------------------------------------------------------
# Shared fixtures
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

_AUDIENCE_STRATEGY = {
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

_VALID_TREND_RESEARCH = {
    "trending_topics": ["WebAssembly for AI workloads", "Edge AI inference"],
    "primary_keywords": ["vector database WebAssembly", "lightweight vector search"],
    "secondary_keywords": ["wasm vector store", "browser vector search"],
    "long_tail_keywords": ["how to run vector search in the browser"],
    "competitor_positioning": ["Pinecone requires managed cloud infrastructure"],
    "market_opportunities": ["Growing demand for edge AI with no server dependency"],
    "search_intent": "Informational — developers researching lightweight vector database options",
    "content_gaps": ["No existing tutorials for vector search running in the browser"],
    "industry_trends": ["Shift toward edge computing for AI workloads"],
    "recommended_hashtags": ["#WebAssembly", "#VectorDatabase", "#EdgeAI"],
    "platform_trends": ["GitHub trending repositories in AI tooling"],
    "seasonal_opportunities": ["AI developer conference season (Q2/Q3)"],
    "emerging_topics": ["On-device AI inference"],
    "recommended_angles": ["Tutorial: Add semantic search to your React app with zero backend"],
    "keyword_clusters": ["WebAssembly + AI", "Edge + Vector Search"],
    "confidence_score": 0.83,
}

_VALID_JSON = json.dumps(_VALID_TREND_RESEARCH)


def _full_context() -> Context:
    return Context({
        CONTEXT_KEY_PRODUCT: _PRODUCT_INTELLIGENCE,
        CONTEXT_KEY_AUDIENCE: _AUDIENCE_STRATEGY,
    })


def _make_request() -> AgentRequest:
    return AgentRequest(
        agent_name="trend_research",
        user_input=json.dumps({
            "product_intelligence": _PRODUCT_INTELLIGENCE,
            "audience_strategy": _AUDIENCE_STRATEGY,
        }),
    )


# ---------------------------------------------------------------------------
# Business layer tests
# ---------------------------------------------------------------------------

class TestResearchLayer:
    def test_build_user_prompt_contains_both_inputs(self):
        result = build_user_prompt(_PRODUCT_INTELLIGENCE, _AUDIENCE_STRATEGY)
        parsed = json.loads(result)
        assert parsed["product_intelligence"]["product_name"] == "FastVector"
        assert parsed["audience_strategy"]["primary_audience"] == "Frontend developers building AI-powered web apps"

    def test_build_user_prompt_is_pretty_printed(self):
        result = build_user_prompt(_PRODUCT_INTELLIGENCE, _AUDIENCE_STRATEGY)
        assert "\n" in result

    def test_build_user_prompt_has_correct_top_level_keys(self):
        result = build_user_prompt(_PRODUCT_INTELLIGENCE, _AUDIENCE_STRATEGY)
        parsed = json.loads(result)
        assert set(parsed.keys()) == {"product_intelligence", "audience_strategy"}


# ---------------------------------------------------------------------------
# Parser tests
# ---------------------------------------------------------------------------

class TestParser:
    def test_parses_clean_json(self):
        result = parser.parse(_VALID_JSON)
        assert isinstance(result, TrendResearch)
        assert result.trending_topics == ["WebAssembly for AI workloads", "Edge AI inference"]
        assert result.confidence_score == 0.83

    def test_strips_json_code_fence(self):
        fenced = f"```json\n{_VALID_JSON}\n```"
        result = parser.parse(fenced)
        assert result.confidence_score == 0.83

    def test_strips_plain_code_fence(self):
        fenced = f"```\n{_VALID_JSON}\n```"
        result = parser.parse(fenced)
        assert result.primary_keywords == ["vector database WebAssembly", "lightweight vector search"]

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
        bad = dict(_VALID_TREND_RESEARCH, confidence_score=99.0)
        with pytest.raises(ExecutionError, match="schema"):
            parser.parse(json.dumps(bad))

    def test_empty_optional_fields_accepted(self):
        minimal = {
            "trending_topics": [],
            "primary_keywords": [],
            "secondary_keywords": [],
            "long_tail_keywords": [],
            "competitor_positioning": [],
            "market_opportunities": [],
            "search_intent": "",
            "content_gaps": [],
            "industry_trends": [],
            "recommended_hashtags": [],
            "platform_trends": [],
            "seasonal_opportunities": [],
            "emerging_topics": [],
            "recommended_angles": [],
            "keyword_clusters": [],
            "confidence_score": 0.0,
        }
        result = parser.parse(json.dumps(minimal))
        assert result.trending_topics == []
        assert result.search_intent == ""
        assert result.confidence_score == 0.0


# ---------------------------------------------------------------------------
# Agent unit tests (LLM mocked)
# ---------------------------------------------------------------------------

class TestTrendResearchAgent:
    def test_successful_research_stores_in_context(self):
        agent = TrendResearchAgent()
        ctx = _full_context()
        req = _make_request()

        with patch("app.agents.trend_research.agent.llm.chat_completion", return_value=_VALID_JSON):
            resp = agent.run(req, ctx)

        assert resp.success is True
        assert CONTEXT_OUTPUT_KEY in ctx
        assert ctx.get(CONTEXT_OUTPUT_KEY)["trending_topics"] == ["WebAssembly for AI workloads", "Edge AI inference"]

    def test_response_data_contains_trend_research(self):
        agent = TrendResearchAgent()
        ctx = _full_context()
        req = _make_request()

        with patch("app.agents.trend_research.agent.llm.chat_completion", return_value=_VALID_JSON):
            resp = agent.run(req, ctx)

        assert CONTEXT_OUTPUT_KEY in resp.data
        assert resp.data[CONTEXT_OUTPUT_KEY]["search_intent"] == "Informational — developers researching lightweight vector database options"

    def test_response_data_contains_version(self):
        agent = TrendResearchAgent()
        ctx = _full_context()
        req = _make_request()

        with patch("app.agents.trend_research.agent.llm.chat_completion", return_value=_VALID_JSON):
            resp = agent.run(req, ctx)

        assert resp.data["version"] == "1.0"

    def test_missing_product_intelligence_returns_failed_response(self):
        agent = TrendResearchAgent()
        ctx = Context({CONTEXT_KEY_AUDIENCE: _AUDIENCE_STRATEGY})  # no product_intelligence
        req = _make_request()

        resp = agent.run(req, ctx)

        assert resp.success is False
        assert "product_intelligence" in resp.error

    def test_missing_audience_strategy_returns_failed_response(self):
        agent = TrendResearchAgent()
        ctx = Context({CONTEXT_KEY_PRODUCT: _PRODUCT_INTELLIGENCE})  # no audience_strategy
        req = _make_request()

        resp = agent.run(req, ctx)

        assert resp.success is False
        assert "audience_strategy" in resp.error

    def test_empty_context_returns_failed_response(self):
        agent = TrendResearchAgent()
        ctx = Context()
        req = _make_request()

        resp = agent.run(req, ctx)

        assert resp.success is False

    def test_does_not_overwrite_existing_context_keys(self):
        agent = TrendResearchAgent()
        ctx = _full_context()
        ctx.set("some_other_key", "preserved_value")
        req = _make_request()

        with patch("app.agents.trend_research.agent.llm.chat_completion", return_value=_VALID_JSON):
            agent.run(req, ctx)

        assert ctx.get("some_other_key") == "preserved_value"
        assert ctx.get(CONTEXT_KEY_PRODUCT) == _PRODUCT_INTELLIGENCE
        assert ctx.get(CONTEXT_KEY_AUDIENCE) == _AUDIENCE_STRATEGY

    def test_missing_api_key_returns_failed_response(self):
        agent = TrendResearchAgent()
        ctx = _full_context()
        req = _make_request()

        with patch("app.agents.trend_research.agent.llm.chat_completion", return_value=""):
            resp = agent.run(req, ctx)

        assert resp.success is False
        assert "OPENAI_API_KEY" in resp.error or "empty" in resp.error.lower()

    def test_invalid_json_from_llm_returns_failed_response(self):
        agent = TrendResearchAgent()
        ctx = _full_context()
        req = _make_request()

        with patch("app.agents.trend_research.agent.llm.chat_completion", return_value="{bad json}"):
            resp = agent.run(req, ctx)

        assert resp.success is False
        assert "JSON" in resp.error

    def test_agent_never_raises(self):
        agent = TrendResearchAgent()
        ctx = _full_context()
        req = _make_request()

        with patch("app.agents.trend_research.agent.llm.chat_completion", side_effect=RuntimeError("boom")):
            try:
                resp = agent.run(req, ctx)
            except Exception:
                pytest.fail("agent.run() must never raise")

        assert resp.success is False

    def test_empty_user_input_rejected(self):
        agent = TrendResearchAgent()
        ctx = _full_context()
        req = AgentRequest(agent_name="trend_research", user_input="   ")

        resp = agent.run(req, ctx)

        assert resp.success is False
        assert "empty" in resp.error.lower()


# ---------------------------------------------------------------------------
# API endpoint tests
# ---------------------------------------------------------------------------

class TestTrendResearchEndpoint:
    _url = "/api/v1/agents/trend-research"

    def test_valid_request_returns_200(self):
        with patch("app.agents.trend_research.agent.llm.chat_completion", return_value=_VALID_JSON):
            resp = client.post(self._url, json={
                "product_intelligence": _PRODUCT_INTELLIGENCE,
                "audience_strategy": _AUDIENCE_STRATEGY,
            })

        assert resp.status_code == 200
        body = resp.json()
        assert body["success"] is True
        assert body["agent_name"] == "trend_research"

    def test_missing_product_intelligence_rejected(self):
        resp = client.post(self._url, json={"audience_strategy": _AUDIENCE_STRATEGY})
        assert resp.status_code == 422

    def test_missing_audience_strategy_rejected(self):
        resp = client.post(self._url, json={"product_intelligence": _PRODUCT_INTELLIGENCE})
        assert resp.status_code == 422

    def test_empty_body_rejected(self):
        resp = client.post(self._url, json={})
        assert resp.status_code == 422

    def test_no_api_key_returns_success_false(self):
        with patch("app.agents.trend_research.agent.llm.chat_completion", return_value=""):
            resp = client.post(self._url, json={
                "product_intelligence": _PRODUCT_INTELLIGENCE,
                "audience_strategy": _AUDIENCE_STRATEGY,
            })

        assert resp.status_code == 200
        assert resp.json()["success"] is False

    def test_response_schema(self):
        with patch("app.agents.trend_research.agent.llm.chat_completion", return_value=_VALID_JSON):
            resp = client.post(self._url, json={
                "product_intelligence": _PRODUCT_INTELLIGENCE,
                "audience_strategy": _AUDIENCE_STRATEGY,
            })

        body = resp.json()
        assert "request_id" in body
        assert "execution_time" in body
        assert "data" in body

    def test_trend_research_written_to_response_data(self):
        with patch("app.agents.trend_research.agent.llm.chat_completion", return_value=_VALID_JSON):
            resp = client.post(self._url, json={
                "product_intelligence": _PRODUCT_INTELLIGENCE,
                "audience_strategy": _AUDIENCE_STRATEGY,
            })

        data = resp.json()["data"]
        assert CONTEXT_OUTPUT_KEY in data
        assert data[CONTEXT_OUTPUT_KEY]["trending_topics"] == ["WebAssembly for AI workloads", "Edge AI inference"]
