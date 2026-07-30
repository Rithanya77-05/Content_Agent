# Agent Framework

The core execution framework for all AI agents in the Autonomous Content Studio.

---

## Framework Architecture

```
agents/
├── base.py           # Abstract BaseAgent — lifecycle contract
├── registry.py       # AgentRegistry — catalog of all agent classes
├── executor.py       # AgentExecutor — resolves + runs agents by name
├── context.py        # Context — shared state passed between agents
├── prompt_manager.py # PromptManager — template storage and rendering
├── models.py         # AgentRequest / AgentResponse Pydantic models
├── exceptions.py     # Typed exception hierarchy
└── __init__.py       # Public API surface
```

---

## Execution Lifecycle

Every agent run follows this sequence inside `BaseAgent.run()`:

```
AgentRequest
     │
     ▼
1. validate_input()   ← reject bad input early
     │
     ▼
2. preprocess()       ← normalize / enrich request
     │
     ▼
3. execute()          ← core agent logic (abstract, must implement)
     │
     ▼
4. postprocess()      ← format raw output
     │
     ▼
AgentResponse
```

If any step raises, `handle_error()` is called and a failed `AgentResponse` is returned.
`run()` never raises — the caller always receives a response.

---

## Context Flow

`Context` is a typed dictionary passed through every lifecycle step.

```python
ctx = Context({"product_name": "Acme Widget"})
ctx.set("audience", "developers")
ctx.get("product_name")   # "Acme Widget"
ctx.update({"tone": "professional"})
snapshot = ctx.copy()     # isolated copy for branching pipelines
```

In a multi-agent pipeline, the orchestrator passes the same `Context` instance
to each agent in sequence. Each agent reads what it needs and writes its output
back into the context for the next agent.

---

## Prompt Management

Register templates once (e.g., at app startup):

```python
from app.agents import prompt_manager

prompt_manager.register("summarize", "Summarize the following: $content")
```

Render inside an agent:

```python
prompt = prompt_manager.render("summarize", content=request.user_input)
```

`$variable` placeholders use Python's `string.Template` — no eval, no injection risk.

---

## How Future Agents Inherit BaseAgent

Minimum required implementation:

```python
from app.agents import BaseAgent, AgentRequest, Context

class CopywriterAgent(BaseAgent):
    name = "copywriter"

    def execute(self, request: AgentRequest, context: Context) -> dict:
        # call LLM, process result, return dict
        return {"copy": "Your amazing product copy here."}
```

Optional overrides (all have safe defaults):

```python
def validate_input(self, request, context): ...   # custom validation rules
def preprocess(self, request, context): ...        # enrich request
def postprocess(self, data, context): ...          # format output
def handle_error(self, exc, request): ...          # custom error recovery
```

---

## How Agents Are Registered

```python
from app.agents import registry
from app.agents.copywriter import CopywriterAgent

registry.register(CopywriterAgent)
```

Then executed by name:

```python
from app.agents import executor, AgentRequest

request = AgentRequest(agent_name="copywriter", user_input="New product launch")
response = executor.run(request)
```

---

## Exception Hierarchy

```
AgentError          ← base
├── ValidationError ← bad input
├── ExecutionError  ← agent logic failed
├── PromptError     ← missing/broken template
└── RegistryError   ← unknown or duplicate agent
```
