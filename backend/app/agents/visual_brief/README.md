# Visual Brief Agent

## Overview

The Visual Brief Agent transforms optimized marketing content into structured visual design instructions for downstream image-generation models. It does **not** generate images — it produces detailed, model-agnostic prompts and design specifications.

## Architecture

### Input Context (6 keys required)

The agent reads from Context:
- `product_intelligence` — Product metadata and features
- `audience_strategy` — Target audience and messaging tone
- `trend_research` — Keywords and trending topics
- `content_plan` — Campaign strategy and content pillars
- `generated_content` — Raw marketing copy from content creator
- `seo_optimized_content` — SEO-optimized versions of content

All six keys must be present. Missing any key raises `ExecutionError`.

### Output Context (1 key written)

The agent writes to Context:
- `visual_brief` — Structured visual design instructions

### Execution Flow

```
Input: AgentRequest + Context (6 keys)
  ↓
validate_input() — Ensure user_input is non-empty
  ↓
execute() — Read 6 context keys, validate presence
  ↓
build_user_prompt() — Combine all 6 objects into JSON
  ↓
prompt_manager.render() — Inject few-shot example
  ↓
llm.chat_completion() — Call LLM with system + user prompts
  ↓
parser.parse() — Strip fences, validate JSON, validate schema
  ↓
context.set("visual_brief", result.model_dump())
  ↓
Return: AgentResponse with success=True, data containing visual_brief
```

## Context Usage

### Reading

```python
product_intelligence = context.get("product_intelligence")
audience_strategy = context.get("audience_strategy")
trend_research = context.get("trend_research")
content_plan = context.get("content_plan")
generated_content = context.get("generated_content")
seo_optimized_content = context.get("seo_optimized_content")
```

### Writing

```python
context.set("visual_brief", result.model_dump())
```

The agent **never modifies** existing context keys. It only writes to `visual_brief`.

## Parser

### Input

Raw LLM response (string).

### Steps

1. **Strip markdown fences** — Removes ` ```json ` and ` ``` ` if present
2. **Parse JSON** — Converts string to dict
3. **Validate schema** — Ensures all required fields match `VisualBriefResult`
4. **Return model** — Returns validated `VisualBriefResult` instance

### Error Handling

Raises `ExecutionError` on:
- Empty response
- Invalid JSON
- Schema validation failure

## Prompt

### System Prompt

Registered as `visual_brief_system` with PromptManager.

**Key rules:**
- Return JSON only (no markdown, no prose)
- Generate visual instructions only (never regenerate copy)
- Respect audience_strategy tone
- Respect content_plan strategy
- Use SEO keywords from seo_optimized_content
- Produce prompts suitable for modern image-generation models
- Use consistent branding
- Output exactly the schema

### Few-Shot Example

One complete example (all 6 inputs → VisualBriefResult) injected into system prompt to improve schema compliance and reduce hallucination.

## API Endpoint

### POST `/api/v1/agents/visual-brief`

**Request body:**
```json
{
  "product_intelligence": {...},
  "audience_strategy": {...},
  "trend_research": {...},
  "content_plan": {...},
  "generated_content": {...},
  "seo_optimized_content": {...}
}
```

**Response:**
```json
{
  "success": true,
  "agent_name": "visual_brief",
  "request_id": "...",
  "execution_time": 2.34,
  "data": {
    "version": "1.0",
    "visual_brief": {
      "hero_image_prompt": "...",
      "linkedin_banner_prompt": "...",
      ...
      "confidence_score": 0.87
    }
  }
}
```

## Downstream Usage

The `visual_brief` output is consumed by image-generation models:

- **DALL-E 3** — Use `*_prompt` fields directly
- **Midjourney** — Use `*_prompt` fields with `/imagine` command
- **Stable Diffusion** — Use `*_prompt` fields with negative_prompt
- **Custom pipelines** — Use color_palette, typography, layout_recommendations for design system integration

## Schema

### VisualBriefResult

```python
hero_image_prompt: str
linkedin_banner_prompt: str
twitter_image_prompt: str
instagram_post_prompt: str
instagram_carousel_prompt: str
blog_feature_image_prompt: str
newsletter_header_prompt: str
thumbnail_prompt: str
infographic_prompt: str

illustration_style: str
photography_style: str
color_palette: list[str]
typography: str
layout_recommendations: list[str]
icon_style: str
branding_guidelines: str
visual_cta: str
negative_prompt: str
image_dimensions: dict[str, str]

confidence_score: float (0.0-1.0)
```

All fields are optional (default to empty string/list/dict).

## Testing

See `tests/test_visual_brief.py` for comprehensive test coverage:

- **TestDesignerLayer** — build_user_prompt() business logic
- **TestParser** — JSON parsing, markdown fences, schema validation
- **TestPrompt** — Prompt registration and rendering
- **TestVisualBriefAgent** — Agent execution, context handling, error cases
- **TestAgentRegistration** — Registry integration
- **TestVisualBriefEndpoint** — API endpoint validation

All tests mock `app.services.llm.chat_completion` at the canonical location.
