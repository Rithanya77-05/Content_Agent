# Content Planner Agent

Transforms structured market intelligence into a content strategy plan.
This is the fourth agent in the Autonomous Content Studio pipeline.

---

## Planning Flow

```
POST /api/v1/agents/content-planner
        │
        ▼
ContentPlannerRequest (Pydantic — requires product_intelligence,
                       audience_strategy, and trend_research dicts)
        │
        ▼
AgentExecutor.run(request, context=Context({
    "product_intelligence": ...,
    "audience_strategy":    ...,
    "trend_research":       ...
}))
        │
        ▼
ContentPlannerAgent.execute()
   ├── context.get("product_intelligence")  → raises ExecutionError if missing
   ├── context.get("audience_strategy")     → raises ExecutionError if missing
   ├── context.get("trend_research")        → raises ExecutionError if missing
   ├── prompt_manager.render()              → system prompt with few-shot example
   ├── planner.build_user_prompt()          → combines all three dicts into JSON string
   ├── llm.chat_completion()               → raw JSON string from OpenAI
   └── parser.parse()
          ├── _strip_fences()             → remove markdown code fences
          ├── json.loads()                → parse to dict
          └── ContentPlan.model_validate() → Pydantic validation
        │
        ▼
context.set("content_plan", content_plan.model_dump())
        │
        ▼
AgentResponse(success=True, data={"version": "1.0", "content_plan": {...}})
```

---

## File Responsibilities

| File | Responsibility |
|---|---|
| `agent.py` | Orchestrates planning: reads three Context keys, builds prompt, calls LLM, parses result, writes Context |
| `schemas.py` | `ContentPlan` output model (19 fields) + `ContentPlannerRequest` API input model |
| `prompts.py` | Registers the system prompt template with the global `prompt_manager` |
| `examples.py` | One-shot FastVector example (product + audience + trends → content plan) injected into the prompt |
| `parser.py` | Strips markdown fences, parses JSON, validates against `ContentPlan` |
| `planner.py` | Business layer: combines all three upstream dicts into the LLM user-prompt string |
| `__init__.py` | Registers `ContentPlannerAgent` with the global `registry` on import |

---

## Prompt Design

Nine hard constraints in the system prompt:

1. Return only valid JSON — no markdown, no prose
2. Use ONLY information present in the three input objects
3. Reasonable inferences directly supported by input data are permitted
4. Leave unknown fields as `""`, `[]`, or `0`
5. Never generate final marketing copy or finished content
6. Return only structured planning data — outlines, sequences, strategies, metrics
7. `estimated_content_count` must be a non-negative integer
8. `confidence_score` reflects planning completeness (0.0–1.0)
9. JSON must exactly match the 19-field schema

A complete few-shot example is appended via `$few_shot_example` substitution.

---

## Parser

`parser.parse(raw)` raises `ExecutionError` (caught by `BaseAgent.run()`) in three cases:

- Empty/whitespace input → `"LLM returned an empty response"`
- Invalid JSON → `"LLM response is not valid JSON: ..."`
- Schema violation → `"LLM response does not match the expected schema: ..."`

---

## Planner Service

`planner.build_user_prompt(product_intelligence, audience_strategy, trend_research)`
combines all three dicts into a single pretty-printed JSON object under the keys
`product_intelligence`, `audience_strategy`, and `trend_research`. Keeping this
outside the agent makes it independently testable and keeps `agent.py` focused
on orchestration only.

---

## Context Integration

This agent reads three upstream keys and writes one new downstream key:

```python
# Read (set by prior agents)
product_intelligence = context.get("product_intelligence")  # raises if absent
audience_strategy    = context.get("audience_strategy")     # raises if absent
trend_research       = context.get("trend_research")        # raises if absent

# Write (consumed by downstream agents)
context.set("content_plan", content_plan.model_dump())
```

Existing Context keys are never overwritten.

---

## Downstream Integration

The `ContentCreatorAgent` (Phase 7) will read:

```python
plan = context.get("content_plan")
# Use plan["blog_outline"], plan["social_content_plan"],
# plan["hook_strategy"], plan["cta_strategy"] to generate
# the actual content pieces.
```

No re-planning needed. The Context object is the single source of truth for
the entire pipeline run.
