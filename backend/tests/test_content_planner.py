"""
Tests for the Content Planner Agent (Phase 6).

Covers:
- Valid Context (all three upstream keys present)
- Missing product_intelligence in Context
- Missing audience_strategy in Context
- Missing trend_research in Context
- Parser: valid JSON, markdown fences, invalid JSON, schema violations
- Successful Context update after execution
- Existing Context keys not overwritten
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
from app.agents.content_planner.agent import (
    ContentPlannerAgent,
    CONTEXT_OUTPUT_KEY,
    CONTEXT_KEY_PRODUCT,
    CONTEXT_KEY_AUDIENCE,
    CONTEXT_KEY_TRENDS,
)
from app.agents.content_planner import parser
from app.agents.content_planner.schemas import ContentPlan
from app.agents.content_planner.planner import build_user_prompt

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
    "preferred_platforms": ["GitHub", "Hacker News"],
    "preferred_content_formats": ["Technical blog posts", "Code tutorials"],
    "recommended_tone": "Technical and developer-friendly",
    "messaging_angle": "Run vector search anywhere with zero infrastructure",
    "value_proposition": "The only vector database running entirely in WebAssembly",
    "call_to_action_style": "Try it now / Star on GitHub",
    "customer_journey_stage": "Awareness to Consideration",
    "confidence_score": 0.85,
}

_TREND_RESEARCH = {
    "trending_topics": ["WebAssembly for AI workloads", "Edge AI inference"],
    "primary_keywords": ["vector database WebAssembly", "lightweight vector search"],
    "secondary_keywords": ["wasm vector store"],
    "long_tail_keywords": ["how to run vector search in the browser"],
    "content_gaps": ["No existing tutorials for vector search running in the browser"],
    "recommended_angles": ["Tutorial: Add semantic search to your React app with zero backend"],
    "recommended_hashtags": ["#WebAssembly", "#VectorDatabase", "#EdgeAI"],
    "platform_trends": ["GitHub trending repositories in AI tooling"],
    "confidence_score": 0.83,
}

_VALID_CONTENT_PLAN = {
    "campaign_objective": "Drive developer awareness and adoption of FastVector",
    "campaign_theme": "Vector Search Without Borders",
    "storytelling_angle": "Remove the last infrastructure barrier to in-browser AI",
    "content_pillars": ["WebAssembly education", "Vector search fundamentals", "Edge AI use cases"],
    "recommended_platforms": ["GitHub", "Dev.to", "Hacker News"],
    "publishing_sequence": ["Launch announcement", "Getting started tutorial", "Benchmark comparison"],
    "posting_schedule": "3 pieces per week",
    "hook_strategy": "Open with the infrastructure frustration problem",
    "cta_strategy": "Primary: Star on GitHub. Secondary: Try the live demo.",
    "blog_outline": ["Introduction", "Architecture overview", "Tutorial", "Benchmarks", "Conclusion"],
    "social_content_plan": ["Twitter thread on WebAssembly", "Dev.to tutorial post"],
    "newsletter_outline": ["Subject line", "Hook", "Product spotlight", "CTA"],
    "landing_page_structure": ["Hero section", "Problem statement", "Solution overview", "CTA"],
    "keyword_allocation": ["Blog: vector database WebAssembly", "Landing page: open source vector database"],
    "hashtag_allocation": ["Primary: #WebAssembly #VectorDatabase", "Secondary: #EdgeAI #OpenSource"],
    "platform_priorities": ["1. GitHub", "2. Dev.to", "3. Twitter/X"],
    "success_metrics": ["GitHub stars growth", "Tutorial page visitors", "Newsletter open rate"],
    "estimated_content_count": 12,
    "confidence_score": 0.87,
}

_VALID_JSON = json.dumps(_VALID_CONTENT_PLAN)


def _full_context() -> Context:
    return Context({
        CONTEXT_KEY_PRODUCT: _PRODUCT_INTELLIGENCE,
        CONTEXT_KEY_AUDIENCE: _AUDIENCE_STRATEGY,
        CONTEXT_KEY_TRENDS: _TREND_RESEARCH,
    })


def _make_request() -> AgentRequest:
    return AgentRequest(
        agent_name="content_planner",
        user_input=json.dumps({
            "product_intelligence": _PRODUCT_INTELLIGENCE,
            "audience_strategy": _AUDIENCE_STRATEGY,
            "trend_research": _TREND_RESEARCH,
        }),
    )


# ---------------------------------------------------------------------------
# Planner business layer tests
# ---------------------------------------------------------------------------

class TestPlannerLayer:
    def test_build_user_prompt_contains_all_three_inputs(self):
        result = build_user_prompt(_PRODUCT_INTELLIGENCE, _AUDIENCE_STRATEGY, _TREND_RESEARCH)
        parsed = json.loads(result)
        assert parsed["product_intelligence"]["product_name"] == "FastVector"
        assert parsed["audience_strategy"]["primary_audience"] == "Frontend developers building AI-powered web apps"
        assert parsed["trend_research"]["trending_topics"] == ["WebAssembly for AI workloads", "Edge AI inference"]

    def test_build_user_prompt_is_pretty_printed(self):
        result = build_user_prompt(_PRODUCT_INTELLIGENCE, _AUDIENCE_STRATEGY, _TREND_RESEARCH)
        assert "\n" in result

    def test_build_user_prompt_has_correct_top_level_keys(self):
        result = build_user_prompt(_PRODUCT_INTELLIGENCE, _AUDIENCE_STRATEGY, _TREND_RESEARCH)
        parsed = json.loads(result)
        assert set(parsed.keys()) == {"product_intelligence", "audience_strategy", "trend_research"}


# ---------------------------------------------------------------------------
# Parser tests
# ---------------------------------------------------------------------------

class TestParser:
    def test_parses_clean_json(self):
        result = parser.parse(_VALID_JSON)
        assert isinstance(result, ContentPlan)
        assert result.campaign_theme == "Vector Search Without Borders"
        assert result.estimated_content_count == 12
        assert result.confidence_score == 0.87

    def test_strips_json_code_fence(self):
        fenced = f"```json\n{_VALID_JSON}\n```"
        result = parser.parse(fenced)
        assert result.confidence_score == 0.87

    def test_strips_plain_code_fence(self):
        fenced = f"```\n{_VALID_JSON}\n```"
        result = parser.parse(fenced)
        assert result.estimated_content_count == 12

    def test_raises_on_empty_string(self):
        with pytest.raises(ExecutionError, match="empty"):
            parser.parse("")

    def test_raises_on_whitespace_only(self):
        with pytest.raises(ExecutionError, match="empty"):
            parser.parse("   ")

    def test_raises_on_invalid_json(self):
        with pytest.raises(ExecutionError, match="not valid JSON"):
            parser.parse("{not: valid json}")

    def test_raises_on_schema_violation_confidence(self):
        bad = dict(_VALID_CONTENT_PLAN, confidence_score=99.0)
        with pytest.raises(ExecutionError, match="schema"):
            parser.parse(json.dumps(bad))

    def test_raises_on_schema_violation_negative_count(self):
        bad = dict(_VALID_CONTENT_PLAN, estimated_content_count=-1)
        with pytest.raises(ExecutionError, match="schema"):
            parser.parse(json.dumps(bad))

    def test_empty_optional_fields_accepted(self):
        minimal = {
            "campaign_objective": "",
            "campaign_theme": "",
            "storytelling_angle": "",
            "content_pillars": [],
            "recommended_platforms": [],
            "publishing_sequence": [],
            "posting_schedule": "",
            "hook_strategy": "",
            "cta_strategy": "",
            "blog_outline": [],
            "social_content_plan": [],
            "newsletter_outline": [],
            "landing_page_structure": [],
            "keyword_allocation": [],
            "hashtag_allocation": [],
            "platform_priorities": [],
            "success_metrics": [],
            "estimated_content_count": 0,
            "confidence_score": 0.0,
        }
        result = parser.parse(json.dumps(minimal))
        assert result.campaign_objective == ""
        assert result.content_pillars == []
        assert result.estimated_content_count == 0


# ---------------------------------------------------------------------------
# Agent unit tests (LLM mocked)
# ---------------------------------------------------------------------------

class TestContentPlannerAgent:
    def test_successful_planning_stores_in_context(self):
        agent = ContentPlannerAgent()
        ctx = _full_context()
        req = _make_request()

        with patch("app.agents.content_planner.agent.llm.chat_completion", return_value=_VALID_JSON):
            resp = agent.run(req, ctx)

        assert resp.success is True
        assert CONTEXT_OUTPUT_KEY in ctx
        assert ctx.get(CONTEXT_OUTPUT_KEY)["campaign_theme"] == "Vector Search Without Borders"

    def test_response_data_contains_content_plan(self):
        agent = ContentPlannerAgent()
        ctx = _full_context()
        req = _make_request()

        with patch("app.agents.content_planner.agent.llm.chat_completion", return_value=_VALID_JSON):
            resp = agent.run(req, ctx)

        assert CONTEXT_OUTPUT_KEY in resp.data
        assert resp.data[CONTEXT_OUTPUT_KEY]["estimated_content_count"] == 12

    def test_response_data_contains_version(self):
        agent = ContentPlannerAgent()
        ctx = _full_context()
        req = _make_request()

        with patch("app.agents.content_planner.agent.llm.chat_completion", return_value=_VALID_JSON):
            resp = agent.run(req, ctx)

        assert resp.data["version"] == "1.0"

    def test_missing_product_intelligence_returns_failed_response(self):
        agent = ContentPlannerAgent()
        ctx = Context({
            CONTEXT_KEY_AUDIENCE: _AUDIENCE_STRATEGY,
            CONTEXT_KEY_TRENDS: _TREND_RESEARCH,
        })
        resp = agent.run(_make_request(), ctx)
        assert resp.success is False
        assert "product_intelligence" in resp.error

    def test_missing_audience_strategy_returns_failed_response(self):
        agent = ContentPlannerAgent()
        ctx = Context({
            CONTEXT_KEY_PRODUCT: _PRODUCT_INTELLIGENCE,
            CONTEXT_KEY_TRENDS: _TREND_RESEARCH,
        })
        resp = agent.run(_make_request(), ctx)
        assert resp.success is False
        assert "audience_strategy" in resp.error

    def test_missing_trend_research_returns_failed_response(self):
        agent = ContentPlannerAgent()
        ctx = Context({
            CONTEXT_KEY_PRODUCT: _PRODUCT_INTELLIGENCE,
            CONTEXT_KEY_AUDIENCE: _AUDIENCE_STRATEGY,
        })
        resp = agent.run(_make_request(), ctx)
        assert resp.success is False
        assert "trend_research" in resp.error

    def test_empty_context_returns_failed_response(self):
        agent = ContentPlannerAgent()
        resp = agent.run(_make_request(), Context())
        assert resp.success is False

    def test_does_not_overwrite_existing_context_keys(self):
        agent = ContentPlannerAgent()
        ctx = _full_context()
        ctx.set("some_other_key", "preserved_value")

        with patch("app.agents.content_planner.agent.llm.chat_completion", return_value=_VALID_JSON):
            agent.run(_make_request(), ctx)

        assert ctx.get("some_other_key") == "preserved_value"
        assert ctx.get(CONTEXT_KEY_PRODUCT) == _PRODUCT_INTELLIGENCE
        assert ctx.get(CONTEXT_KEY_AUDIENCE) == _AUDIENCE_STRATEGY
        assert ctx.get(CONTEXT_KEY_TRENDS) == _TREND_RESEARCH

    def test_missing_api_key_returns_failed_response(self):
        agent = ContentPlannerAgent()
        ctx = _full_context()

        with patch("app.agents.content_planner.agent.llm.chat_completion", return_value=""):
            resp = agent.run(_make_request(), ctx)

        assert resp.success is False
        assert "OPENAI_API_KEY" in resp.error or "empty" in resp.error.lower()

    def test_invalid_json_from_llm_returns_failed_response(self):
        agent = ContentPlannerAgent()
        ctx = _full_context()

        with patch("app.agents.content_planner.agent.llm.chat_completion", return_value="{bad json}"):
            resp = agent.run(_make_request(), ctx)

        assert resp.success is False
        assert "JSON" in resp.error

    def test_agent_never_raises(self):
        agent = ContentPlannerAgent()
        ctx = _full_context()

        with patch("app.agents.content_planner.agent.llm.chat_completion", side_effect=RuntimeError("boom")):
            try:
                resp = agent.run(_make_request(), ctx)
            except Exception:
                pytest.fail("agent.run() must never raise")

        assert resp.success is False

    def test_empty_user_input_rejected(self):
        agent = ContentPlannerAgent()
        req = AgentRequest(agent_name="content_planner", user_input="   ")
        resp = agent.run(req, _full_context())
        assert resp.success is False
        assert "empty" in resp.error.lower()


# ---------------------------------------------------------------------------
# API endpoint tests
# ---------------------------------------------------------------------------

class TestContentPlannerEndpoint:
    _url = "/api/v1/agents/content-planner"

    def _body(self) -> dict:
        return {
            "product_intelligence": _PRODUCT_INTELLIGENCE,
            "audience_strategy": _AUDIENCE_STRATEGY,
            "trend_research": _TREND_RESEARCH,
        }

    def test_valid_request_returns_200(self):
        with patch("app.agents.content_planner.agent.llm.chat_completion", return_value=_VALID_JSON):
            resp = client.post(self._url, json=self._body())

        assert resp.status_code == 200
        body = resp.json()
        assert body["success"] is True
        assert body["agent_name"] == "content_planner"

    def test_missing_product_intelligence_rejected(self):
        body = {"audience_strategy": _AUDIENCE_STRATEGY, "trend_research": _TREND_RESEARCH}
        assert client.post(self._url, json=body).status_code == 422

    def test_missing_audience_strategy_rejected(self):
        body = {"product_intelligence": _PRODUCT_INTELLIGENCE, "trend_research": _TREND_RESEARCH}
        assert client.post(self._url, json=body).status_code == 422

    def test_missing_trend_research_rejected(self):
        body = {"product_intelligence": _PRODUCT_INTELLIGENCE, "audience_strategy": _AUDIENCE_STRATEGY}
        assert client.post(self._url, json=body).status_code == 422

    def test_empty_body_rejected(self):
        assert client.post(self._url, json={}).status_code == 422

    def test_no_api_key_returns_success_false(self):
        with patch("app.agents.content_planner.agent.llm.chat_completion", return_value=""):
            resp = client.post(self._url, json=self._body())

        assert resp.status_code == 200
        assert resp.json()["success"] is False

    def test_response_schema(self):
        with patch("app.agents.content_planner.agent.llm.chat_completion", return_value=_VALID_JSON):
            resp = client.post(self._url, json=self._body())

        body = resp.json()
        assert "request_id" in body
        assert "execution_time" in body
        assert "data" in body

    def test_content_plan_written_to_response_data(self):
        with patch("app.agents.content_planner.agent.llm.chat_completion", return_value=_VALID_JSON):
            resp = client.post(self._url, json=self._body())

        data = resp.json()["data"]
        assert CONTEXT_OUTPUT_KEY in data
        assert data[CONTEXT_OUTPUT_KEY]["campaign_theme"] == "Vector Search Without Borders"
        assert data[CONTEXT_OUTPUT_KEY]["estimated_content_count"] == 12
