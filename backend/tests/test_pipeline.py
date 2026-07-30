"""
Tests for the full pipeline endpoint (Phase 6 + Phase 11 integration).

Covers:
- Full successful pipeline run (all seven stages mocked)
- Pipeline halts at content_understanding failure
- Pipeline halts at audience_strategy failure
- Pipeline halts at trend_research failure
- Pipeline halts at content_planner failure
- Pipeline halts at content_creator failure
- Pipeline halts at seo_optimizer failure
- Pipeline halts at visual_brief failure
- Empty product_text rejected at API layer
- Response structure: stages, context, success flag
- Partial context returned on failure
- All seven context keys present on success
"""
import json
from contextlib import contextmanager
from unittest.mock import patch
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)

_URL = "/api/v1/pipeline/run"

# ---------------------------------------------------------------------------
# Minimal valid LLM payloads for all seven stages
# ---------------------------------------------------------------------------

_PRODUCT_INTELLIGENCE = {
    "product_name": "FastVector",
    "product_category": "Database",
    "short_description": "A lightweight vector database.",
    "long_description": "Runs in WebAssembly.",
    "target_problem": "Heavy infrastructure.",
    "key_features": ["WebAssembly runtime"],
    "benefits": ["No server required"],
    "use_cases": ["Semantic search"],
    "competitive_advantages": ["Runs in WebAssembly"],
    "technical_stack": ["WebAssembly"],
    "supported_platforms": ["Browser"],
    "pricing_model": "Free",
    "confidence_score": 0.8,
}

_AUDIENCE_STRATEGY = {
    "primary_audience": "Frontend developers",
    "secondary_audiences": [],
    "buyer_personas": [],
    "industry": "Software",
    "business_size": "Startup",
    "decision_makers": [],
    "pain_points": [],
    "motivations": [],
    "objections": [],
    "business_goals": [],
    "preferred_platforms": ["GitHub"],
    "preferred_content_formats": [],
    "recommended_tone": "Technical",
    "messaging_angle": "Zero infrastructure",
    "value_proposition": "WebAssembly vector search",
    "call_to_action_style": "Star on GitHub",
    "technical_level": "High",
    "customer_journey_stage": "Awareness",
    "confidence_score": 0.8,
}

_TREND_RESEARCH = {
    "trending_topics": ["WebAssembly AI"],
    "primary_keywords": ["vector database wasm"],
    "secondary_keywords": [],
    "long_tail_keywords": [],
    "competitor_positioning": [],
    "market_opportunities": [],
    "search_intent": "Informational",
    "content_gaps": [],
    "industry_trends": [],
    "recommended_hashtags": ["#WebAssembly"],
    "platform_trends": [],
    "seasonal_opportunities": [],
    "emerging_topics": [],
    "recommended_angles": [],
    "keyword_clusters": [],
    "confidence_score": 0.8,
}

_CONTENT_PLAN = {
    "campaign_objective": "Drive adoption",
    "campaign_theme": "Zero infrastructure AI",
    "storytelling_angle": "Remove the last barrier",
    "content_pillars": ["Education"],
    "recommended_platforms": ["GitHub"],
    "publishing_sequence": ["Blog post"],
    "posting_schedule": "Weekly",
    "hook_strategy": "Start with the problem",
    "cta_strategy": "Star on GitHub",
    "blog_outline": ["Intro", "Solution", "Tutorial"],
    "social_content_plan": ["Twitter thread"],
    "newsletter_outline": ["Hook", "CTA"],
    "landing_page_structure": ["Hero", "CTA"],
    "keyword_allocation": ["vector database wasm"],
    "hashtag_allocation": ["#WebAssembly"],
    "platform_priorities": ["GitHub"],
    "success_metrics": ["Stars"],
    "estimated_content_count": 5,
    "confidence_score": 0.85,
}

_GENERATED_CONTENT = {
    "blog_title": "Vector Search Without Borders",
    "blog_intro": "Every developer hits the same wall.",
    "blog_body": "WebAssembly changes everything.",
    "blog_conclusion": "FastVector is the answer.",
    "linkedin_post": "We shipped FastVector.",
    "twitter_thread": ["1/ FastVector runs in WebAssembly."],
    "newsletter_subject": "Introducing FastVector",
    "newsletter_body": "Hey, meet FastVector.",
    "landing_page_headline": "Vector Search Without Borders",
    "landing_page_subheadline": "No servers required.",
    "landing_page_cta": "Star on GitHub",
    "instagram_caption": "Vector search in the browser.",
    "youtube_description": "FastVector walkthrough.",
    "meta_title": "FastVector — Vector Database",
    "meta_description": "Lightweight vector database in WebAssembly.",
    "call_to_action": "Star on GitHub",
    "confidence_score": 0.88,
}

