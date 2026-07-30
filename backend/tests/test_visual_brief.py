"""
Tests for the Visual Brief Agent (Phase 9).

Covers:
- Designer business layer (build_user_prompt)
- Parser: valid JSON, markdown fences, invalid JSON, schema violations
- Prompt registration and rendering
- Agent: successful execution, missing context keys, empty LLM response,
         invalid JSON from LLM, context read/write, never raises
- Agent registration in registry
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
from app.agents.visual_brief.agent import (
    VisualBriefAgent,
    CONTEXT_OUTPUT_KEY,
    CONTEXT_KEY_PRODUCT,
    CONTEXT_KEY_AUDIENCE,
    CONTEXT_KEY_TRENDS,
    CONTEXT_KEY_PLAN,
    CONTEXT_KEY_CONTENT,
    CONTEXT_KEY_SEO,
)
from app.agents.visual_brief import parser
from app.agents.visual_brief.schemas import VisualBriefResult
from app.agents.visual_brief.designer import build_user_prompt
from app.agents.prompt_manager import prompt_manager
from app.agents.visual_brief.prompts import PROMPT_NAME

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

_GENERATED_CONTENT = {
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
    "newsletter_body": "Hey,\\n\\nThis week we want to introduce you to FastVector.",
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

_SEO_OPTIMIZED_CONTENT = {
    "optimized_blog": "# Vector Search Without Borders: Run AI-Powered Search Anywhere with FastVector",
    "optimized_linkedin": "We just shipped FastVector — the open-source vector database WebAssembly solution.",
    "optimized_newsletter": "Subject: Vector search just got lighter — introducing FastVector",
    "optimized_landing_page": "# Vector Search Without Borders",
    "optimized_meta_title": "FastVector — Open-Source Vector Database WebAssembly | Lightweight Vector Search",
    "optimized_meta_description": "FastVector is a lightweight open-source vector database that runs entirely in WebAssembly.",
    "optimized_keywords": ["vector database WebAssembly", "lightweight vector search", "wasm vector store"],
    "keyword_density": {"vector database WebAssembly": 0.024, "lightweight vector search": 0.018},
    "internal_link_suggestions": ["Link 'getting started' to /docs/quickstart"],
    "external_link_suggestions": ["Link 'WebAssembly specification' to https://webassembly.org"],
    "heading_improvements": ["H1: Vector Search Without Borders", "H2: What Is WebAssembly"],
    "image_alt_text": ["FastVector architecture diagram showing WebAssembly runtime"],
    "seo_score": 87,
    "readability_score": 82,
    "improvement_summary": "Added primary keyword to H1 and meta title.",
    "confidence_score": 0.89,
}

_VALID_RESULT = {
    "hero_image_prompt": "Modern tech illustration showing a globe with interconnected nodes and WebAssembly logo.",
    "linkedin_banner_prompt": "Professional tech banner: FastVector logo on left, WebAssembly symbol.",
    "twitter_image_prompt": "Minimalist tech graphic: 'Vector Search Without Borders' headline.",
    "instagram_post_prompt": "Vibrant tech illustration: stylized vector database concept with WebAssembly elements.",
    "instagram_carousel_prompt": "5-slide carousel: 1) Hero with 'Vector Search Without Borders'.",
    "blog_feature_image_prompt": "Technical illustration: WebAssembly runtime environment with vector database concept.",
    "newsletter_header_prompt": "Email header graphic: 'Vector Search Without Borders' with FastVector logo.",
    "thumbnail_prompt": "YouTube thumbnail: Bold 'FastVector' text, WebAssembly logo.",
    "infographic_prompt": "Vertical infographic comparing traditional vector databases vs FastVector.",
    "illustration_style": "Modern, minimalist tech illustration with clean lines and geometric shapes.",
    "photography_style": "Not applicable — use illustrations and graphics only. No photography.",
    "color_palette": ["#0066FF", "#6600FF", "#00D9FF", "#FFFFFF", "#1A1A2E"],
    "typography": "Sans-serif fonts only. Primary: Inter or Roboto Bold for headlines.",
    "layout_recommendations": [
        "Hero image: place logo top-left, headline center, WebAssembly icon bottom-right",
        "Social posts: headline top, logo bottom, 20% padding on all sides",
    ],
    "icon_style": "Flat design with subtle shadows. Consistent stroke width (2px).",
    "branding_guidelines": "Always include FastVector logo. Use WebAssembly official logo where appropriate.",
    "visual_cta": "GitHub star icon with 'Star on GitHub' text in white on blue background.",
    "negative_prompt": "Avoid: photorealism, corporate stock photos, generic tech imagery, cluttered designs.",
    "image_dimensions": {
        "hero_image": "1920x1080",
        "linkedin_banner": "1200x627",
        "twitter_image": "1024x512",
        "instagram_post": "1080x1080",
        "blog_feature": "1200x600",
        "newsletter_header": "600x200",
        "thumbnail": "1280x720",
    },
    "confidence_score": 0.87,
}

_VALID_JSON = json.dumps(_VALID_RESULT)

def _full_context() -> Context:
    return Context({
        CONTEXT_KEY_PRODUCT: _PRODUCT_INTELLIGENCE,
        CONTEXT_KEY_AUDIENCE: _AUDIENCE_STRATEGY,
        CONTEXT_KEY_TRENDS: _TREND_RESEARCH,
        CONTEXT_KEY_PLAN: _CONTENT_PLAN,
        CONTEXT_KEY_CONTENT: _GENERATED_CONTENT,
        CONTEXT_KEY_SEO: _SEO_OPTIMIZED_CONTENT,
    })

def _make_request() -> AgentRequest:
    return AgentRequest(
        agent_name="visual_brief",
        user_input=json.dumps({
            "product_intelligence": _PRODUCT_INTELLIGENCE,
            "audience_strategy": _AUDIENCE_STRATEGY,
            "trend_research": _TREND_RESEARCH,
            "content_plan": _CONTENT_PLAN,
            "generated_content": _GENERATED_CONTENT,
            "seo_optimized_content": _SEO_OPTIMIZED_CONTENT,
        }),
    )

# ---------------------------------------------------------------------------
# Designer business layer tests
# ---------------------------------------------------------------------------

class TestDesignerLayer:
    def test_build_user_prompt_contains_all_six_inputs(self):
        result = build_user_prompt(
            _PRODUCT_INTELLIGENCE, _AUDIENCE_STRATEGY, _TREND_RESEARCH, 
            _CONTENT_PLAN, _GENERATED_CONTENT, _SEO_OPTIMIZED_CONTENT
        )
        parsed = json.loads(result)
        assert parsed["product_intelligence"]["product_name"] == "FastVector"
        assert parsed["audience_strategy"]["primary_audience"] == "Frontend developers building AI-powered web apps"
        assert parsed["trend_research"]["trending_topics"] == ["WebAssembly for AI workloads", "Edge AI inference"]
        assert parsed["content_plan"]["campaign_theme"] == "Vector Search Without Borders"
        assert parsed["generated_content"]["blog_title"] == "Vector Search Without Borders: Run AI-Powered Search Anywhere"
        assert parsed["seo_optimized_content"]["seo_score"] == 87

    def test_build_user_prompt_is_pretty_printed(self):
        result = build_user_prompt(
            _PRODUCT_INTELLIGENCE, _AUDIENCE_STRATEGY, _TREND_RESEARCH, 
            _CONTENT_PLAN, _GENERATED_CONTENT, _SEO_OPTIMIZED_CONTENT
        )
        assert "\n" in result

    def test_build_user_prompt_has_correct_top_level_keys(self):
        result = build_user_prompt(
            _PRODUCT_INTELLIGENCE, _AUDIENCE_STRATEGY, _TREND_RESEARCH, 
            _CONTENT_PLAN, _GENERATED_CONTENT, _SEO_OPTIMIZED_CONTENT
        )
        parsed = json.loads(result)
        assert set(parsed.keys()) == {
            "product_intelligence", "audience_strategy", "trend_research", 
            "content_plan", "generated_content", "seo_optimized_content"
        }

    def test_build_user_prompt_returns_valid_json_string(self):
        result = build_user_prompt(
            _PRODUCT_INTELLIGENCE, _AUDIENCE_STRATEGY, _TREND_RESEARCH, 
            _CONTENT_PLAN, _GENERATED_CONTENT, _SEO_OPTIMIZED_CONTENT
        )
        json.loads(result)

    def test_build_user_prompt_preserves_nested_structures(self):
        result = build_user_prompt(
            _PRODUCT_INTELLIGENCE, _AUDIENCE_STRATEGY, _TREND_RESEARCH, 
            _CONTENT_PLAN, _GENERATED_CONTENT, _SEO_OPTIMIZED_CONTENT
        )
        parsed = json.loads(result)
        assert isinstance(parsed["trend_research"]["primary_keywords"], list)
        assert isinstance(parsed["generated_content"]["twitter_thread"], list)
        assert isinstance(parsed["seo_optimized_content"]["keyword_density"], dict)

# ---------------------------------------------------------------------------
# Parser tests
# ---------------------------------------------------------------------------

class TestParser:
    def test_parses_clean_json(self):
        result = parser.parse(_VALID_JSON)
        assert isinstance(result, VisualBriefResult)
        assert result.confidence_score == 0.87
        assert result.hero_image_prompt == "Modern tech illustration showing a globe with interconnected nodes and WebAssembly logo."

    def test_strips_json_code_fence(self):
        fenced = f"```json\n{_VALID_JSON}\n```"
        result = parser.parse(fenced)
        assert result.confidence_score == 0.87

    def test_strips_plain_code_fence(self):
        fenced = f"```\n{_VALID_JSON}\n```"
        result = parser.parse(fenced)
        assert result.confidence_score == 0.87

    def test_raises_on_empty_string(self):
        with pytest.raises(ExecutionError, match="empty"):
            parser.parse("")

    def test_raises_on_whitespace_only(self):
        with pytest.raises(ExecutionError, match="empty"):
            parser.parse("   ")

    def test_raises_on_invalid_json(self):
        with pytest.raises(ExecutionError, match="not valid JSON"):
            parser.parse("{not: valid json}")

    def test_raises_on_confidence_score_too_high(self):
        bad = dict(_VALID_RESULT, confidence_score=1.5)
        with pytest.raises(ExecutionError, match="schema"):
            parser.parse(json.dumps(bad))

    def test_raises_on_confidence_score_negative(self):
        bad = dict(_VALID_RESULT, confidence_score=-0.1)
        with pytest.raises(ExecutionError, match="schema"):
            parser.parse(json.dumps(bad))

    def test_accepts_empty_color_palette(self):
        minimal = dict(_VALID_RESULT, color_palette=[])
        result = parser.parse(json.dumps(minimal))
        assert result.color_palette == []

    def test_accepts_empty_layout_recommendations(self):
        minimal = dict(_VALID_RESULT, layout_recommendations=[])
        result = parser.parse(json.dumps(minimal))
        assert result.layout_recommendations == []

    def test_accepts_empty_image_dimensions(self):
        minimal = dict(_VALID_RESULT, image_dimensions={})
        result = parser.parse(json.dumps(minimal))
        assert result.image_dimensions == {}

    def test_accepts_all_empty_optional_fields(self):
        minimal = {
            "hero_image_prompt": "",
            "linkedin_banner_prompt": "",
            "twitter_image_prompt": "",
            "instagram_post_prompt": "",
            "instagram_carousel_prompt": "",
            "blog_feature_image_prompt": "",
            "newsletter_header_prompt": "",
            "thumbnail_prompt": "",
            "infographic_prompt": "",
            "illustration_style": "",
            "photography_style": "",
            "color_palette": [],
            "typography": "",
            "layout_recommendations": [],
            "icon_style": "",
            "branding_guidelines": "",
            "visual_cta": "",
            "negative_prompt": "",
            "image_dimensions": {},
            "confidence_score": 0.0,
        }
        result = parser.parse(json.dumps(minimal))
        assert result.hero_image_prompt == ""
        assert result.color_palette == []
        assert result.confidence_score == 0.0

    def test_parses_color_palette_as_list(self):
        result = parser.parse(_VALID_JSON)
        assert isinstance(result.color_palette, list)
        assert "#0066FF" in result.color_palette

    def test_parses_layout_recommendations_as_list(self):
        result = parser.parse(_VALID_JSON)
        assert isinstance(result.layout_recommendations, list)
        assert len(result.layout_recommendations) == 2

    def test_parses_image_dimensions_as_dict(self):
        result = parser.parse(_VALID_JSON)
        assert isinstance(result.image_dimensions, dict)
        assert result.image_dimensions["hero_image"] == "1920x1080"

# ---------------------------------------------------------------------------
# Prompt tests
# ---------------------------------------------------------------------------

class TestPrompt:
    def test_prompt_is_registered(self):
        assert PROMPT_NAME in prompt_manager.list_prompts()

    def test_prompt_renders_without_error(self):
        rendered = prompt_manager.render(PROMPT_NAME, few_shot_example="EXAMPLE")
        assert len(rendered) > 0

    def test_prompt_contains_visual_rules(self):
        rendered = prompt_manager.render(PROMPT_NAME, few_shot_example="")
        assert "visual" in rendered.lower()

    def test_prompt_contains_json_only_rule(self):
        rendered = prompt_manager.render(PROMPT_NAME, few_shot_example="")
        assert "JSON" in rendered

    def test_prompt_injects_few_shot_example(self):
        rendered = prompt_manager.render(PROMPT_NAME, few_shot_example="MY_EXAMPLE_MARKER")
        assert "MY_EXAMPLE_MARKER" in rendered

    def test_prompt_contains_schema_fields(self):
        rendered = prompt_manager.render(PROMPT_NAME, few_shot_example="")
        assert "hero_image_prompt" in rendered
        assert "confidence_score" in rendered

    def test_prompt_contains_confidence_score_constraint(self):
        rendered = prompt_manager.render(PROMPT_NAME, few_shot_example="")
        assert "0.0" in rendered and "1.0" in rendered

# ---------------------------------------------------------------------------
# Agent unit tests (LLM mocked)
# ---------------------------------------------------------------------------

class TestVisualBriefAgent:
    def test_successful_execution_stores_in_context(self):
        agent = VisualBriefAgent()
        ctx = _full_context()
        req = _make_request()

        with patch("app.services.llm.chat_completion", return_value=_VALID_JSON):
            resp = agent.run(req, ctx)

        assert resp.success is True
        assert CONTEXT_OUTPUT_KEY in ctx
        assert ctx.get(CONTEXT_OUTPUT_KEY)["confidence_score"] == 0.87

    def test_response_data_contains_visual_brief(self):
        agent = VisualBriefAgent()
        ctx = _full_context()
        req = _make_request()

        with patch("app.services.llm.chat_completion", return_value=_VALID_JSON):
            resp = agent.run(req, ctx)

        assert CONTEXT_OUTPUT_KEY in resp.data
        assert resp.data[CONTEXT_OUTPUT_KEY]["hero_image_prompt"] == "Modern tech illustration showing a globe with interconnected nodes and WebAssembly logo."

    def test_response_data_contains_version(self):
        agent = VisualBriefAgent()
        ctx = _full_context()
        req = _make_request()

        with patch("app.services.llm.chat_completion", return_value=_VALID_JSON):
            resp = agent.run(req, ctx)

        assert resp.data["version"] == "1.0"

    def test_missing_product_intelligence_returns_failed_response(self):
        agent = VisualBriefAgent()
        ctx = Context({
            CONTEXT_KEY_AUDIENCE: _AUDIENCE_STRATEGY,
            CONTEXT_KEY_TRENDS: _TREND_RESEARCH,
            CONTEXT_KEY_PLAN: _CONTENT_PLAN,
            CONTEXT_KEY_CONTENT: _GENERATED_CONTENT,
            CONTEXT_KEY_SEO: _SEO_OPTIMIZED_CONTENT,
        })
        resp = agent.run(_make_request(), ctx)
        assert resp.success is False
        assert "product_intelligence" in resp.error

    def test_missing_audience_strategy_returns_failed_response(self):
        agent = VisualBriefAgent()
        ctx = Context({
            CONTEXT_KEY_PRODUCT: _PRODUCT_INTELLIGENCE,
            CONTEXT_KEY_TRENDS: _TREND_RESEARCH,
            CONTEXT_KEY_PLAN: _CONTENT_PLAN,
            CONTEXT_KEY_CONTENT: _GENERATED_CONTENT,
            CONTEXT_KEY_SEO: _SEO_OPTIMIZED_CONTENT,
        })
        resp = agent.run(_make_request(), ctx)
        assert resp.success is False
        assert "audience_strategy" in resp.error

    def test_missing_trend_research_returns_failed_response(self):
        agent = VisualBriefAgent()
        ctx = Context({
            CONTEXT_KEY_PRODUCT: _PRODUCT_INTELLIGENCE,
            CONTEXT_KEY_AUDIENCE: _AUDIENCE_STRATEGY,
            CONTEXT_KEY_PLAN: _CONTENT_PLAN,
            CONTEXT_KEY_CONTENT: _GENERATED_CONTENT,
            CONTEXT_KEY_SEO: _SEO_OPTIMIZED_CONTENT,
        })
        resp = agent.run(_make_request(), ctx)
        assert resp.success is False
        assert "trend_research" in resp.error

    def test_missing_content_plan_returns_failed_response(self):
        agent = VisualBriefAgent()
        ctx = Context({
            CONTEXT_KEY_PRODUCT: _PRODUCT_INTELLIGENCE,
            CONTEXT_KEY_AUDIENCE: _AUDIENCE_STRATEGY,
            CONTEXT_KEY_TRENDS: _TREND_RESEARCH,
            CONTEXT_KEY_CONTENT: _GENERATED_CONTENT,
            CONTEXT_KEY_SEO: _SEO_OPTIMIZED_CONTENT,
        })
        resp = agent.run(_make_request(), ctx)
        assert resp.success is False
        assert "content_plan" in resp.error

    def test_missing_generated_content_returns_failed_response(self):
        agent = VisualBriefAgent()
        ctx = Context({
            CONTEXT_KEY_PRODUCT: _PRODUCT_INTELLIGENCE,
            CONTEXT_KEY_AUDIENCE: _AUDIENCE_STRATEGY,
            CONTEXT_KEY_TRENDS: _TREND_RESEARCH,
            CONTEXT_KEY_PLAN: _CONTENT_PLAN,
            CONTEXT_KEY_SEO: _SEO_OPTIMIZED_CONTENT,
        })
        resp = agent.run(_make_request(), ctx)
        assert resp.success is False
        assert "generated_content" in resp.error

    def test_missing_seo_optimized_content_returns_failed_response(self):
        agent = VisualBriefAgent()
        ctx = Context({
            CONTEXT_KEY_PRODUCT: _PRODUCT_INTELLIGENCE,
            CONTEXT_KEY_AUDIENCE: _AUDIENCE_STRATEGY,
            CONTEXT_KEY_TRENDS: _TREND_RESEARCH,
            CONTEXT_KEY_PLAN: _CONTENT_PLAN,
            CONTEXT_KEY_CONTENT: _GENERATED_CONTENT,
        })
        resp = agent.run(_make_request(), ctx)
        assert resp.success is False
        assert "seo_optimized_content" in resp.error

    def test_empty_context_returns_failed_response(self):
        agent = VisualBriefAgent()
        resp = agent.run(_make_request(), Context())
        assert resp.success is False

    def test_does_not_overwrite_existing_context_keys(self):
        agent = VisualBriefAgent()
        ctx = _full_context()
        ctx.set("some_other_key", "preserved_value")

        with patch("app.services.llm.chat_completion", return_value=_VALID_JSON):
            agent.run(_make_request(), ctx)

        assert ctx.get("some_other_key") == "preserved_value"
        assert ctx.get(CONTEXT_KEY_PRODUCT) == _PRODUCT_INTELLIGENCE

    def test_empty_llm_response_returns_failed_response(self):
        agent = VisualBriefAgent()
        ctx = _full_context()

        with patch("app.services.llm.chat_completion", return_value=""):
            resp = agent.run(_make_request(), ctx)

        assert resp.success is False
        assert "OPENAI_API_KEY" in resp.error or "empty" in resp.error.lower()

    def test_invalid_json_from_llm_returns_failed_response(self):
        agent = VisualBriefAgent()
        ctx = _full_context()

        with patch("app.services.llm.chat_completion", return_value="{bad json}"):
            resp = agent.run(_make_request(), ctx)

        assert resp.success is False
        assert "JSON" in resp.error

    def test_schema_violation_from_llm_returns_failed_response(self):
        agent = VisualBriefAgent()
        ctx = _full_context()
        bad = dict(_VALID_RESULT, confidence_score=1.5)

        with patch("app.services.llm.chat_completion", return_value=json.dumps(bad)):
            resp = agent.run(_make_request(), ctx)

        assert resp.success is False
        assert "schema" in resp.error.lower()

    def test_agent_never_raises(self):
        agent = VisualBriefAgent()
        ctx = _full_context()

        with patch("app.services.llm.chat_completion", side_effect=RuntimeError("boom")):
            try:
                resp = agent.run(_make_request(), ctx)
            except Exception:
                pytest.fail("agent.run() must never raise")

        assert resp.success is False

    def test_empty_user_input_rejected(self):
        agent = VisualBriefAgent()
        req = AgentRequest(agent_name="visual_brief", user_input="   ")
        resp = agent.run(req, _full_context())
        assert resp.success is False
        assert "empty" in resp.error.lower()

    def test_execution_time_is_non_negative(self):
        agent = VisualBriefAgent()
        ctx = _full_context()

        with patch("app.services.llm.chat_completion", return_value=_VALID_JSON):
            resp = agent.run(_make_request(), ctx)

        assert resp.execution_time >= 0

    def test_agent_name_in_response(self):
        agent = VisualBriefAgent()
        ctx = _full_context()

        with patch("app.services.llm.chat_completion", return_value=_VALID_JSON):
            resp = agent.run(_make_request(), ctx)

        assert resp.agent_name == "visual_brief"

# ---------------------------------------------------------------------------
# Agent registration tests
# ---------------------------------------------------------------------------

class TestAgentRegistration:
    def test_visual_brief_is_registered(self):
        assert registry.is_registered("visual_brief")

    def test_registry_returns_correct_class(self):
        cls = registry.get("visual_brief")
        assert cls is VisualBriefAgent

    def test_agent_name_attribute(self):
        assert VisualBriefAgent.name == "visual_brief"

# ---------------------------------------------------------------------------
# API endpoint tests
# ---------------------------------------------------------------------------

class TestVisualBriefEndpoint:
    _url = "/api/v1/agents/visual-brief"

    def _body(self) -> dict:
        return {
            "product_intelligence": _PRODUCT_INTELLIGENCE,
            "audience_strategy": _AUDIENCE_STRATEGY,
            "trend_research": _TREND_RESEARCH,
            "content_plan": _CONTENT_PLAN,
            "generated_content": _GENERATED_CONTENT,
            "seo_optimized_content": _SEO_OPTIMIZED_CONTENT,
        }

    def test_valid_request_returns_200(self):
        with patch("app.services.llm.chat_completion", return_value=_VALID_JSON):
            resp = client.post(self._url, json=self._body())

        assert resp.status_code == 200
        body = resp.json()
        assert body["success"] is True
        assert body["agent_name"] == "visual_brief"

    def test_missing_product_intelligence_rejected(self):
        body = {
            "audience_strategy": _AUDIENCE_STRATEGY,
            "trend_research": _TREND_RESEARCH,
            "content_plan": _CONTENT_PLAN,
            "generated_content": _GENERATED_CONTENT,
            "seo_optimized_content": _SEO_OPTIMIZED_CONTENT,
        }
        assert client.post(self._url, json=body).status_code == 422

    def test_missing_audience_strategy_rejected(self):
        body = {
            "product_intelligence": _PRODUCT_INTELLIGENCE,
            "trend_research": _TREND_RESEARCH,
            "content_plan": _CONTENT_PLAN,
            "generated_content": _GENERATED_CONTENT,
            "seo_optimized_content": _SEO_OPTIMIZED_CONTENT,
        }
        assert client.post(self._url, json=body).status_code == 422

    def test_missing_trend_research_rejected(self):
        body = {
            "product_intelligence": _PRODUCT_INTELLIGENCE,
            "audience_strategy": _AUDIENCE_STRATEGY,
            "content_plan": _CONTENT_PLAN,
            "generated_content": _GENERATED_CONTENT,
            "seo_optimized_content": _SEO_OPTIMIZED_CONTENT,
        }
        assert client.post(self._url, json=body).status_code == 422

    def test_missing_content_plan_rejected(self):
        body = {
            "product_intelligence": _PRODUCT_INTELLIGENCE,
            "audience_strategy": _AUDIENCE_STRATEGY,
            "trend_research": _TREND_RESEARCH,
            "generated_content": _GENERATED_CONTENT,
            "seo_optimized_content": _SEO_OPTIMIZED_CONTENT,
        }
        assert client.post(self._url, json=body).status_code == 422

    def test_missing_generated_content_rejected(self):
        body = {
            "product_intelligence": _PRODUCT_INTELLIGENCE,
            "audience_strategy": _AUDIENCE_STRATEGY,
            "trend_research": _TREND_RESEARCH,
            "content_plan": _CONTENT_PLAN,
            "seo_optimized_content": _SEO_OPTIMIZED_CONTENT,
        }
        assert client.post(self._url, json=body).status_code == 422

    def test_missing_seo_optimized_content_rejected(self):
        body = {
            "product_intelligence": _PRODUCT_INTELLIGENCE,
            "audience_strategy": _AUDIENCE_STRATEGY,
            "trend_research": _TREND_RESEARCH,
            "content_plan": _CONTENT_PLAN,
            "generated_content": _GENERATED_CONTENT,
        }
        assert client.post(self._url, json=body).status_code == 422

    def test_empty_body_rejected(self):
        assert client.post(self._url, json={}).status_code == 422

    def test_no_api_key_returns_success_false(self):
        with patch("app.services.llm.chat_completion", return_value=""):
            resp = client.post(self._url, json=self._body())

        assert resp.status_code == 200
        assert resp.json()["success"] is False

    def test_response_schema_fields_present(self):
        with patch("app.services.llm.chat_completion", return_value=_VALID_JSON):
            resp = client.post(self._url, json=self._body())

        body = resp.json()
        assert "request_id" in body
        assert "execution_time" in body
        assert "data" in body
        assert "success" in body

    def test_visual_brief_written_to_response_data(self):
        with patch("app.services.llm.chat_completion", return_value=_VALID_JSON):
            resp = client.post(self._url, json=self._body())

        data = resp.json()["data"]
        assert CONTEXT_OUTPUT_KEY in data
        assert data[CONTEXT_OUTPUT_KEY]["confidence_score"] == 0.87
        assert data[CONTEXT_OUTPUT_KEY]["hero_image_prompt"] == "Modern tech illustration showing a globe with interconnected nodes and WebAssembly logo."

    def test_invalid_json_from_llm_returns_success_false(self):
        with patch("app.services.llm.chat_completion", return_value="{bad json}"):
            resp = client.post(self._url, json=self._body())

        assert resp.status_code == 200
        assert resp.json()["success"] is False

    def test_confidence_score_in_response(self):
        with patch("app.services.llm.chat_completion", return_value=_VALID_JSON):
            resp = client.post(self._url, json=self._body())

        data = resp.json()["data"]
        assert data[CONTEXT_OUTPUT_KEY]["confidence_score"] == 0.87

    def test_color_palette_in_response(self):
        with patch("app.services.llm.chat_completion", return_value=_VALID_JSON):
            resp = client.post(self._url, json=self._body())

        data = resp.json()["data"]
        assert "#0066FF" in data[CONTEXT_OUTPUT_KEY]["color_palette"]

    def test_image_dimensions_in_response(self):
        with patch("app.services.llm.chat_completion", return_value=_VALID_JSON):
            resp = client.post(self._url, json=self._body())

        data = resp.json()["data"]
        assert data[CONTEXT_OUTPUT_KEY]["image_dimensions"]["hero_image"] == "1920x1080"
