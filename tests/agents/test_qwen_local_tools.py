import importlib
import sys
from types import SimpleNamespace
from unittest.mock import Mock

import pytest


@pytest.fixture(scope="module")
def local_tools_module():
    fake_qwen = SimpleNamespace(
        MODEL_ID="fake-qwen",
        model=object(),
        processor=object(),
        tokenizer=object(),
    )
    fake_tools = []
    sys.modules.pop("src.agents.qwen_local_tools", None)
    sys.modules["src.agents.qwen"] = fake_qwen
    try:
        module = importlib.import_module("src.agents.qwen_local_tools")
        yield module
    finally:
        sys.modules.pop("src.agents.qwen_local_tools", None)
        sys.modules.pop("src.agents.qwen", None)


def test_parse_local_calls_accepts_valid_xml(local_tools_module):
    output = '<tool_call><function=search_pets_mcp><parameter=species> "dog" </parameter></function></tool_call>'

    calls, error = local_tools_module.parse_local_calls(output)

    assert error is None
    assert calls == [{"name": "search_pets_mcp", "arguments": {"species": "dog"}}]


@pytest.mark.parametrize(
    "output",
    [
        "<tool_call>bad</tool_call>",
        "<tool_call><function=search_pets_mcp></function></tool_call>trailing",
    ],
)
def test_parse_local_calls_rejects_malformed_output(local_tools_module, output):
    calls, error = local_tools_module.parse_local_calls(output)

    assert calls == []
    assert error in {"malformed_tool_call", "unexpected_text_after_tool_call", None}


def test_execute_local_call_rejects_unknown_and_invalid_arguments(local_tools_module, monkeypatch):
    args_schema = SimpleNamespace(
        model_validate=lambda arguments: (_ for _ in ()).throw(
            Exception("invalid arguments")
        ),
    )
    tool = SimpleNamespace(name="test_tool", args_schema=args_schema, invoke=Mock())
    monkeypatch.setitem(local_tools_module.LOCAL_REGISTRY, "test_tool", tool)

    unknown = local_tools_module.execute_local_call("unknown_tool", {})
    invalid = local_tools_module.execute_local_call("test_tool", None)

    assert unknown["status"] == "unknown_tool"
    assert invalid["status"] == "invalid_arguments"
    assert "execution_time_ms" in unknown


def test_execute_local_call_invokes_registered_tool_and_logs(local_tools_module, monkeypatch):
    args_schema = SimpleNamespace(
        model_validate=lambda arguments: SimpleNamespace(model_dump=lambda: arguments),
    )
    tool = SimpleNamespace(
        name="test_tool",
        args_schema=args_schema,
        invoke=Mock(return_value={"status": "ok"}),
    )
    monkeypatch.setitem(local_tools_module.LOCAL_REGISTRY, "test_tool", tool)
    save = Mock()
    monkeypatch.setattr(local_tools_module, "save_tool_execution", save)

    result = local_tools_module.execute_local_call(
        "test_tool", {"species": "dog"}, conversation_id=23,
    )

    assert result["status"] == "ok"
    tool.invoke.assert_called_once_with({"species": "dog"})
    save.assert_called_once()


def test_run_local_agent_stops_on_repeated_call(local_tools_module, monkeypatch):
    call = '<tool_call><function=test_tool><parameter=species>"dog"</parameter></function></tool_call>'
    monkeypatch.setattr(local_tools_module, "generate_local", Mock(return_value=call))
    monkeypatch.setattr(
        local_tools_module,
        "execute_local_call",
        Mock(return_value={"status": "ok", "execution_time_ms": 1}),
    )

    trace = local_tools_module.run_local_agent("Find a dog", verbose=False)

    assert trace["status"] == "repeated_call"
    assert trace["tool_call_count"] == 1