_SEO_OPTIMIZED_CONTENT = {
    "optimized_blog": "# Vector Search Without Borders",
    "optimized_linkedin": "We shipped FastVector — the WebAssembly vector database.",
    "optimized_newsletter": "Subject: Introducing FastVector",
    "optimized_landing_page": "# Vector Search Without Borders",
    "optimized_meta_title": "FastVector — Open-Source Vector Database WebAssembly",
    "optimized_meta_description": "Lightweight open-source vector database in WebAssembly.",
    "optimized_keywords": ["vector database WebAssembly"],
    "keyword_density": {"vector database WebAssembly": 0.024},
    "internal_link_suggestions": [],
    "external_link_suggestions": [],
    "heading_improvements": ["H1: Vector Search Without Borders"],
    "image_alt_text": ["FastVector architecture diagram"],
    "seo_score": 87,
    "readability_score": 82,
    "improvement_summary": "Added primary keyword to H1.",
    "confidence_score": 0.89,
}

_VISUAL_BRIEF = {
    "hero_image_prompt": "Modern tech illustration with WebAssembly logo.",
    "linkedin_banner_prompt": "Professional tech banner with FastVector logo.",
    "twitter_image_prompt": "Minimalist tech graphic.",
    "instagram_post_prompt": "Vibrant tech illustration.",
    "instagram_carousel_prompt": "5-slide carousel.",
    "blog_feature_image_prompt": "Technical illustration.",
    "newsletter_header_prompt": "Email header graphic.",
    "thumbnail_prompt": "YouTube thumbnail.",
    "infographic_prompt": "Vertical infographic.",
    "illustration_style": "Modern minimalist.",
    "photography_style": "Not applicable.",
    "color_palette": ["#0066FF", "#6600FF"],
    "typography": "Sans-serif only.",
    "layout_recommendations": ["Logo top-left"],
    "icon_style": "Flat design.",
    "branding_guidelines": "Always include FastVector logo.",
    "visual_cta": "Star on GitHub",
    "negative_prompt": "Avoid photorealism.",
    "image_dimensions": {"hero_image": "1920x1080"},
    "confidence_score": 0.87,
}

# All agents share the same llm module object, so we patch the single
# canonical target and use side_effect to control per-call responses.
_LLM_PATH = "app.services.llm.chat_completion"


@contextmanager
def _patch_all_stages():
    """Patch the shared LLM function to return all seven stage payloads in order."""
    responses = [
        json.dumps(_PRODUCT_INTELLIGENCE),
        json.dumps(_AUDIENCE_STRATEGY),
        json.dumps(_TREND_RESEARCH),
        json.dumps(_CONTENT_PLAN),
        json.dumps(_GENERATED_CONTENT),
        json.dumps(_SEO_OPTIMIZED_CONTENT),
        json.dumps(_VISUAL_BRIEF),
    ]
    with patch(_LLM_PATH, side_effect=responses):
        yield


# ---------------------------------------------------------------------------
# Full pipeline success
# ---------------------------------------------------------------------------

class TestPipelineSuccess:
    def test_returns_200(self):
        with _patch_all_stages():
            resp = client.post(_URL, json={"product_text": "FastVector is a vector database."})
        assert resp.status_code == 200

    def test_success_flag_true(self):
        with _patch_all_stages():
            resp = client.post(_URL, json={"product_text": "FastVector is a vector database."})
        assert resp.json()["success"] is True

    def test_all_four_stages_present(self):
        with _patch_all_stages():
            resp = client.post(_URL, json={"product_text": "FastVector is a vector database."})
        stages = resp.json()["stages"]
        assert "content_understanding" in stages
        assert "audience_strategy" in stages
        assert "trend_research" in stages
        assert "content_planner" in stages

    def test_all_stages_succeeded(self):
        with _patch_all_stages():
            resp = client.post(_URL, json={"product_text": "FastVector is a vector database."})
        for name, stage in resp.json()["stages"].items():
            assert stage["success"] is True, f"Stage '{name}' failed"

    def test_all_four_context_keys_present(self):
        with _patch_all_stages():
            resp = client.post(_URL, json={"product_text": "FastVector is a vector database."})
        ctx = resp.json()["context"]
        assert "product_intelligence" in ctx
        assert "audience_strategy" in ctx
        assert "trend_research" in ctx
        assert "content_plan" in ctx

    def test_context_product_name_correct(self):
        with _patch_all_stages():
            resp = client.post(_URL, json={"product_text": "FastVector is a vector database."})
        assert resp.json()["context"]["product_intelligence"]["product_name"] == "FastVector"

    def test_context_campaign_theme_correct(self):
        with _patch_all_stages():
            resp = client.post(_URL, json={"product_text": "FastVector is a vector database."})
        assert resp.json()["context"]["content_plan"]["campaign_theme"] == "Zero infrastructure AI"

    def test_stages_have_execution_time(self):
        with _patch_all_stages():
            resp = client.post(_URL, json={"product_text": "FastVector is a vector database."})
        for stage in resp.json()["stages"].values():
            assert "execution_time" in stage
            assert stage["execution_time"] >= 0

    def test_no_error_field_on_success(self):
        with _patch_all_stages():
            resp = client.post(_URL, json={"product_text": "FastVector is a vector database."})
        assert resp.json()["error"] is None


