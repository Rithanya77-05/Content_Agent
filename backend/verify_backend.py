"""
Complete backend verification script.
Run from backend/: python verify_backend.py
"""
import sys, os, json, time
sys.path.insert(0, '.')

PASS = "[PASS]"
FAIL = "[FAIL]"
WARN = "[WARN]"

results = []

def check(label, condition, detail=""):
    status = PASS if condition else FAIL
    msg = f"{status} {label}"
    if detail:
        msg += f"  =>  {detail}"
    print(msg)
    results.append((status, label))
    return condition

# ─────────────────────────────────────────────
# 1. App import + config
# ─────────────────────────────────────────────
print("\n=== 1. APP IMPORT & CONFIG ===")
try:
    from app.main import app
    check("app.main imports cleanly", True)
except Exception as e:
    check("app.main imports cleanly", False, str(e))
    sys.exit(1)

try:
    from app.core.config import settings
    check("Settings loaded", True, f"APP={settings.APP_NAME} v{settings.APP_VERSION}")
    keys = settings.groq_api_keys
    check("Groq API key(s) present", len(keys) > 0, f"{len(keys)} key(s) loaded")
    if keys:
        check("Key #1 format valid", keys[0].startswith("gsk_"), f"{keys[0][:12]}...")
except Exception as e:
    check("Settings loaded", False, str(e))

# ─────────────────────────────────────────────
# 2. Route registration
# ─────────────────────────────────────────────
print("\n=== 2. ROUTE REGISTRATION ===")
from fastapi.routing import APIRoute

def collect_routes(app_or_router, prefix=""):
    found = []
    for route in getattr(app_or_router, 'routes', []):
        if isinstance(route, APIRoute):
            for m in route.methods:
                found.append((m, route.path))
        if hasattr(route, 'routes'):
            found.extend(collect_routes(route, prefix))
    return found

all_routes = collect_routes(app)
route_paths = [p for _, p in all_routes]

expected = [
    ("GET",  "/"),
    ("GET",  "/health"),
    ("POST", "/api/v1/pipeline/run"),
    ("POST", "/api/v1/agents/content-understanding"),
    ("POST", "/api/v1/agents/audience-strategy"),
    ("POST", "/api/v1/agents/trend-research"),
    ("POST", "/api/v1/agents/content-planner"),
    ("POST", "/api/v1/agents/content-creator"),
    ("POST", "/api/v1/agents/seo-optimizer"),
    ("POST", "/api/v1/agents/visual-brief"),
]

print("All registered routes:")
for method, path in sorted(all_routes, key=lambda x: x[1]):
    print(f"  {method:6} {path}")

print()
for method, path in expected:
    found = any(m == method and p == path for m, p in all_routes)
    check(f"{method} {path}", found)

# ─────────────────────────────────────────────
# 3. Agent registry
# ─────────────────────────────────────────────
print("\n=== 3. AGENT REGISTRY ===")
from app.agents.registry import registry

expected_agents = [
    "content_understanding",
    "audience_strategy",
    "trend_research",
    "content_planner",
    "content_creator",
    "seo_optimizer",
    "visual_brief",
]

registered = registry.list_agents()
print(f"Registered agents: {registered}")

for name in expected_agents:
    check(f"Agent '{name}' registered", registry.is_registered(name))

check("Exactly 7 agents registered", len(registered) == 7, f"found {len(registered)}")

# ─────────────────────────────────────────────
# 4. Agent instantiation
# ─────────────────────────────────────────────
print("\n=== 4. AGENT INSTANTIATION ===")
for name in expected_agents:
    try:
        cls = registry.get(name)
        agent = cls()
        check(f"Agent '{name}' instantiates", True, f"class={cls.__name__}")
    except Exception as e:
        check(f"Agent '{name}' instantiates", False, str(e))

# ─────────────────────────────────────────────
# 5. Pipeline endpoint via TestClient
# ─────────────────────────────────────────────
print("\n=== 5. PIPELINE ENDPOINT (TestClient) ===")
from fastapi.testclient import TestClient
from unittest.mock import patch

client = TestClient(app)

# 5a. GET /
resp = client.get("/")
check("GET / returns 200", resp.status_code == 200, f"status={resp.status_code}")
check("GET / body has status=running", resp.json().get("status") == "running", str(resp.json()))

# 5b. GET /health
resp = client.get("/health")
check("GET /health returns 200", resp.status_code == 200)
check("GET /health body correct", resp.json() == {"status": "healthy"}, str(resp.json()))

# 5c. POST /api/v1/pipeline/run — empty body rejected
resp = client.post("/api/v1/pipeline/run", json={})
check("POST /run rejects empty body (422)", resp.status_code == 422)

