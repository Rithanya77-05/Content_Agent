"""
Tests for the Content Creator Agent (Phase 7).

Covers:
- Creator business layer (build_user_prompt)
- Parser: valid JSON, markdown fences, invalid JSON, schema violations
- Agent: successful generation, missing context keys, empty LLM response,
         invalid JSON from LLM, context read/write, never raises
- Agent registration in registry
- Prompt rendering
- API endpoint: valid request, missing fields, no API key, response schema
"""
import json
import pytest
from unittest.mock import patch
from fastapi.testclient import TestClient

from app.main import app
from app.agents.context import Context
from app.agents.exceptions import ExecutionError
from app.agents.models import AgentRequest
from app.agents.registry import registry
from app.agents.content_creator.agent import (
    ContentCreatorAgent,
    CONTEXT_OUTPUT_KEY,
    CONTEXT_KEY_PRODUCT,
    CONTEXT_KEY_AUDIENCE,
    CONTEXT_KEY_TRENDS,
    CONTEXT_KEY_PLAN,
)
from app.agents.content_creator import parser
from app.agents.content_creator.schemas import ContentCreatorResult
from app.agents.content_creator.creator import build_user_prompt
from app.agents.prompt_manager import prompt_manager
from app.agents.content_creator.prompts import PROMPT_NAME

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

_CONTENT_PLAN = {
    "campaign_objective": "Drive developer awareness and adoption of FastVector",
    "campaign_theme": "Vector Search Without Borders",
    "storytelling_angle": "Remove the last infrastructure barrier to in-browser AI",
    "content_pillars": ["WebAssembly education", "Vector search fundamentals"],
    "recommended_platforms": ["GitHub", "Dev.to", "Hacker News"],
    "publishing_sequence": ["Launch announcement", "Getting started tutorial"],
    "posting_schedule": "3 pieces per week",
    "hook_strategy": "Open with the infrastructure frustration problem",
    "cta_strategy": "Primary: Star on GitHub. Secondary: Try the live demo.",
    "blog_outline": ["Introduction", "Architecture overview", "Tutorial", "Benchmarks", "Conclusion"],
    "social_content_plan": ["Twitter thread on WebAssembly", "Dev.to tutorial post"],
    "newsletter_outline": ["Subject line", "Hook", "Product spotlight", "CTA"],
    "landing_page_structure": ["Hero section", "Problem statement", "Solution overview", "CTA"],
    "keyword_allocation": ["Blog: vector database WebAssembly"],
    "hashtag_allocation": ["Primary: #WebAssembly #VectorDatabase"],
    "platform_priorities": ["1. GitHub", "2. Dev.to"],
    "success_metrics": ["GitHub stars growth", "Tutorial page visitors"],
    "estimated_content_count": 12,
    "confidence_score": 0.87,
}

_VALID_RESULT = {
    "blog_title": "Vector Search Without Borders: Run AI-Powered Search Anywhere",
    "blog_intro": "Every developer building an AI-powered app hits the same wall.",
    "blog_body": "WebAssembly has quietly become the universal runtime for the web.",
    "blog_conclusion": "FastVector proves that powerful AI infrastructure does not have to mean heavy infrastructure.",
    "linkedin_post": "We just shipped FastVector — an open-source vector database that runs entirely in WebAssembly.",
    "twitter_thread": [
        "1/ We built a vector database that runs entirely in WebAssembly.",
        "2/ Every vector database today assumes you have a server. FastVector does not.",
        "3/ Star us on GitHub. #WebAssembly #VectorDatabase",
    ],
    "newsletter_subject": "Vector search just got lighter — introducing FastVector",
    "newsletter_body": "Hey,\n\nThis week we want to introduce you to FastVector.",
    "landing_page_headline": "Vector Search Without Borders",
    "landing_page_subheadline": "FastVector is the only open-source vector database that runs entirely in WebAssembly.",
    "landing_page_cta": "Star on GitHub — it is free and open-source",
    "instagram_caption": "Vector search in the browser. No servers. #WebAssembly #VectorDatabase",
    "youtube_description": "In this video we walk through FastVector.",
    "meta_title": "FastVector — Open-Source Vector Database for WebAssembly",
    "meta_description": "FastVector is a lightweight open-source vector database that runs entirely in WebAssembly.",
    "call_to_action": "Star FastVector on GitHub and try vector search in your next project.",
    "confidence_score": 0.88,
}