# ---------------------------------------------------------------------------
# Pipeline halts on stage failure
# ---------------------------------------------------------------------------

class TestPipelineFailure:
    def test_halts_at_content_understanding(self):
        with patch(_LLM_PATH, side_effect=[""]):
            resp = client.post(_URL, json={"product_text": "FastVector is a vector database."})

        body = resp.json()
        assert resp.status_code == 200
        assert body["success"] is False
        assert "content_understanding" in body["stages"]
        assert "audience_strategy" not in body["stages"]
        assert "trend_research" not in body["stages"]
        assert "content_planner" not in body["stages"]

    def test_halts_at_audience_strategy(self):
        with patch(_LLM_PATH, side_effect=[json.dumps(_PRODUCT_INTELLIGENCE), ""]):
            resp = client.post(_URL, json={"product_text": "FastVector is a vector database."})

        body = resp.json()
        assert body["success"] is False
        assert body["stages"]["content_understanding"]["success"] is True
        assert body["stages"]["audience_strategy"]["success"] is False
        assert "trend_research" not in body["stages"]
        assert "content_planner" not in body["stages"]

    def test_halts_at_trend_research(self):
        with patch(_LLM_PATH, side_effect=[
            json.dumps(_PRODUCT_INTELLIGENCE),
            json.dumps(_AUDIENCE_STRATEGY),
            "",
        ]):
            resp = client.post(_URL, json={"product_text": "FastVector is a vector database."})

        body = resp.json()
        assert body["success"] is False
        assert body["stages"]["trend_research"]["success"] is False
        assert "content_planner" not in body["stages"]

    def test_halts_at_content_planner(self):
        with patch(_LLM_PATH, side_effect=[
            json.dumps(_PRODUCT_INTELLIGENCE),
            json.dumps(_AUDIENCE_STRATEGY),
            json.dumps(_TREND_RESEARCH),
            "",
        ]):
            resp = client.post(_URL, json={"product_text": "FastVector is a vector database."})

        body = resp.json()
        assert body["success"] is False
        assert body["stages"]["content_planner"]["success"] is False

    def test_partial_context_returned_on_failure(self):
        with patch(_LLM_PATH, side_effect=[json.dumps(_PRODUCT_INTELLIGENCE), ""]):
            resp = client.post(_URL, json={"product_text": "FastVector is a vector database."})

        ctx = resp.json()["context"]
        assert "product_intelligence" in ctx
        assert "audience_strategy" not in ctx

    def test_error_message_populated_on_failure(self):
        with patch(_LLM_PATH, side_effect=[""]):
            resp = client.post(_URL, json={"product_text": "FastVector is a vector database."})

        assert resp.json()["error"] is not None
        assert len(resp.json()["error"]) > 0


# ---------------------------------------------------------------------------
# Input validation
# ---------------------------------------------------------------------------

class TestPipelineValidation:
    def test_empty_product_text_rejected(self):
        resp = client.post(_URL, json={"product_text": ""})
        assert resp.status_code == 422

    def test_missing_product_text_rejected(self):
        resp = client.post(_URL, json={})
        assert resp.status_code == 422

    def test_whitespace_only_text_rejected(self):
        # min_length=1 catches empty string; whitespace passes Pydantic but
        # content_understanding validate_input catches it — returns success=False
        with patch(_LLM_PATH, side_effect=[""]):
            resp = client.post(_URL, json={"product_text": "   "})

        assert resp.status_code in (200, 422)
        if resp.status_code == 200:
            assert resp.json()["success"] is False


