import json
import os
from unittest.mock import AsyncMock
from urllib.error import URLError

import pytest
from langchain_core.language_models.fake_chat_models import FakeMessagesListChatModel
from langchain_core.messages import AIMessage, ToolMessage
from langchain_core.outputs import ChatGeneration, ChatResult

from src.a2a.deep_agents import a2a_execution
from src.a2a.shared.config import AGENT_PORTS, HOST


class ScriptedConciergeModel(FakeMessagesListChatModel):
    def bind_tools(self, tools, **kwargs):
        return self

    def _generate(self, messages, stop=None, run_manager=None, **kwargs):
        tool_messages = {
            msg.tool_call_id: msg for msg in messages if isinstance(msg, ToolMessage)
        }
        if not tool_messages:
            return super()._generate(messages, stop, run_manager, **kwargs)

        breed = json.loads(tool_messages["breed"].content)
        breed_name = json.loads(breed["text"])["name"]
        budget = tool_messages["budget"]
        if budget.status == "error":
            content = f"{breed_name}. The budget specialist was unavailable."
        else:
            payload = json.loads(json.loads(budget.content)["text"])
            content = f"{breed_name}. Annual budget: {payload['annual_total']} EUR."
        return ChatResult(generations=[ChatGeneration(message=AIMessage(content=content))])


@pytest.mark.asyncio
@pytest.mark.parametrize("budget_error", [
    None,
    ConnectionError("Budget specialist connection refused"),
    URLError(ConnectionRefusedError("Budget specialist connection refused")),
], ids=["success", "transport-failure", "discovery-failure"])
async def test_concierge_combines_specialist_results(monkeypatch, budget_error):
    if not os.getenv("GROQ_API_KEY"):
        monkeypatch.setenv("GROQ_API_KEY", "test-key")
    from src.a2a.deep_agents import concierge

    breed_args = {"species": "cat", "name": "Siamese"}
    budget_args = {
        "monthly_food": 40,
        "monthly_supplies": 0,
        "monthly_insurance": 0,
        "annual_vet": 0,
        "annual_grooming": 0,
        "annual_other": 0,
        "currency": "EUR",
    }
    model = ScriptedConciergeModel(responses=[AIMessage(content="", tool_calls=[
        {"name": "get_breed_info", "args": breed_args, "id": "breed"},
        {"name": "consult_pet_budget_agent", "args": budget_args, "id": "budget"},
    ])])
    monkeypatch.setattr(concierge, "create_deep_agent_model", lambda _: model)
    monkeypatch.setattr(concierge, "register_concierge_profiles", lambda: None)

    async def specialist_reply(url, request):
        action = json.loads(request)["action"]
        if action == "get_breed_info":
            payload = {"name": "Siamese"}
        else:
            assert action == "calculate_budget"
            if budget_error is not None:
                raise budget_error
            payload = {"annual_total": 480}
        return {"state": "TASK_STATE_COMPLETED", "text": json.dumps(payload)}

    send = AsyncMock(side_effect=specialist_reply)
    monkeypatch.setattr(a2a_execution, "send", send)
    graph = concierge.create_petcare_concierge()

    result = await graph.ainvoke({"messages": [
        {"role": "user", "content": "Look up Siamese and annualize 40 EUR monthly for food, with all other costs zero."},
    ]})

    calls = {url: json.loads(request) for (url, request), _ in send.await_args_list}
    breed_url = f"http://{HOST}:{AGENT_PORTS['breed_adoption']}/"
    budget_url = f"http://{HOST}:{AGENT_PORTS['pet_budget']}/"
    assert send.await_count == 2
    assert set(calls) == {breed_url, budget_url}
    assert calls[breed_url] == {"action": "get_breed_info", "arguments": breed_args}
    assert calls[budget_url] == {"action": "calculate_budget", "arguments": budget_args}
    tool_messages = {
        msg.tool_call_id: msg for msg in result["messages"] if isinstance(msg, ToolMessage)
    }
    assert set(tool_messages) == {"breed", "budget"}
    assert tool_messages["breed"].status == "success"
    answer = result["messages"][-1].content
    if budget_error is not None:
        assert tool_messages["budget"].status == "error"
        assert "connection refused" in tool_messages["budget"].content.lower()
        assert answer == "Siamese. The budget specialist was unavailable."
    else:
        assert tool_messages["budget"].status == "success"
        assert answer == "Siamese. Annual budget: 480 EUR."
