# Trend Research Agent

Identifies market opportunities, SEO opportunities, competitor positioning,
trending topics, search intent, and content gaps from structured
`ProductIntelligence` and `AudienceStrategy`.

This is the third agent in the Autonomous Content Studio pipeline.

---

## Market Intelligence Flow

```
POST /api/v1/agents/trend-research
        │
        ▼
TrendResearchRequest (Pydantic — requires product_intelligence + audience_strategy dicts)
        │
        ▼
AgentExecutor.run(request, context=Context({
    "product_intelligence": ...,
    "audience_strategy": ...
}))
        │
        ▼
TrendResearchAgent.execute()
   ├── context.get("product_intelligence")   → raises ExecutionError if missing
   ├── context.get("audience_strategy")      → raises ExecutionError if missing
   ├── prompt_manager.render()               → system prompt with few-shot example
   ├── research.build_user_prompt()          → combines both dicts into JSON string
   ├── llm.chat_completion()                 → raw JSON string from OpenAI
   └── parser.parse()
          ├── _strip_fences()               → remove markdown code fences
          ├── json.loads()                  → parse to dict
          └── TrendResearch.model_validate() → Pydantic validation
        │
        ▼
context.set("trend_research", trend_research.model_dump())
        │
        ▼
AgentResponse(success=True, data={"version": "1.0", "trend_research": {...}})
```

---

## File Responsibilities

| File | Responsibility |
|---|---|
| `agent.py` | Orchestrates research: reads both Context keys, builds prompt, calls LLM, parses result, writes Context |
| `schemas.py` | `TrendResearch` output model (16 fields) + `TrendResearchRequest` API input model |
| `prompts.py` | Registers the system prompt template with the global `prompt_manager` |
| `examples.py` | One-shot FastVector example (product + audience → trend research) injected into the prompt |
| `parser.py` | Strips markdown fences, parses JSON, validates against `TrendResearch` |
| `research.py` | Business layer: combines `product_intelligence` and `audience_strategy` into the LLM user-prompt string |
| `__init__.py` | Registers `TrendResearchAgent` with the global `registry` on import |

---

## Prompt Design

Eight hard constraints in the system prompt:

1. Return only valid JSON — no markdown, no prose
2. Use ONLY information present in the ProductIntelligence and AudienceStrategy inputs
3. Reasonable inferences directly supported by input data are permitted
4. Leave unknown fields as `""` or `[]`, never invent
5. Never generate marketing copy, blog posts, or social media posts
6. Never generate content — only structured market intelligence
7. `confidence_score` reflects inference completeness (0.0–1.0)
8. JSON must exactly match the 16-field schema

A complete few-shot example is appended via `$few_shot_example` substitution.

---

## Parser

`parser.parse(raw)` raises `ExecutionError` (caught by `BaseAgent.run()`) in three cases:

- Empty/whitespace input → `"LLM returned an empty response"`
- Invalid JSON → `"LLM response is not valid JSON: ..."`
- Schema violation → `"LLM response does not match the expected schema: ..."`

---

## Business Layer

`research.build_user_prompt(product_intelligence, audience_strategy)` combines
both dicts into a single pretty-printed JSON object. Keeping this outside the
agent makes it independently testable and keeps `agent.py` focused on
orchestration only.

---

## Context Integration

This agent reads two upstream keys and writes one new downstream key:

```python
# Read (set by prior agents)
product_intelligence = context.get("product_intelligence")  # raises if absent
audience_strategy    = context.get("audience_strategy")     # raises if absent

# Write (consumed by downstream agents)
context.set("trend_research", trend_research.model_dump())
```

Existing Context keys are never overwritten.

---

## Downstream Integration

The `ContentPlanningAgent` (Phase 6) will read:

```python
trends = context.get("trend_research")
# Use trends["primary_keywords"], trends["recommended_angles"],
# trends["content_gaps"] to build a structured content plan.
```

No re-research needed. The Context object is the single source of truth for
the entire pipeline run.
