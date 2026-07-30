# Content Creator Agent

## Purpose

Generates complete, publish-ready marketing content by executing the blueprint
produced by the Content Planner. This agent is a pure executor — it never
invents strategy, it only writes copy.

## Pipeline Position

```
Product Input
↓
Content Understanding   → product_intelligence
↓
Audience Strategy       → audience_strategy
↓
Trend Research          → trend_research
↓
Content Planner         → content_plan
↓
Content Creator         → generated_content   ← this agent
```

## Context

| Key | Direction | Description |
|-----|-----------|-------------|
| `product_intelligence` | Read | Structured product facts |
| `audience_strategy` | Read | Target audience and messaging |
| `trend_research` | Read | SEO keywords and trending topics |
| `content_plan` | Read | Campaign blueprint from Content Planner |
| `generated_content` | Write | All generated marketing content |

## Output Schema (`ContentCreatorResult`)

| Field | Type | Description |
|-------|------|-------------|
| `blog_title` | str | SEO-optimised blog post title |
| `blog_intro` | str | Opening paragraph |
| `blog_body` | str | Main body content |
| `blog_conclusion` | str | Closing paragraph with CTA |
| `linkedin_post` | str | LinkedIn post copy |
| `twitter_thread` | list[str] | Numbered tweet thread |
| `newsletter_subject` | str | Email subject line |
| `newsletter_body` | str | Full newsletter body |
| `landing_page_headline` | str | Hero headline |
| `landing_page_subheadline` | str | Supporting subheadline |
| `landing_page_cta` | str | Primary CTA button text |
| `instagram_caption` | str | Instagram caption with hashtags |
| `youtube_description` | str | YouTube video description |
| `meta_title` | str | SEO meta title |
| `meta_description` | str | SEO meta description |
| `call_to_action` | str | Universal CTA statement |
| `confidence_score` | float | 0.0–1.0 quality confidence |

## API Endpoint

```
POST /api/v1/agents/content-creator
```

Request body requires all four upstream dicts:
- `product_intelligence`
- `audience_strategy`
- `trend_research`
- `content_plan`

## Design Principles

- **No strategy invention** — follows `content_plan` exactly
- **SEO-aware** — uses `trend_research.primary_keywords` naturally
- **Tone-consistent** — matches `audience_strategy.recommended_tone`
- **Hook-driven** — opens with `content_plan.hook_strategy`
- **CTA-aligned** — closes with `content_plan.cta_strategy`
