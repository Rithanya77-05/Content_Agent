# SEO Optimization Agent

## Purpose

Optimizes generated marketing content for search engine visibility and
readability. This agent is a pure optimizer — it improves keyword placement,
headings, metadata, and linking suggestions without regenerating or
reinventing the content strategy.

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
Content Creator         → generated_content
↓
SEO Optimization        → seo_optimized_content   ← this agent
```

## Context

| Key | Direction | Description |
|-----|-----------|-------------|
| `product_intelligence` | Read | Structured product facts |
| `audience_strategy` | Read | Target audience and messaging |
| `trend_research` | Read | SEO keywords and trending topics |
| `content_plan` | Read | Campaign blueprint |
| `generated_content` | Read | Raw marketing content from Content Creator |
| `seo_optimized_content` | Write | SEO-improved content and recommendations |

## Output Schema (`SEOOptimizationResult`)

| Field | Type | Description |
|-------|------|-------------|
| `optimized_blog` | str | SEO-improved blog post |
| `optimized_linkedin` | str | SEO-improved LinkedIn post |
| `optimized_newsletter` | str | SEO-improved newsletter |
| `optimized_landing_page` | str | SEO-improved landing page copy |
| `optimized_meta_title` | str | Improved meta title (keyword-rich) |
| `optimized_meta_description` | str | Improved meta description with CTA |
| `optimized_keywords` | list[str] | Final ordered keyword list |
| `keyword_density` | dict[str, float] | Keyword → density ratio |
| `internal_link_suggestions` | list[str] | Suggested internal links |
| `external_link_suggestions` | list[str] | Suggested authoritative external links |
| `heading_improvements` | list[str] | H1/H2/H3 structure recommendations |
| `image_alt_text` | list[str] | Alt text suggestions for images |
| `seo_score` | int | 0–100 overall SEO quality score |
| `readability_score` | int | 0–100 content readability score |
| `improvement_summary` | str | Plain-English summary of all changes |
| `confidence_score` | float | 0.0–1.0 quality confidence |

## API Endpoint

```
POST /api/v1/agents/seo-optimizer
```

Request body requires all five upstream dicts:
- `product_intelligence`
- `audience_strategy`
- `trend_research`
- `content_plan`
- `generated_content`

## Design Principles

- **Optimize, never regenerate** — improves existing copy only
- **Keyword-faithful** — uses only keywords from `trend_research`
- **Tone-preserving** — never changes `audience_strategy.recommended_tone`
- **CTA-preserving** — never changes `content_plan.cta_strategy`
- **Strategy-faithful** — never changes `content_plan` decisions
