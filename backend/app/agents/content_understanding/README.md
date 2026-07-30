# Content Understanding Agent

Converts raw product text into structured `ProductIntelligence`.
This is the first agent in the Autonomous Content Studio pipeline.

---

## Extraction Flow

```
POST /api/v1/agents/content-understanding
        │
        ▼
ContentUnderstandingRequest (Pydantic validation)
        │
        ▼
AgentExecutor.run()
        │
        ▼
ContentUnderstandingAgent.execute()
   ├── prompt_manager.render()   → system prompt with few-shot example
   ├── llm.chat_completion()     → raw JSON string from OpenAI
   └── parser.parse()
          ├── _strip_fences()    → remove markdown code fences
          ├── json.loads()       → parse to dict
          └── ProductIntelligence.model_validate()  → Pydantic validation
        │
        ▼
context.set("product_intelligence", {...})   ← written for downstream agents
        │
        ▼
AgentResponse(success=True, data={"product_intelligence": {...}})
```

---

## File Responsibilities

| File | Responsibility |
|---|---|
| `agent.py` | Orchestrates the extraction: builds prompt, calls LLM, parses result, writes Context |
| `schemas.py` | `ProductIntelligence` output model + `ContentUnderstandingRequest` API input model |
| `prompts.py` | Registers the system prompt template with the global `prompt_manager` |
| `examples.py` | One-shot example injected into the prompt to improve schema compliance |
| `parser.py` | Strips markdown fences, parses JSON, validates against `ProductIntelligence` |
| `__init__.py` | Registers `ContentUnderstandingAgent` with the global `registry` on import |

---

## Prompt Design

The system prompt enforces five hard constraints:
1. Return only valid JSON — no markdown, no prose
2. Never hallucinate — only extract what is explicitly stated
3. Leave unknown fields empty (`""` or `[]`)
4. Never generate marketing copy
5. `confidence_score` reflects extraction completeness (0.0–1.0)

A complete few-shot example is injected to demonstrate the exact expected schema.

---

## Parser

`parser.parse(raw)` is a three-step pipeline:

1. `_strip_fences()` — removes ` ```json ... ``` ` wrappers that some LLM responses include
2. `json.loads()` — raises `ExecutionError` on malformed JSON
3. `ProductIntelligence.model_validate()` — raises `ExecutionError` if the schema is violated

All errors are wrapped in `ExecutionError` so `BaseAgent.run()` catches them and returns a clean `AgentResponse(success=False)`.

---

## Context Integration

After successful extraction the agent writes:

```python
context.set("product_intelligence", product_intelligence.model_dump())
```

Every downstream agent reads from this key:

```python
product = context.get("product_intelligence")
product_name = product["product_name"]
```

No downstream agent calls the LLM again for product understanding — they consume the already-extracted structured data.

---

## LLM Service (`app/services/llm.py`)

- One `OpenAI` client instance reused for the process lifetime
- `temperature=0.0` for deterministic output
- `response_format={"type": "json_object"}` forces JSON mode
- Returns `""` (empty string) when `OPENAI_API_KEY` is missing — the agent converts this to an `ExecutionError` with a clear message
- All API exceptions are caught and logged; the empty string fallback prevents crashes

---

## Future Downstream Usage

The `AudienceStrategyAgent` (Phase 4) will read:

```python
product = context.get("product_intelligence")
# Use product["target_problem"], product["use_cases"], product["benefits"]
# to identify and profile the target audience.
```

No re-extraction needed. The Context object is the single source of truth for the entire pipeline run.