# 5d. POST /api/v1/pipeline/run — empty string rejected
resp = client.post("/api/v1/pipeline/run", json={"product_text": ""})
check("POST /run rejects empty string (422)", resp.status_code == 422)

# ─────────────────────────────────────────────
# 6. Full mocked pipeline (all 7 stages)
# ─────────────────────────────────────────────
print("\n=== 6. FULL MOCKED PIPELINE (7 stages) ===")

PI = {"product_name":"ErgoPro","product_category":"Peripherals","short_description":"Silent ergonomic mouse.","long_description":"USB-C charged wireless mouse.","target_problem":"Wrist strain","key_features":["Silent clicks","USB-C"],"benefits":["Comfort"],"use_cases":["Office"],"competitive_advantages":["Silent"],"technical_stack":[],"supported_platforms":["Windows","Mac"],"pricing_model":"$49","confidence_score":0.9}
AS = {"primary_audience":"Office workers","secondary_audiences":[],"buyer_personas":[],"industry":"Consumer Electronics","business_size":"SMB","decision_makers":[],"pain_points":["Wrist pain"],"motivations":["Comfort"],"objections":[],"business_goals":[],"preferred_platforms":["LinkedIn"],"preferred_content_formats":["Blog"],"recommended_tone":"Professional","messaging_angle":"Comfort first","value_proposition":"Silent ergonomic mouse","call_to_action_style":"Buy now","technical_level":"Low","customer_journey_stage":"Awareness","confidence_score":0.85}
TR = {"trending_topics":["ergonomic peripherals"],"primary_keywords":["ergonomic mouse"],"secondary_keywords":[],"long_tail_keywords":[],"competitor_positioning":[],"market_opportunities":[],"search_intent":"Transactional","content_gaps":[],"industry_trends":[],"recommended_hashtags":["#ErgoMouse"],"platform_trends":[],"seasonal_opportunities":[],"emerging_topics":[],"recommended_angles":[],"keyword_clusters":[],"confidence_score":0.8}
CP = {"campaign_objective":"Drive sales","campaign_theme":"Work in comfort","storytelling_angle":"Pain-free productivity","content_pillars":["Ergonomics"],"recommended_platforms":["LinkedIn"],"publishing_sequence":[],"posting_schedule":"Weekly","hook_strategy":"Lead with pain","cta_strategy":"Buy now","blog_outline":["Intro","Features","CTA"],"social_content_plan":[],"newsletter_outline":[],"landing_page_structure":[],"keyword_allocation":[],"hashtag_allocation":[],"platform_priorities":[],"success_metrics":["Sales"],"estimated_content_count":5,"confidence_score":0.85}
GC = {"blog_title":"The Silent Revolution","blog_intro":"Tired of noisy clicks?","blog_body":"ErgoPro changes everything.","blog_conclusion":"Try it today.","linkedin_post":"Introducing ErgoPro.","twitter_thread":["1/ ErgoPro is here."],"newsletter_subject":"Meet ErgoPro","newsletter_body":"Hello, meet ErgoPro.","landing_page_headline":"Work in Silence","landing_page_subheadline":"USB-C charged ergonomic mouse.","landing_page_cta":"Buy Now","instagram_caption":"Silent. Ergonomic. Powerful.","youtube_description":"ErgoPro walkthrough.","meta_title":"ErgoPro Mouse","meta_description":"Silent ergonomic mouse with USB-C.","call_to_action":"Buy Now","confidence_score":0.88}
SO = {"optimized_blog":"# The Silent Revolution","optimized_linkedin":"Introducing ErgoPro — the silent ergonomic mouse.","optimized_newsletter":"Subject: Meet ErgoPro","optimized_landing_page":"# Work in Silence","optimized_meta_title":"ErgoPro — Silent Ergonomic Mouse","optimized_meta_description":"Silent ergonomic mouse with USB-C charging.","optimized_keywords":["ergonomic mouse"],"keyword_density":{"ergonomic mouse":0.02},"internal_link_suggestions":[],"external_link_suggestions":[],"heading_improvements":["H1: The Silent Revolution"],"image_alt_text":["ErgoPro mouse"],"seo_score":88,"readability_score":84,"improvement_summary":"Added primary keyword to H1.","confidence_score":0.89}
VB = {"hero_image_prompt":"Minimalist mouse on clean desk.","linkedin_banner_prompt":"Professional banner.","twitter_image_prompt":"Bold graphic.","instagram_post_prompt":"Vibrant product shot.","instagram_carousel_prompt":"5-slide carousel.","blog_feature_image_prompt":"Product detail shot.","newsletter_header_prompt":"Email header.","thumbnail_prompt":"YouTube thumbnail.","infographic_prompt":"Vertical infographic.","illustration_style":"Minimalist.","photography_style":"Product photography.","color_palette":["#FFFFFF","#000000"],"typography":"Sans-serif.","layout_recommendations":["Logo top-left"],"icon_style":"Flat.","branding_guidelines":"Always show logo.","visual_cta":"Buy Now","negative_prompt":"Avoid clutter.","image_dimensions":{"hero":"1920x1080"},"confidence_score":0.87}

