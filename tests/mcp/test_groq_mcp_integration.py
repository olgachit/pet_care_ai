from types import SimpleNamespace
from unittest.mock import MagicMock

from src.agents.groq_agent import run_groq_agent


def test_groq_agent_connects_to_mcp_without_real_api_call():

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
    }
