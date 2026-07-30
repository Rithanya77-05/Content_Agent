# Audience Strategy Agent

Infers target audience and messaging strategy from structured `ProductIntelligence`.
This is the second agent in the Autonomous Content Studio pipeline.

---

## Audience Inference Flow

```
POST /api/v1/agents/audience-strategy
        │
        ▼
AudienceStrategyRequest (Pydantic — requires product_intelligence dict)
        │
        ▼
AgentExecutor.run(request, context=Context({"product_intelligence": ...}))
        │
        ▼
AudienceStrategyAgent.execute()
   ├── context.get("product_intelligence")   → validated presence, raises ExecutionError if missing
   ├── prompt_manager.render()               → system prompt with few-shot example
   ├── strategy.build_user_prompt()          → serialises ProductIntelligence to JSON string
   ├── llm.chat_completion()                 → raw JSON string from OpenAI
   └── parser.parse()
          ├── _strip_fences()               → remove markdown code fences
          ├── json.loads()                  → parse to dict
          └── AudienceStrategy.model_validate()  → Pydantic validation
        │
        ▼
context.set("audience_strategy", audience_strategy.model_dump())
        │
        ▼
AgentResponse(success=True, data={"version": "1.0", "audience_strategy": {...}})
```

---

## File Responsibilities

| File | Responsibility |
|---|---|
| `agent.py` | Orchestrates inference: reads Context, builds prompt, calls LLM, parses result, writes Context |
| `schemas.py` | `AudienceStrategy` output model (19 fields) + `AudienceStrategyRequest` API input model |
| `prompts.py` | Registers the system prompt template with the global `prompt_manager` |
| `examples.py` | One-shot FastVector example injected into the prompt to improve schema compliance |
| `parser.py` | Strips markdown fences, parses JSON, validates against `AudienceStrategy` |
| `strategy.py` | Business layer: serialises `product_intelligence` dict into the LLM user-prompt string |
| `__init__.py` | Registers `AudienceStrategyAgent` with the global `registry` on import |

---

## Prompt Design

The system prompt enforces eight hard constraints:

1. Return only valid JSON — no markdown, no prose
2. Use ONLY information present in the ProductIntelligence input
3. Reasonable inferences directly supported by product data are permitted
4. Leave unknown fields as `""` or `[]`, never invent
5. Never generate marketing copy
6. Never perform SEO, content planning, or content generation
7. `confidence_score` reflects inference completeness (0.0–1.0)
8. JSON must exactly match the 19-field schema

A complete few-shot example (FastVector → AudienceStrategy) is appended via `$few_shot_example` substitution.

---

## Parser

`parser.parse(raw)` raises `ExecutionError` (caught by `BaseAgent.run()`) in three cases:

- Empty/whitespace input → `"LLM returned an empty response"`
- Invalid JSON → `"LLM response is not valid JSON: ..."`
- Schema violation → `"LLM response does not match the expected schema: ..."`

---

## Strategy Layer

`strategy.build_user_prompt(product_intelligence)` serialises the dict to a
pretty-printed JSON string. This keeps the transformation logic outside the
agent and independently testable.

---

## Context Integration

This agent reads from and writes to the shared `Context`:

```python
# Read (set by ContentUnderstandingAgent)
product_intelligence = context.get("product_intelligence")

# Write (consumed by downstream agents)
context.set("audience_strategy", audience_strategy.model_dump())
```

The agent raises `ExecutionError` immediately if `product_intelligence` is absent,
ensuring the pipeline fails fast with a clear message rather than producing
empty or hallucinated output.

---

## Downstream Integration

The `TrendResearchAgent` (Phase 5) and `ContentPlanningAgent` (Phase 6) will read:

```python
audience = context.get("audience_strategy")
# Use audience["primary_audience"], audience["pain_points"],
# audience["preferred_platforms"] to guide trend research and content planning.
```

No re-inference needed. The Context object is the single source of truth for
the entire pipeline run.