responses = [json.dumps(PI), json.dumps(AS), json.dumps(TR), json.dumps(CP), json.dumps(GC), json.dumps(SO), json.dumps(VB)]

with patch("app.services.llm.chat_completion", side_effect=responses):
    resp = client.post("/api/v1/pipeline/run", json={"product_text": "Wireless ergonomic mouse with silent buttons and USB-C charging."})

check("POST /run returns 200", resp.status_code == 200, f"status={resp.status_code}")
body = resp.json()
check("success=True", body.get("success") is True, str(body.get("success")))
check("error=None", body.get("error") is None, str(body.get("error")))

stages = body.get("stages", {})
ctx = body.get("context", {})

stage_order = ["content_understanding","audience_strategy","trend_research","content_planner","content_creator","seo_optimizer","visual_brief"]
ctx_keys    = ["product_intelligence","audience_strategy","trend_research","content_plan","generated_content","seo_optimized_content","visual_brief"]

print("\nStage results:")
for i, name in enumerate(stage_order):
    present = name in stages
    success = stages.get(name, {}).get("success", False)
    etime   = stages.get(name, {}).get("execution_time", -1)
    check(f"  Stage {i+1} '{name}' present+success", present and success, f"exec_time={etime:.4f}s")

print("\nContext keys:")
for key in ctx_keys:
    check(f"  context['{key}'] present", key in ctx)

check("All 7 stages present", len(stages) == 7, f"found {len(stages)}")
check("All 7 context keys present", len(ctx) == 7, f"found {len(ctx)}")

# Spot-check values
check("product_name='ErgoPro'", ctx.get("product_intelligence",{}).get("product_name") == "ErgoPro")
check("seo_score=88", ctx.get("seo_optimized_content",{}).get("seo_score") == 88)
check("visual_brief confidence=0.87", ctx.get("visual_brief",{}).get("confidence_score") == 0.87)

# ─────────────────────────────────────────────
# 7. Pipeline halt-on-failure tests
# ─────────────────────────────────────────────
print("\n=== 7. PIPELINE HALT-ON-FAILURE ===")

# Fail at stage 1
with patch("app.services.llm.chat_completion", side_effect=[""]):
    r = client.post("/api/v1/pipeline/run", json={"product_text": "test"})
b = r.json()
check("Halts at stage 1: success=False", b["success"] is False)
check("Halts at stage 1: only 1 stage in response", len(b["stages"]) == 1, f"stages={list(b['stages'].keys())}")
check("Halts at stage 1: error populated", b["error"] is not None)

# Fail at stage 4
with patch("app.services.llm.chat_completion", side_effect=[json.dumps(PI), json.dumps(AS), json.dumps(TR), ""]):
    r = client.post("/api/v1/pipeline/run", json={"product_text": "test"})
b = r.json()
check("Halts at stage 4: success=False", b["success"] is False)
check("Halts at stage 4: 4 stages in response", len(b["stages"]) == 4, f"stages={list(b['stages'].keys())}")
check("Halts at stage 4: stages 1-3 succeeded", all(b["stages"][s]["success"] for s in ["content_understanding","audience_strategy","trend_research"]))
check("Halts at stage 4: stage 4 failed", b["stages"]["content_planner"]["success"] is False)

# ─────────────────────────────────────────────
# 8. Groq key manager
# ─────────────────────────────────────────────
print("\n=== 8. GROQ KEY MANAGER ===")
from app.services.key_manager import GroqKeyManager, AllKeysExhaustedError, _parse_retry_seconds

mgr = GroqKeyManager(["key-A", "key-B", "key-C"])
idx, label, client_obj = mgr.acquire()
check("acquire() returns key #1", idx == 0 and label == "Key #1")
check("key_count=3", mgr.key_count == 3)

import json as _json, httpx
from groq import RateLimitError
req  = httpx.Request("POST", "https://api.groq.com/")
resp_obj = httpx.Response(429, headers={"retry-after": "60"}, content=b'{}', request=req)
exc  = RateLimitError("rate limit", response=resp_obj, body=None)
cd   = mgr.mark_rate_limited(0, exc)
check("mark_rate_limited returns 60s", cd == 60.0, f"got {cd}")

