from contextlib import asynccontextmanager
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from src.direct_agents.groq_agent import run_groq_agent


def test_groq_agent_executes_mcp_tool_and_returns_final_answer():

    mock_client = MagicMock()

    # First Groq response: request an MCP tool.
    tool_call = SimpleNamespace(
        id="call_123",
        type="function",
        function=SimpleNamespace(
            name="get_breed_info_mcp",
            arguments='{"species": "dog", "name": "Golden Retriever"}',
        ),
    )

    tool_response = SimpleNamespace(
        choices=[
            SimpleNamespace(
                message=SimpleNamespace(
                    content=None,
                    tool_calls=[tool_call],
                ),
                finish_reason="tool_calls",
            )
        ],
        usage=None,
    )

    # Second Groq response: final answer.
    final_response = SimpleNamespace(
        choices=[
            SimpleNamespace(
                message=SimpleNamespace(
                    content="Golden Retrievers are friendly and intelligent dogs.",
                    tool_calls=None,
                ),
                finish_reason="stop",
            )
        ],
        usage=None,
    )

    mock_client.chat.completions.create.side_effect = [
        tool_response,
        final_response,
    ]

    mock_breed_result = {
        "status": "success",
        "breed": "Golden Retriever",
        "species": "dog",
    }

    # Create a fake MCP tool with an asynchronous ainvoke method.
    async def fake_get_breed_info(arguments):
        assert arguments == {
            "species": "dog",
            "name": "Golden Retriever",
        }
        return mock_breed_result

    def make_fake_tool(name, description, invoke_function):
        return SimpleNamespace(
            name=name,
            description=description,
            args_schema={
                "type": "object",
                "properties": {},
            },
            ainvoke=invoke_function,
        )

    fake_tools = {
        "search_pets_mcp": make_fake_tool(
            "search_pets_mcp",
            "Search pet breeds.",
            fake_get_breed_info,
        ),
        "get_breed_info_mcp": make_fake_tool(
            "get_breed_info_mcp",
            "Get breed information.",
            fake_get_breed_info,
        ),
        "search_pet_care_resources_mcp": make_fake_tool(
            "search_pet_care_resources_mcp",
            "Search pet-care resources.",
            fake_get_breed_info,
        ),
    }

    # Simulate the MCP session lifecycle.
    @asynccontextmanager
    async def fake_session():
        yield None, fake_tools

    with patch(
        "src.direct_agents.groq_agent.petcare_mcp_session",
        fake_session,
    ):

        result = run_groq_agent(
            client=mock_client,
            model_id="mock-model",
            question="Tell me about Golden Retrievers.",
            verbose=False,
        )

    assert result["status"] == "final_answer", result
    assert result["answer"] == (
        "Golden Retrievers are friendly and intelligent dogs."
    )
    assert result["tool_call_count"] == 1

    assert mock_client.chat.completions.create.call_count == 2