_VALID_JSON = json.dumps(_VALID_RESULT)


def _full_context() -> Context:
    return Context({
        CONTEXT_KEY_PRODUCT: _PRODUCT_INTELLIGENCE,
        CONTEXT_KEY_AUDIENCE: _AUDIENCE_STRATEGY,
        CONTEXT_KEY_TRENDS: _TREND_RESEARCH,
        CONTEXT_KEY_PLAN: _CONTENT_PLAN,
    })


def _make_request() -> AgentRequest:
    return AgentRequest(
        agent_name="content_creator",
        user_input=json.dumps({
            "product_intelligence": _PRODUCT_INTELLIGENCE,
            "audience_strategy": _AUDIENCE_STRATEGY,
            "trend_research": _TREND_RESEARCH,
            "content_plan": _CONTENT_PLAN,
        }),
    )


# ---------------------------------------------------------------------------
# Creator business layer tests
# ---------------------------------------------------------------------------

class TestCreatorLayer:
    def test_build_user_prompt_contains_all_four_inputs(self):
        result = build_user_prompt(
            _PRODUCT_INTELLIGENCE, _AUDIENCE_STRATEGY, _TREND_RESEARCH, _CONTENT_PLAN
        )
        parsed = json.loads(result)
        assert parsed["product_intelligence"]["product_name"] == "FastVector"
        assert parsed["audience_strategy"]["primary_audience"] == "Frontend developers building AI-powered web apps"
        assert parsed["trend_research"]["trending_topics"] == ["WebAssembly for AI workloads", "Edge AI inference"]
        assert parsed["content_plan"]["campaign_theme"] == "Vector Search Without Borders"

    def test_build_user_prompt_is_pretty_printed(self):
        result = build_user_prompt(
            _PRODUCT_INTELLIGENCE, _AUDIENCE_STRATEGY, _TREND_RESEARCH, _CONTENT_PLAN
        )
        assert "\n" in result

    def test_build_user_prompt_has_correct_top_level_keys(self):
        result = build_user_prompt(
            _PRODUCT_INTELLIGENCE, _AUDIENCE_STRATEGY, _TREND_RESEARCH, _CONTENT_PLAN
        )
        parsed = json.loads(result)
        assert set(parsed.keys()) == {
            "product_intelligence", "audience_strategy", "trend_research", "content_plan"
        }

    def test_build_user_prompt_returns_valid_json_string(self):
        result = build_user_prompt(
            _PRODUCT_INTELLIGENCE, _AUDIENCE_STRATEGY, _TREND_RESEARCH, _CONTENT_PLAN
        )
        # Must not raise
        json.loads(result)


# ---------------------------------------------------------------------------
# Parser tests
# ---------------------------------------------------------------------------

class TestParser:
    def test_parses_clean_json(self):
        result = parser.parse(_VALID_JSON)
        assert isinstance(result, ContentCreatorResult)
        assert result.blog_title == "Vector Search Without Borders: Run AI-Powered Search Anywhere"
        assert result.confidence_score == 0.88

    def test_strips_json_code_fence(self):
        fenced = f"```json\n{_VALID_JSON}\n```"
        result = parser.parse(fenced)
        assert result.confidence_score == 0.88

    def test_strips_plain_code_fence(self):
        fenced = f"```\n{_VALID_JSON}\n```"
        result = parser.parse(fenced)
        assert result.landing_page_headline == "Vector Search Without Borders"

    def test_raises_on_empty_string(self):
        with pytest.raises(ExecutionError, match="empty"):
            parser.parse("")

    def test_raises_on_whitespace_only(self):
        with pytest.raises(ExecutionError, match="empty"):
            parser.parse("   ")

    def test_raises_on_invalid_json(self):
        with pytest.raises(ExecutionError, match="not valid JSON"):
            parser.parse("{not: valid json}")

    def test_raises_on_schema_violation_confidence_too_high(self):
        bad = dict(_VALID_RESULT, confidence_score=2.0)
        with pytest.raises(ExecutionError, match="schema"):
            parser.parse(json.dumps(bad))

    def test_raises_on_schema_violation_confidence_negative(self):
        bad = dict(_VALID_RESULT, confidence_score=-0.1)
        with pytest.raises(ExecutionError, match="schema"):
            parser.parse(json.dumps(bad))

    def test_twitter_thread_as_list(self):
        result = parser.parse(_VALID_JSON)
        assert isinstance(result.twitter_thread, list)
        assert len(result.twitter_thread) == 3

    def test_empty_optional_fields_accepted(self):
        minimal = {
            "blog_title": "",
            "blog_intro": "",
            "blog_body": "",
            "blog_conclusion": "",
            "linkedin_post": "",
            "twitter_thread": [],
            "newsletter_subject": "",
            "newsletter_body": "",
            "landing_page_headline": "",
            "landing_page_subheadline": "",
            "landing_page_cta": "",
            "instagram_caption": "",
            "youtube_description": "",
            "meta_title": "",
            "meta_description": "",
            "call_to_action": "",
            "confidence_score": 0.0,
        }
        result = parser.parse(json.dumps(minimal))
        assert result.blog_title == ""
        assert result.twitter_thread == []
        assert result.confidence_score == 0.0


