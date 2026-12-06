from contextlib import asynccontextmanager
from types import SimpleNamespace
from unittest.mock import MagicMock, Mock, patch

import pytest

from src.direct_agents.groq_agent import run_groq_agent


@pytest.mark.parametrize("failure", [
    FileNotFoundError("MCP server not found"),
    ConnectionError("MCP transport disconnected"),
])
def test_groq_agent_reports_mcp_startup_failure_without_generating(monkeypatch, failure):
    @asynccontextmanager
    async def unavailable_session():
        raise failure
        yield

    monkeypatch.setattr("src.direct_agents.groq_agent.petcare_mcp_session", unavailable_session)
    client = Mock()
    result = run_groq_agent(
        client=client,
        model_id="mock-model",
        question="What size and temperament does a Bolognese have?",
        verbose=False,
    )

    assert result["status"] == "api_error"
    assert str(failure) in result["error"]
    assert result["answer"] == "The AI service couldn't complete the response. Please try again."
    assert result["tool_call_count"] == 0
    assert result["sources"] == []
    client.chat.completions.create.assert_not_called()


def test_groq_agent_connects_to_mcp_without_real_api_call():
    fake_tools = {
        name: SimpleNamespace(
            name=name,
            description="Test MCP tool",
            args_schema={"type": "object", "properties": {}},
        )
        for name in (
            "search_pets_mcp",
            "get_breed_info_mcp",
            "search_pet_care_resources_mcp",
            "search_pet_docs",
        )
    }

    @asynccontextmanager
    async def fake_session():
        yield Mock(), fake_tools

    session_patcher = patch(
        "src.direct_agents.groq_agent.petcare_mcp_session",
        fake_session,
    )
    session_patcher.start()

    try:
        # Arrange: create a fake Groq response.
        mock_client = MagicMock()

        mock_client.chat.completions.create.return_value = SimpleNamespace(
            choices=[
                SimpleNamespace(
                    message=SimpleNamespace(
                        content="This is a mocked PetCare AI response.",
                        tool_calls=None,
                    ),
                    finish_reason="stop",
                )
            ],
            usage=None,
        )

        # Act: run the actual synchronous agent entry point.
        result = run_groq_agent(
            client=mock_client,
            model_id="mock-model",
            question="Hello!",
            verbose=False,
        )

        # Assert: the agent completed successfully.
        assert result["status"] == "final_answer"
        assert result["answer"] == "This is a mocked PetCare AI response."
        assert result["tool_call_count"] == 0

        # Confirm the fake Groq client was called exactly once.
        mock_client.chat.completions.create.assert_called_once()

        # Confirm the MCP tools were supplied to Groq.
        request_args = mock_client.chat.completions.create.call_args.kwargs
        tool_names = {
            item["function"]["name"]
            for item in request_args["tools"]
        }

        assert tool_names == {
            "search_pets_mcp",
            "get_breed_info_mcp",
            "search_pet_care_resources_mcp",
            "create_care_plan_tool",
            "search_pet_docs",
        }
    finally:
        session_patcher.stop()
