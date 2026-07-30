"""
Comprehensive tests for the Phase 2 Agent Framework.
Covers: BaseAgent lifecycle, Registry, Executor, Context, PromptManager,
        models, validation, and exception handling.
"""
import pytest
from typing import Any

from app.agents.base import BaseAgent
from app.agents.context import Context
from app.agents.exceptions import (
    AgentError,
    ExecutionError,
    PromptError,
    RegistryError,
    ValidationError,
)
from app.agents.executor import AgentExecutor
from app.agents.models import AgentRequest, AgentResponse
from app.agents.prompt_manager import PromptManager
from app.agents.registry import AgentRegistry


# ---------------------------------------------------------------------------
# Helpers — minimal concrete agents used across tests
# ---------------------------------------------------------------------------

class EchoAgent(BaseAgent):
    name = "echo"

    def execute(self, request: AgentRequest, context: Context) -> dict[str, Any]:
        return {"echo": request.user_input}


class FailingAgent(BaseAgent):
    name = "failing"

    def execute(self, request: AgentRequest, context: Context) -> dict[str, Any]:
        raise ExecutionError("intentional failure", agent_name=self.name)


class PreprocessAgent(BaseAgent):
    name = "preprocess"

    def preprocess(self, request: AgentRequest, context: Context) -> AgentRequest:
        context.set("preprocessed", True)
        return request

    def execute(self, request: AgentRequest, context: Context) -> dict[str, Any]:
        return {"was_preprocessed": context.get("preprocessed", False)}


class PostprocessAgent(BaseAgent):
    name = "postprocess"

    def execute(self, request: AgentRequest, context: Context) -> dict[str, Any]:
        return {"raw": "value"}

    def postprocess(self, data: dict[str, Any], context: Context) -> dict[str, Any]:
        data["postprocessed"] = True
        return data


class CustomValidationAgent(BaseAgent):
    name = "custom_validation"

    def validate_input(self, request: AgentRequest) -> None:
        if "forbidden" in request.user_input:
            raise ValidationError("Input contains forbidden word.", agent_name=self.name)

    def execute(self, request: AgentRequest, context: Context) -> dict[str, Any]:
        return {"ok": True}


class UnexpectedErrorAgent(BaseAgent):
    name = "unexpected_error"

    def execute(self, request: AgentRequest, context: Context) -> dict[str, Any]:
        raise RuntimeError("something totally unexpected")


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def fresh_registry():
    return AgentRegistry()


@pytest.fixture
def populated_registry(fresh_registry):
    fresh_registry.register(EchoAgent)
    fresh_registry.register(FailingAgent)
    return fresh_registry


@pytest.fixture
def executor_with_registry(populated_registry):
    return AgentExecutor(registry=populated_registry)


@pytest.fixture
def prompt_mgr():
    return PromptManager()


# ---------------------------------------------------------------------------
# Context tests
# ---------------------------------------------------------------------------

class TestContext:
    def test_set_and_get(self):
        ctx = Context()
        ctx.set("key", "value")
        assert ctx.get("key") == "value"

    def test_get_default(self):
        ctx = Context()
        assert ctx.get("missing", "default") == "default"

    def test_update(self):
        ctx = Context()
        ctx.update({"a": 1, "b": 2})
        assert ctx.get("a") == 1
        assert ctx.get("b") == 2

    def test_copy_is_independent(self):
        ctx = Context({"x": 10})
        copy = ctx.copy()
        copy.set("x", 99)
        assert ctx.get("x") == 10  # original unchanged

    def test_initial_data(self):
        ctx = Context({"hello": "world"})
        assert ctx.get("hello") == "world"

    def test_contains(self):
        ctx = Context({"present": True})
        assert "present" in ctx
        assert "absent" not in ctx

    def test_to_dict(self):
        ctx = Context({"a": 1})
        d = ctx.to_dict()
        assert d == {"a": 1}
        d["a"] = 99
        assert ctx.get("a") == 1  # to_dict returns a copy

    def test_repr(self):
        ctx = Context({"k": "v"})
        assert "Context" in repr(ctx)


# ---------------------------------------------------------------------------
# AgentRequest / AgentResponse model tests
# ---------------------------------------------------------------------------

class TestModels:
    def test_request_defaults(self):
        req = AgentRequest(agent_name="echo", user_input="hello")
        assert req.request_id  # auto-generated UUID
        assert req.context == {}
        assert req.metadata == {}

    def test_request_custom_id(self):
        req = AgentRequest(request_id="my-id", agent_name="echo", user_input="hi")
        assert req.request_id == "my-id"

    def test_response_fields(self):
        resp = AgentResponse(
            request_id="r1",
            agent_name="echo",
            success=True,
            execution_time=0.05,
            data={"result": "ok"},
        )
        assert resp.error is None
        assert resp.data == {"result": "ok"}

    def test_two_requests_have_unique_ids(self):
        r1 = AgentRequest(agent_name="echo", user_input="a")
        r2 = AgentRequest(agent_name="echo", user_input="b")
        assert r1.request_id != r2.request_id