# ---------------------------------------------------------------------------
# Prompt tests
# ---------------------------------------------------------------------------

class TestPrompt:
    def test_prompt_is_registered(self):
        assert PROMPT_NAME in prompt_manager.list_prompts()

    def test_prompt_renders_without_error(self):
        rendered = prompt_manager.render(PROMPT_NAME, few_shot_example="EXAMPLE")
        assert len(rendered) > 0

    def test_prompt_contains_schema_fields(self):
        rendered = prompt_manager.render(PROMPT_NAME, few_shot_example="")
        assert "blog_title" in rendered
        assert "twitter_thread" in rendered
        assert "confidence_score" in rendered

    def test_prompt_contains_strict_rules(self):
        rendered = prompt_manager.render(PROMPT_NAME, few_shot_example="")
        assert "JSON" in rendered
        assert "markdown" in rendered.lower() or "code fences" in rendered.lower()

    def test_prompt_injects_few_shot_example(self):
        rendered = prompt_manager.render(PROMPT_NAME, few_shot_example="MY_EXAMPLE_MARKER")
        assert "MY_EXAMPLE_MARKER" in rendered


# ---------------------------------------------------------------------------
# Agent unit tests (LLM mocked)
# ---------------------------------------------------------------------------

class TestContentCreatorAgent:
    def test_successful_generation_stores_in_context(self):
        agent = ContentCreatorAgent()
        ctx = _full_context()
        req = _make_request()

        with patch("app.agents.content_creator.agent.llm.chat_completion", return_value=_VALID_JSON):
            resp = agent.run(req, ctx)

        assert resp.success is True
        assert CONTEXT_OUTPUT_KEY in ctx
        assert ctx.get(CONTEXT_OUTPUT_KEY)["blog_title"] == "Vector Search Without Borders: Run AI-Powered Search Anywhere"

    def test_response_data_contains_generated_content(self):
        agent = ContentCreatorAgent()
        ctx = _full_context()
        req = _make_request()

        with patch("app.agents.content_creator.agent.llm.chat_completion", return_value=_VALID_JSON):
            resp = agent.run(req, ctx)

        assert CONTEXT_OUTPUT_KEY in resp.data
        assert resp.data[CONTEXT_OUTPUT_KEY]["confidence_score"] == 0.88

    def test_response_data_contains_version(self):
        agent = ContentCreatorAgent()
        ctx = _full_context()
        req = _make_request()

        with patch("app.agents.content_creator.agent.llm.chat_completion", return_value=_VALID_JSON):
            resp = agent.run(req, ctx)

        assert resp.data["version"] == "1.0"

    def test_missing_product_intelligence_returns_failed_response(self):
        agent = ContentCreatorAgent()
        ctx = Context({
            CONTEXT_KEY_AUDIENCE: _AUDIENCE_STRATEGY,
            CONTEXT_KEY_TRENDS: _TREND_RESEARCH,
            CONTEXT_KEY_PLAN: _CONTENT_PLAN,
        })
        resp = agent.run(_make_request(), ctx)
        assert resp.success is False
        assert "product_intelligence" in resp.error

    def test_missing_audience_strategy_returns_failed_response(self):
        agent = ContentCreatorAgent()
        ctx = Context({
            CONTEXT_KEY_PRODUCT: _PRODUCT_INTELLIGENCE,
            CONTEXT_KEY_TRENDS: _TREND_RESEARCH,
            CONTEXT_KEY_PLAN: _CONTENT_PLAN,
        })
        resp = agent.run(_make_request(), ctx)
        assert resp.success is False
        assert "audience_strategy" in resp.error

    def test_missing_trend_research_returns_failed_response(self):
        agent = ContentCreatorAgent()
        ctx = Context({
            CONTEXT_KEY_PRODUCT: _PRODUCT_INTELLIGENCE,
            CONTEXT_KEY_AUDIENCE: _AUDIENCE_STRATEGY,
            CONTEXT_KEY_PLAN: _CONTENT_PLAN,
        })
        resp = agent.run(_make_request(), ctx)
        assert resp.success is False
        assert "trend_research" in resp.error

    def test_missing_content_plan_returns_failed_response(self):
        agent = ContentCreatorAgent()
        ctx = Context({
            CONTEXT_KEY_PRODUCT: _PRODUCT_INTELLIGENCE,
            CONTEXT_KEY_AUDIENCE: _AUDIENCE_STRATEGY,
            CONTEXT_KEY_TRENDS: _TREND_RESEARCH,
        })
        resp = agent.run(_make_request(), ctx)
        assert resp.success is False
        assert "content_plan" in resp.error

    def test_empty_context_returns_failed_response(self):
        agent = ContentCreatorAgent()
        resp = agent.run(_make_request(), Context())
        assert resp.success is False

    def test_does_not_overwrite_existing_context_keys(self):
        agent = ContentCreatorAgent()
        ctx = _full_context()
        ctx.set("some_other_key", "preserved_value")

        with patch("app.agents.content_creator.agent.llm.chat_completion", return_value=_VALID_JSON):
            agent.run(_make_request(), ctx)

        assert ctx.get("some_other_key") == "preserved_value"
        assert ctx.get(CONTEXT_KEY_PRODUCT) == _PRODUCT_INTELLIGENCE
        assert ctx.get(CONTEXT_KEY_AUDIENCE) == _AUDIENCE_STRATEGY
        assert ctx.get(CONTEXT_KEY_TRENDS) == _TREND_RESEARCH
        assert ctx.get(CONTEXT_KEY_PLAN) == _CONTENT_PLAN

    def test_empty_llm_response_returns_failed_response(self):
        agent = ContentCreatorAgent()
        ctx = _full_context()

        with patch("app.agents.content_creator.agent.llm.chat_completion", return_value=""):
            resp = agent.run(_make_request(), ctx)

        assert resp.success is False
        assert "OPENAI_API_KEY" in resp.error or "empty" in resp.error.lower()

    def test_invalid_json_from_llm_returns_failed_response(self):
        agent = ContentCreatorAgent()
        ctx = _full_context()

        with patch("app.agents.content_creator.agent.llm.chat_completion", return_value="{bad json}"):
            resp = agent.run(_make_request(), ctx)

        assert resp.success is False
        assert "JSON" in resp.error

    def test_schema_violation_from_llm_returns_failed_response(self):
        agent = ContentCreatorAgent()
        ctx = _full_context()
        bad = dict(_VALID_RESULT, confidence_score=99.0)

        with patch("app.agents.content_creator.agent.llm.chat_completion", return_value=json.dumps(bad)):
            resp = agent.run(_make_request(), ctx)

        assert resp.success is False
        assert "schema" in resp.error.lower()

    def test_agent_never_raises(self):
        agent = ContentCreatorAgent()
        ctx = _full_context()

        with patch("app.agents.content_creator.agent.llm.chat_completion", side_effect=RuntimeError("boom")):
            try:
                resp = agent.run(_make_request(), ctx)
            except Exception:
                pytest.fail("agent.run() must never raise")

        assert resp.success is False

    def test_empty_user_input_rejected(self):
        agent = ContentCreatorAgent()
        req = AgentRequest(agent_name="content_creator", user_input="   ")
        resp = agent.run(req, _full_context())
        assert resp.success is False
        assert "empty" in resp.error.lower()

    def test_execution_time_is_non_negative(self):
        agent = ContentCreatorAgent()
        ctx = _full_context()

        with patch("app.agents.content_creator.agent.llm.chat_completion", return_value=_VALID_JSON):
            resp = agent.run(_make_request(), ctx)

        assert resp.execution_time >= 0

    def test_agent_name_in_response(self):
        agent = ContentCreatorAgent()
        ctx = _full_context()

        with patch("app.agents.content_creator.agent.llm.chat_completion", return_value=_VALID_JSON):
            resp = agent.run(_make_request(), ctx)

        assert resp.agent_name == "content_creator"