# ---------------------------------------------------------------------------
# Full 7-stage pipeline tests
# ---------------------------------------------------------------------------

class TestFullPipeline:
    def test_returns_200(self):
        with _patch_all_stages():
            resp = client.post(_URL, json={"product_text": "FastVector is a vector database."})
        assert resp.status_code == 200

    def test_success_flag_true(self):
        with _patch_all_stages():
            resp = client.post(_URL, json={"product_text": "FastVector is a vector database."})
        assert resp.json()["success"] is True

    def test_all_seven_stages_present(self):
        with _patch_all_stages():
            resp = client.post(_URL, json={"product_text": "FastVector is a vector database."})
        stages = resp.json()["stages"]
        assert "content_understanding" in stages
        assert "audience_strategy" in stages
        assert "trend_research" in stages
        assert "content_planner" in stages
        assert "content_creator" in stages
        assert "seo_optimizer" in stages
        assert "visual_brief" in stages

    def test_all_seven_stages_succeeded(self):
        with _patch_all_stages():
            resp = client.post(_URL, json={"product_text": "FastVector is a vector database."})
        for name, stage in resp.json()["stages"].items():
            assert stage["success"] is True, f"Stage '{name}' failed"

    def test_all_seven_context_keys_present(self):
        with _patch_all_stages():
            resp = client.post(_URL, json={"product_text": "FastVector is a vector database."})
        ctx = resp.json()["context"]
        assert "product_intelligence" in ctx
        assert "audience_strategy" in ctx
        assert "trend_research" in ctx
        assert "content_plan" in ctx
        assert "generated_content" in ctx
        assert "seo_optimized_content" in ctx
        assert "visual_brief" in ctx

    def test_no_error_on_full_success(self):
        with _patch_all_stages():
            resp = client.post(_URL, json={"product_text": "FastVector is a vector database."})
        assert resp.json()["error"] is None

    def test_all_stages_have_execution_time(self):
        with _patch_all_stages():
            resp = client.post(_URL, json={"product_text": "FastVector is a vector database."})
        for stage in resp.json()["stages"].values():
            assert "execution_time" in stage
            assert stage["execution_time"] >= 0

    def test_context_product_name_correct(self):
        with _patch_all_stages():
            resp = client.post(_URL, json={"product_text": "FastVector is a vector database."})
        assert resp.json()["context"]["product_intelligence"]["product_name"] == "FastVector"

    def test_context_blog_title_correct(self):
        with _patch_all_stages():
            resp = client.post(_URL, json={"product_text": "FastVector is a vector database."})
        assert resp.json()["context"]["generated_content"]["blog_title"] == "Vector Search Without Borders"

    def test_context_seo_score_correct(self):
        with _patch_all_stages():
            resp = client.post(_URL, json={"product_text": "FastVector is a vector database."})
        assert resp.json()["context"]["seo_optimized_content"]["seo_score"] == 87

    def test_context_visual_brief_confidence_correct(self):
        with _patch_all_stages():
            resp = client.post(_URL, json={"product_text": "FastVector is a vector database."})
        assert resp.json()["context"]["visual_brief"]["confidence_score"] == 0.87

    def test_prior_four_stages_still_succeed_in_full_run(self):
        with _patch_all_stages():
            resp = client.post(_URL, json={"product_text": "FastVector is a vector database."})
        stages = resp.json()["stages"]
        assert stages["content_understanding"]["success"] is True
        assert stages["audience_strategy"]["success"] is True
        assert stages["trend_research"]["success"] is True
        assert stages["content_planner"]["success"] is True

    def test_halts_at_content_creator(self):
        responses = [
            json.dumps(_PRODUCT_INTELLIGENCE),
            json.dumps(_AUDIENCE_STRATEGY),
            json.dumps(_TREND_RESEARCH),
            json.dumps(_CONTENT_PLAN),
            "",  # content_creator fails
        ]
        with patch(_LLM_PATH, side_effect=responses):
            resp = client.post(_URL, json={"product_text": "FastVector is a vector database."})

        body = resp.json()
        assert body["success"] is False
        assert body["stages"]["content_creator"]["success"] is False
        assert "seo_optimizer" not in body["stages"]
        assert "visual_brief" not in body["stages"]

    def test_halts_at_seo_optimizer(self):
        responses = [
            json.dumps(_PRODUCT_INTELLIGENCE),
            json.dumps(_AUDIENCE_STRATEGY),
            json.dumps(_TREND_RESEARCH),
            json.dumps(_CONTENT_PLAN),
            json.dumps(_GENERATED_CONTENT),
            "",  # seo_optimizer fails
        ]
        with patch(_LLM_PATH, side_effect=responses):
            resp = client.post(_URL, json={"product_text": "FastVector is a vector database."})

        body = resp.json()
        assert body["success"] is False
        assert body["stages"]["seo_optimizer"]["success"] is False
        assert "visual_brief" not in body["stages"]

    def test_halts_at_visual_brief(self):
        responses = [
            json.dumps(_PRODUCT_INTELLIGENCE),
            json.dumps(_AUDIENCE_STRATEGY),
            json.dumps(_TREND_RESEARCH),
            json.dumps(_CONTENT_PLAN),
            json.dumps(_GENERATED_CONTENT),
            json.dumps(_SEO_OPTIMIZED_CONTENT),
            "",  # visual_brief fails
        ]
        with patch(_LLM_PATH, side_effect=responses):
            resp = client.post(_URL, json={"product_text": "FastVector is a vector database."})

        body = resp.json()
        assert body["success"] is False
        assert body["stages"]["visual_brief"]["success"] is False

    def test_partial_context_on_content_creator_failure(self):
        responses = [
            json.dumps(_PRODUCT_INTELLIGENCE),
            json.dumps(_AUDIENCE_STRATEGY),
            json.dumps(_TREND_RESEARCH),
            json.dumps(_CONTENT_PLAN),
            "",  # content_creator fails
        ]
        with patch(_LLM_PATH, side_effect=responses):
            resp = client.post(_URL, json={"product_text": "FastVector is a vector database."})

        ctx = resp.json()["context"]
        assert "product_intelligence" in ctx
        assert "audience_strategy" in ctx
        assert "trend_research" in ctx
        assert "content_plan" in ctx
        assert "generated_content" not in ctx
        assert "seo_optimized_content" not in ctx
        assert "visual_brief" not in ctx

    def test_partial_context_on_seo_optimizer_failure(self):
        responses = [
            json.dumps(_PRODUCT_INTELLIGENCE),
            json.dumps(_AUDIENCE_STRATEGY),
            json.dumps(_TREND_RESEARCH),
            json.dumps(_CONTENT_PLAN),
            json.dumps(_GENERATED_CONTENT),
            "",  # seo_optimizer fails
        ]
        with patch(_LLM_PATH, side_effect=responses):
            resp = client.post(_URL, json={"product_text": "FastVector is a vector database."})

        ctx = resp.json()["context"]
        assert "generated_content" in ctx
        assert "seo_optimized_content" not in ctx
        assert "visual_brief" not in ctx

    def test_partial_context_on_visual_brief_failure(self):
        responses = [
            json.dumps(_PRODUCT_INTELLIGENCE),
            json.dumps(_AUDIENCE_STRATEGY),
            json.dumps(_TREND_RESEARCH),
            json.dumps(_CONTENT_PLAN),
            json.dumps(_GENERATED_CONTENT),
            json.dumps(_SEO_OPTIMIZED_CONTENT),
            "",  # visual_brief fails
        ]
        with patch(_LLM_PATH, side_effect=responses):
            resp = client.post(_URL, json={"product_text": "FastVector is a vector database."})

        ctx = resp.json()["context"]
        assert "seo_optimized_content" in ctx
        assert "visual_brief" not in ctx

    def test_error_message_populated_on_content_creator_failure(self):
        responses = [
            json.dumps(_PRODUCT_INTELLIGENCE),
            json.dumps(_AUDIENCE_STRATEGY),
            json.dumps(_TREND_RESEARCH),
            json.dumps(_CONTENT_PLAN),
            "",
        ]
        with patch(_LLM_PATH, side_effect=responses):
            resp = client.post(_URL, json={"product_text": "FastVector is a vector database."})

        assert resp.json()["error"] is not None
        assert len(resp.json()["error"]) > 0

    def test_error_message_populated_on_visual_brief_failure(self):
        responses = [
            json.dumps(_PRODUCT_INTELLIGENCE),
            json.dumps(_AUDIENCE_STRATEGY),
            json.dumps(_TREND_RESEARCH),
            json.dumps(_CONTENT_PLAN),
            json.dumps(_GENERATED_CONTENT),
            json.dumps(_SEO_OPTIMIZED_CONTENT),
            "",
        ]
        with patch(_LLM_PATH, side_effect=responses):
            resp = client.post(_URL, json={"product_text": "FastVector is a vector database."})

        assert resp.json()["error"] is not None