# ---------------------------------------------------------------------------
# BaseAgent lifecycle tests
# ---------------------------------------------------------------------------

class TestBaseAgent:
    def test_execute_returns_data(self):
        agent = EchoAgent()
        req = AgentRequest(agent_name="echo", user_input="hello")
        resp = agent.run(req)
        assert resp.success is True
        assert resp.data == {"echo": "hello"}

    def test_execution_time_is_positive(self):
        agent = EchoAgent()
        req = AgentRequest(agent_name="echo", user_input="hi")
        resp = agent.run(req)
        assert resp.execution_time >= 0

    def test_preprocess_runs_before_execute(self):
        agent = PreprocessAgent()
        req = AgentRequest(agent_name="preprocess", user_input="test")
        resp = agent.run(req)
        assert resp.data["was_preprocessed"] is True

    def test_postprocess_runs_after_execute(self):
        agent = PostprocessAgent()
        req = AgentRequest(agent_name="postprocess", user_input="test")
        resp = agent.run(req)
        assert resp.data["postprocessed"] is True
        assert resp.data["raw"] == "value"

    def test_empty_input_fails_validation(self):
        agent = EchoAgent()
        req = AgentRequest(agent_name="echo", user_input="   ")
        resp = agent.run(req)
        assert resp.success is False
        assert "empty" in resp.error.lower()

    def test_custom_validation_blocks_forbidden_word(self):
        agent = CustomValidationAgent()
        req = AgentRequest(agent_name="custom_validation", user_input="this is forbidden text")
        resp = agent.run(req)
        assert resp.success is False
        assert "forbidden" in resp.error.lower()

    def test_custom_validation_passes_clean_input(self):
        agent = CustomValidationAgent()
        req = AgentRequest(agent_name="custom_validation", user_input="clean input")
        resp = agent.run(req)
        assert resp.success is True

    def test_execution_error_returns_failed_response(self):
        agent = FailingAgent()
        req = AgentRequest(agent_name="failing", user_input="trigger")
        resp = agent.run(req)
        assert resp.success is False
        assert "intentional failure" in resp.error

    def test_unexpected_exception_returns_failed_response(self):
        agent = UnexpectedErrorAgent()
        req = AgentRequest(agent_name="unexpected_error", user_input="boom")
        resp = agent.run(req)
        assert resp.success is False
        assert "Unexpected error" in resp.error

    def test_run_never_raises(self):
        agent = FailingAgent()
        req = AgentRequest(agent_name="failing", user_input="crash")
        try:
            agent.run(req)
        except Exception:
            pytest.fail("run() must never raise an exception")

    def test_context_is_passed_through(self):
        agent = PreprocessAgent()
        ctx = Context({"initial": "data"})
        req = AgentRequest(agent_name="preprocess", user_input="test")
        agent.run(req, context=ctx)
        assert ctx.get("preprocessed") is True

    def test_missing_name_raises_on_instantiation(self):
        class NoNameAgent(BaseAgent):
            name = ""
            def execute(self, request, context):
                return {}

        with pytest.raises(AgentError):
            NoNameAgent()

    def test_response_request_id_matches(self):
        agent = EchoAgent()
        req = AgentRequest(request_id="fixed-id", agent_name="echo", user_input="hi")
        resp = agent.run(req)
        assert resp.request_id == "fixed-id"

    def test_response_agent_name_matches(self):
        agent = EchoAgent()
        req = AgentRequest(agent_name="echo", user_input="hi")
        resp = agent.run(req)
        assert resp.agent_name == "echo"


# ---------------------------------------------------------------------------
# AgentRegistry tests
# ---------------------------------------------------------------------------

class TestAgentRegistry:
    def test_register_and_retrieve(self, fresh_registry):
        fresh_registry.register(EchoAgent)
        cls = fresh_registry.get("echo")
        assert cls is EchoAgent

    def test_duplicate_registration_raises(self, fresh_registry):
        fresh_registry.register(EchoAgent)
        with pytest.raises(RegistryError, match="already registered"):
            fresh_registry.register(EchoAgent)

    def test_get_unknown_agent_raises(self, fresh_registry):
        with pytest.raises(RegistryError, match="not registered"):
            fresh_registry.get("ghost")

    def test_list_agents(self, fresh_registry):
        fresh_registry.register(EchoAgent)
        fresh_registry.register(FailingAgent)
        names = fresh_registry.list_agents()
        assert "echo" in names
        assert "failing" in names

    def test_is_registered_true(self, fresh_registry):
        fresh_registry.register(EchoAgent)
        assert fresh_registry.is_registered("echo") is True

    def test_is_registered_false(self, fresh_registry):
        assert fresh_registry.is_registered("ghost") is False

    def test_register_agent_without_name_raises(self, fresh_registry):
        class NoName(BaseAgent):
            name = ""
            def execute(self, req, ctx): return {}

        with pytest.raises((RegistryError, AgentError)):
            fresh_registry.register(NoName)