# ---------------------------------------------------------------------------
# Agent registration tests
# ---------------------------------------------------------------------------

class TestAgentRegistration:
    def test_content_creator_is_registered(self):
        assert registry.is_registered("content_creator")

    def test_registry_returns_correct_class(self):
        cls = registry.get("content_creator")
        assert cls is ContentCreatorAgent

    def test_agent_name_attribute(self):
        assert ContentCreatorAgent.name == "content_creator"


# ---------------------------------------------------------------------------
# API endpoint tests
# ---------------------------------------------------------------------------

class TestContentCreatorEndpoint:
    _url = "/api/v1/agents/content-creator"

    def _body(self) -> dict:
        return {
            "product_intelligence": _PRODUCT_INTELLIGENCE,
            "audience_strategy": _AUDIENCE_STRATEGY,
            "trend_research": _TREND_RESEARCH,
            "content_plan": _CONTENT_PLAN,
        }

    def test_valid_request_returns_200(self):
        with patch("app.agents.content_creator.agent.llm.chat_completion", return_value=_VALID_JSON):
            resp = client.post(self._url, json=self._body())

        assert resp.status_code == 200
        body = resp.json()
        assert body["success"] is True
        assert body["agent_name"] == "content_creator"

    def test_missing_product_intelligence_rejected(self):
        body = {
            "audience_strategy": _AUDIENCE_STRATEGY,
            "trend_research": _TREND_RESEARCH,
            "content_plan": _CONTENT_PLAN,
        }
        assert client.post(self._url, json=body).status_code == 422

    def test_missing_audience_strategy_rejected(self):
        body = {
            "product_intelligence": _PRODUCT_INTELLIGENCE,
            "trend_research": _TREND_RESEARCH,
            "content_plan": _CONTENT_PLAN,
        }
        assert client.post(self._url, json=body).status_code == 422

    def test_missing_trend_research_rejected(self):
        body = {
            "product_intelligence": _PRODUCT_INTELLIGENCE,
            "audience_strategy": _AUDIENCE_STRATEGY,
            "content_plan": _CONTENT_PLAN,
        }
        assert client.post(self._url, json=body).status_code == 422

    def test_missing_content_plan_rejected(self):
        body = {
            "product_intelligence": _PRODUCT_INTELLIGENCE,
            "audience_strategy": _AUDIENCE_STRATEGY,
            "trend_research": _TREND_RESEARCH,
        }
        assert client.post(self._url, json=body).status_code == 422

    def test_empty_body_rejected(self):
        assert client.post(self._url, json={}).status_code == 422

    def test_no_api_key_returns_success_false(self):
        with patch("app.agents.content_creator.agent.llm.chat_completion", return_value=""):
            resp = client.post(self._url, json=self._body())

        assert resp.status_code == 200
        assert resp.json()["success"] is False

    def test_response_schema_fields_present(self):
        with patch("app.agents.content_creator.agent.llm.chat_completion", return_value=_VALID_JSON):
            resp = client.post(self._url, json=self._body())

        body = resp.json()
        assert "request_id" in body
        assert "execution_time" in body
        assert "data" in body
        assert "success" in body

    def test_generated_content_written_to_response_data(self):
        with patch("app.agents.content_creator.agent.llm.chat_completion", return_value=_VALID_JSON):
            resp = client.post(self._url, json=self._body())

        data = resp.json()["data"]
        assert CONTEXT_OUTPUT_KEY in data
        assert data[CONTEXT_OUTPUT_KEY]["blog_title"] == "Vector Search Without Borders: Run AI-Powered Search Anywhere"
        assert data[CONTEXT_OUTPUT_KEY]["confidence_score"] == 0.88

    def test_invalid_json_from_llm_returns_success_false(self):
        with patch("app.agents.content_creator.agent.llm.chat_completion", return_value="{bad json}"):
            resp = client.post(self._url, json=self._body())

        assert resp.status_code == 200
        assert resp.json()["success"] is False