idx2, label2, _ = mgr.acquire()
check("After rate-limit key #1, acquire returns key #2", idx2 == 1 and label2 == "Key #2")

mgr2 = GroqKeyManager(["solo"])
mgr2.mark_rate_limited(0, exc)
try:
    mgr2.acquire()
    check("AllKeysExhaustedError raised when all cooling", False)
except AllKeysExhaustedError as e:
    check("AllKeysExhaustedError raised when all cooling", True, str(e)[:60])

try:
    GroqKeyManager([])
    check("Empty key list raises AllKeysExhaustedError", False)
except AllKeysExhaustedError:
    check("Empty key list raises AllKeysExhaustedError", True)

# ─────────────────────────────────────────────
# 9. Individual agent schemas
# ─────────────────────────────────────────────
print("\n=== 9. AGENT SCHEMA VALIDATION ===")
from app.agents.content_understanding.schemas import ProductIntelligence
from app.agents.audience_strategy.schemas import AudienceStrategy
from app.agents.trend_research.schemas import TrendResearch
from app.agents.content_planner.schemas import ContentPlan
from app.agents.content_creator.schemas import GeneratedContent
from app.agents.seo_optimizer.schemas import SEOOptimizedContent
from app.agents.visual_brief.schemas import VisualBrief

schema_tests = [
    ("ProductIntelligence", ProductIntelligence, PI),
    ("AudienceStrategy",    AudienceStrategy,    AS),
    ("TrendResearch",       TrendResearch,        TR),
    ("ContentPlan",         ContentPlan,          CP),
    ("GeneratedContent",    GeneratedContent,     GC),
    ("SEOOptimizedContent", SEOOptimizedContent,  SO),
    ("VisualBrief",         VisualBrief,          VB),
]

for name, model, data in schema_tests:
    try:
        obj = model.model_validate(data)
        check(f"{name} schema validates", True, f"confidence={getattr(obj,'confidence_score','-')}")
    except Exception as e:
        check(f"{name} schema validates", False, str(e)[:80])

# ─────────────────────────────────────────────
# 10. Parser round-trip
# ─────────────────────────────────────────────
print("\n=== 10. PARSER ROUND-TRIP ===")
from app.agents.content_understanding import parser as cu_parser
from app.agents.audience_strategy import parser as as_parser
from app.agents.trend_research import parser as tr_parser
from app.agents.content_planner import parser as cp_parser
from app.agents.content_creator import parser as cc_parser
from app.agents.seo_optimizer import parser as seo_parser
from app.agents.visual_brief import parser as vb_parser

parsers = [
    ("content_understanding parser", cu_parser, PI),
    ("audience_strategy parser",     as_parser, AS),
    ("trend_research parser",        tr_parser, TR),
    ("content_planner parser",       cp_parser, CP),
    ("content_creator parser",       cc_parser, GC),
    ("seo_optimizer parser",         seo_parser, SO),
    ("visual_brief parser",          vb_parser, VB),
]

for name, parser_mod, data in parsers:
    try:
        result = parser_mod.parse(json.dumps(data))
        check(f"{name} parses valid JSON", True)
    except Exception as e:
        check(f"{name} parses valid JSON", False, str(e)[:80])

    try:
        parser_mod.parse("")
        check(f"{name} rejects empty string", False)
    except Exception:
        check(f"{name} rejects empty string", True)

# ─────────────────────────────────────────────
# 11. Context flow
# ─────────────────────────────────────────────
print("\n=== 11. CONTEXT FLOW ===")
from app.agents.context import Context

ctx_obj = Context()
ctx_obj.set("product_intelligence", PI)
check("Context.set/get works", ctx_obj.get("product_intelligence") == PI)
check("Context.__contains__ works", "product_intelligence" in ctx_obj)
check("Context.get missing returns default", ctx_obj.get("missing", "default") == "default")
d = ctx_obj.to_dict()
check("Context.to_dict returns copy", d is not ctx_obj._store)
ctx_copy = ctx_obj.copy()
ctx_copy.set("product_intelligence", {"product_name": "changed"})
check("Context.copy is independent", ctx_obj.get("product_intelligence") == PI)

# ─────────────────────────────────────────────
# Summary
# ─────────────────────────────────────────────
print("\n" + "="*60)
print("SUMMARY")
print("="*60)
passed = sum(1 for s, _ in results if s == PASS)
failed = sum(1 for s, _ in results if s == FAIL)
print(f"PASSED: {passed}")
print(f"FAILED: {failed}")
print(f"TOTAL:  {len(results)}")

if failed:
    print("\nFAILED CHECKS:")
    for s, label in results:
        if s == FAIL:
            print(f"  {FAIL} {label}")
    sys.exit(1)
else:
    print("\nAll checks passed.")