# ---------------------------------------------------------------------------
# AgentExecutor tests
# ---------------------------------------------------------------------------

class TestAgentExecutor:
    def test_successful_execution(self, executor_with_registry):
        req = AgentRequest(agent_name="echo", user_input="hello executor")
        resp = executor_with_registry.run(req)
        assert resp.success is True
        assert resp.data["echo"] == "hello executor"

    def test_unknown_agent_returns_failed_response(self, executor_with_registry):
        req = AgentRequest(agent_name="nonexistent", user_input="hi")
        resp = executor_with_registry.run(req)
        assert resp.success is False
        assert "not registered" in resp.error

    def test_failing_agent_returns_failed_response(self, executor_with_registry):
        req = AgentRequest(agent_name="failing", user_input="trigger")
        resp = executor_with_registry.run(req)
        assert resp.success is False

    def test_executor_passes_context(self, executor_with_registry):
        ctx = Context({"injected": True})
        req = AgentRequest(agent_name="echo", user_input="ctx test")
        resp = executor_with_registry.run(req, context=ctx)
        assert resp.success is True

    def test_executor_merges_extra_into_context(self, executor_with_registry, populated_registry):
        # Register an agent that reads from context
        class ContextReaderAgent(BaseAgent):
            name = "ctx_reader"
            def execute(self, request, context):
                return {"value": context.get("injected_extra")}

        populated_registry.register(ContextReaderAgent)

        req = AgentRequest(agent_name="ctx_reader", user_input="read")
        resp = executor_with_registry.run(req, extra={"injected_extra": "found_it"})
        assert resp.data["value"] == "found_it"

    def test_execution_time_recorded(self, executor_with_registry):
        req = AgentRequest(agent_name="echo", user_input="timing")
        resp = executor_with_registry.run(req)
        assert resp.execution_time >= 0

    def test_executor_never_raises(self, executor_with_registry):
        req = AgentRequest(agent_name="failing", user_input="crash")
        try:
            executor_with_registry.run(req)
        except Exception:
            pytest.fail("executor.run() must never raise")


# ---------------------------------------------------------------------------
# PromptManager tests
# ---------------------------------------------------------------------------

class TestPromptManager:
    def test_register_and_get(self, prompt_mgr):
        prompt_mgr.register("greet", "Hello, $name!")
        assert prompt_mgr.get("greet") == "Hello, $name!"

    def test_render_substitutes_variables(self, prompt_mgr):
        prompt_mgr.register("greet", "Hello, $name!")
        result = prompt_mgr.render("greet", name="World")
        assert result == "Hello, World!"

    def test_render_multiple_variables(self, prompt_mgr):
        prompt_mgr.register("intro", "I am $agent and I do $task.")
        result = prompt_mgr.render("intro", agent="CopywriterAgent", task="writing")
        assert result == "I am CopywriterAgent and I do writing."

    def test_get_missing_prompt_raises(self, prompt_mgr):
        with pytest.raises(PromptError, match="not found"):
            prompt_mgr.get("nonexistent")

    def test_render_missing_prompt_raises(self, prompt_mgr):
        with pytest.raises(PromptError):
            prompt_mgr.render("nonexistent", key="val")

    def test_render_missing_variable_raises(self, prompt_mgr):
        prompt_mgr.register("tmpl", "Hello $name, your code is $code.")
        with pytest.raises(PromptError, match="Failed to render"):
            prompt_mgr.render("tmpl", name="Alice")  # missing $code

    def test_list_prompts(self, prompt_mgr):
        prompt_mgr.register("p1", "template one")
        prompt_mgr.register("p2", "template two")
        names = prompt_mgr.list_prompts()
        assert "p1" in names
        assert "p2" in names

    def test_overwrite_prompt(self, prompt_mgr):
        prompt_mgr.register("tmpl", "original")
        prompt_mgr.register("tmpl", "updated")
        assert prompt_mgr.get("tmpl") == "updated"


# ---------------------------------------------------------------------------
# Exception hierarchy tests
# ---------------------------------------------------------------------------

class TestExceptions:
    def test_validation_error_is_agent_error(self):
        exc = ValidationError("bad input", agent_name="test")
        assert isinstance(exc, AgentError)
        assert exc.agent_name == "test"

    def test_execution_error_is_agent_error(self):
        exc = ExecutionError("failed", agent_name="test")
        assert isinstance(exc, AgentError)

    def test_prompt_error_is_agent_error(self):
        exc = PromptError("missing template")
        assert isinstance(exc, AgentError)

    def test_registry_error_is_agent_error(self):
        exc = RegistryError("not found")
        assert isinstance(exc, AgentError)

    def test_agent_error_message(self):
        exc = AgentError("something went wrong")
        assert str(exc) == "something went wrong"

    def test_agent_name_defaults_to_none(self):
        exc = AgentError("oops")
        assert exc.agent_name is None
