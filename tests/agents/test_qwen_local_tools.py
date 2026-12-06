import importlib
import sys
import asyncio
from types import SimpleNamespace
from unittest.mock import Mock
from contextlib import asynccontextmanager
import pytest


@pytest.fixture(scope="module")
def local_agent_module():
    fake_qwen = SimpleNamespace(
        MODEL_ID="fake-qwen",
        get_qwen_resources=Mock(),
    )

    sys.modules.pop("src.direct_agents.qwen", None)
    sys.modules["src.direct_agents.qwen"] = fake_qwen

    try:
        module = importlib.import_module("src.direct_agents.qwen_local_agent")
        yield module
    finally:
        sys.modules.pop("src.direct_agents.qwen_local_agent", None)
        sys.modules.pop("src.direct_agents.qwen", None)


def test_parse_local_calls_accepts_valid_xml(local_agent_module):
    output = '<tool_call><function=search_pets_mcp><parameter=species> "dog" </parameter></function></tool_call>'

    calls, error = local_agent_module.parse_local_calls(output)

    assert error is None
    assert calls == [{"name": "search_pets_mcp", "arguments": {"species": "dog"}}]


@pytest.mark.parametrize(
    "output",
    [
        "<tool_call>bad</tool_call>",
        "<tool_call><function=search_pets_mcp></function></tool_call>trailing",
    ],
)
def test_parse_local_calls_rejects_malformed_output(local_agent_module, output):
    calls, error = local_agent_module.parse_local_calls(output)

    assert calls == []
    assert error in {
        "malformed_tool_call",
        "unexpected_text_after_tool_call",
        "malformed_parameters",
        None,
    }


def test_execute_local_call_uses_shared_execution(local_agent_module, monkeypatch):
    execution = {
        "status": "success",
        "data": {"result": "ok"},
        "execution_time_ms": 12,
    }
    execute = Mock()

    async def fake_execute_shared_tool(**kwargs):
        execute(**kwargs)
        return execution

    monkeypatch.setattr(
        local_agent_module,
        "execute_shared_tool",
        fake_execute_shared_tool,
    )

    registry = {"test_tool": object()}

    result = asyncio.run(
        local_agent_module.execute_local_call(
            "test_tool",
            {"species": "dog"},
            registry,
            conversation_id=23,
        )
    )

    assert result["status"] == "ok"
    assert result["name"] == "test_tool"
    assert result["data"] == {"result": "ok"}
    assert result["execution_time_ms"] == 12

    execute.assert_called_once_with(
        name="test_tool",
        arguments={"species": "dog"},
        tool_registry=registry,
        conversation_id=23,
        validate_schema=True,
        error_max_length=300,
    )


def test_run_local_agent_stops_on_repeated_call(local_agent_module, monkeypatch):
    call = (
        '<tool_call><function=test_tool>'
        '<parameter=species>"dog"</parameter>'
        '</function></tool_call>'
    )

    @asynccontextmanager
    async def fake_mcp_session():
        yield object(), []

    async def fake_execute_local_call(*args, **kwargs):
        return {"status": "ok", "execution_time_ms": 1}

    monkeypatch.setattr(
        local_agent_module,
        "petcare_mcp_session",
        fake_mcp_session,
    )
    monkeypatch.setattr(
        local_agent_module,
        "build_tool_registry",
        lambda mcp_tools: ({"test_tool": object()}, []),
    )
    monkeypatch.setattr(
        local_agent_module,
        "build_messages",
        lambda *args, **kwargs: [],
    )
    monkeypatch.setattr(
        local_agent_module,
        "generate_local",
        Mock(return_value=call),
    )
    monkeypatch.setattr(
        local_agent_module,
        "execute_local_call",
        fake_execute_local_call,
    )

    trace = local_agent_module.run_local_agent(
        "Find a dog",
        verbose=False,
    )

    assert trace["status"] == "repeated_call"
    assert trace["tool_call_count"] == 1
