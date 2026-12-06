import json
from contextlib import asynccontextmanager
from copy import deepcopy
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock

import pytest

from src.direct_agents import groq_agent
from src.direct_agents.shared_modules import shared_tools
from src.direct_agents.shared_modules.shared_config import EVALUATION_SYSTEM_PROMPT, SYSTEM_PROMPT
from src.direct_agents.shared_modules.shared_rag_response import (
    EXTERNAL_RESOURCE_TOOL_NAME,
    RAG_TOOL_NAME,
)
from tests.agents.test_qwen_local_tools import local_agent_module


CONTEXT = "Retrieved evidence. " * 100
SOURCES = [
    {"source_id": "rag_source_1", "title": "First", "page": 2, "distance": 0.41},
    {"source_id": "rag_source_2", "title": "Second", "section": "3", "distance": 0.85},
]
GROUNDED_ANSWER = json.dumps({"answer": "Grounded.", "sources": ["rag_source_2"]})


@pytest.fixture(params=["groq", "qwen"])
def agent(request, monkeypatch):
    module = groq_agent if request.param == "groq" else request.getfixturevalue("local_agent_module")
    rag_tool = SimpleNamespace(
        name=RAG_TOOL_NAME,
        description="Local search",
        args_schema=shared_tools.search_pet_docs.args_schema,
        invoke=Mock(return_value={"context": CONTEXT, "sources": SOURCES}),
    )
    external_tool = SimpleNamespace(
        name=EXTERNAL_RESOURCE_TOOL_NAME,
        description="External search",
        args_schema=rag_tool.args_schema,
        ainvoke=AsyncMock(),
    )
    monkeypatch.setattr(shared_tools, "LOCAL_TOOLS", [
        shared_tools.create_care_plan_tool, rag_tool,
    ])

    @asynccontextmanager
    async def session():
        yield None, {external_tool.name: external_tool}

    monkeypatch.setattr(module, "petcare_mcp_session", session)

    def run(question, *outputs, **options):
        requests = []
        remaining_outputs = iter(outputs)

        def generate(messages, schemas):
            requests.append((deepcopy(messages), {
                schema["function"]["name"] for schema in schemas
            }))
            return next(remaining_outputs)

        if module is groq_agent:
            def groq_turn(client, args, on_text):
                output = generate(args["messages"], args.get("tools", []))
                if isinstance(output, dict):
                    call = SimpleNamespace(id="call", function=SimpleNamespace(
                        name=output["name"], arguments=json.dumps(output["arguments"]),
                    ))
                    return "", [call], {}, "tool_calls", 0
                return output, [], {}, "stop", 0

            monkeypatch.setattr(module, "_request_turn", groq_turn)
            trace = module.run_groq_agent(None, "mock-model", question, verbose=False, **options)
        else:
            def local_turn(messages, schemas):
                output = generate(messages, schemas)
                if isinstance(output, dict):
                    params = "".join(
                        f"<parameter={key}>{json.dumps(value)}</parameter>"
                        for key, value in output["arguments"].items()
                    )
                    return (
                        f'<tool_call><function={output["name"]}>{params}'
                        "</function></tool_call>"
                    )
                return output

            monkeypatch.setattr(module, "generate_local", local_turn)
            trace = module.run_local_agent(question, verbose=False, **options)
        return trace, requests

    return SimpleNamespace(run=run, rag=rag_tool.invoke, external=external_tool.ainvoke)


def assert_retrieval(trace, trigger, arguments):
    assert trace["retrieval_attempted"] is True
    assert trace["retrieved_context_supplied"] is True
    retrieval, = trace["retrievals"]
    assert retrieval["trigger"] == trigger
    assert retrieval["arguments"] == arguments
    assert retrieval["status"] == "success"
    assert retrieval["context"] == CONTEXT
    assert retrieval["sources"] == SOURCES
    assert retrieval["execution_time_ms"] >= 0
    assert trace["sources"] == [SOURCES[1]]
    assert trace["answer"] == "Grounded."
    assert trace["status"] in {"final_answer", "complete"}
    assert trace["elapsed_seconds"] >= 0


def test_default_preserves_topic_prefetch_and_available_tools(agent):
    trace, requests = agent.run("Hello", "Hello.")
    messages, schemas = requests[0]
    assert messages[0]["content"] == SYSTEM_PROMPT
    assert {RAG_TOOL_NAME, EXTERNAL_RESOURCE_TOOL_NAME} <= schemas
    assert trace["rag_mode"] == "auto"
    assert trace["retrieval_attempted"] is False
    assert trace["answer"] == "Hello."
    agent.rag.assert_not_called()

    question = "What vaccinations do dogs need?"
    trace, requests = agent.run(question, GROUNDED_ANSWER)
    agent.rag.assert_called_once_with({"query": question})
    assert RAG_TOOL_NAME not in requests[0][1]
    assert EXTERNAL_RESOURCE_TOOL_NAME in requests[0][1]
    assert_retrieval(trace, "prefetch", {"query": question})


def test_on_forces_prefetch_and_supplies_grounding(agent):
    question = "What can I do with a new puppy?"
    trace, requests = agent.run(question, GROUNDED_ANSWER, rag_mode="on")
    agent.rag.assert_called_once_with({"query": question})
    messages, schemas = requests[0]
    assert messages[0]["content"] == EVALUATION_SYSTEM_PROMPT
    assert "MUST call search_pet_docs" not in messages[0]["content"]
    assert messages[-2]["content"].endswith(CONTEXT)
    assert "Do not invent unsupported claims" in messages[-2]["content"]
    assert RAG_TOOL_NAME not in schemas
    assert EXTERNAL_RESOURCE_TOOL_NAME not in schemas
    assert trace["rag_mode"] == "on"
    assert_retrieval(trace, "prefetch", {"query": question})


def test_off_blocks_prefetch_and_hallucinated_rag_call(agent):
    trace, requests = agent.run(
        "What vaccinations do dogs need?",
        {"name": RAG_TOOL_NAME, "arguments": {"query": "dogs"}},
        "Ask a veterinarian.",
        rag_mode="off",
    )
    messages, schemas = requests[0]
    assert messages[0]["content"] == EVALUATION_SYSTEM_PROMPT
    assert RAG_TOOL_NAME not in schemas
    assert trace["turns"][0]["results"][0]["status"] == "unknown_tool"
    agent.rag.assert_not_called()
    assert trace["rag_mode"] == "off"
    assert trace["retrieval_attempted"] is False
    assert trace["retrieved_context_supplied"] is False
    assert trace["retrievals"] == trace["sources"] == []
    assert trace["answer"] == "Ask a veterinarian."


@pytest.mark.parametrize("rag_mode", ["on", "off"])
def test_controlled_modes_block_hallucinated_external_search(agent, rag_mode):
    trace, requests = agent.run(
        "What can I do with a new puppy?",
        {"name": EXTERNAL_RESOURCE_TOOL_NAME, "arguments": {"query": "puppies"}},
        "Done.",
        rag_mode=rag_mode,
    )
    assert EXTERNAL_RESOURCE_TOOL_NAME not in requests[0][1]
    assert trace["turns"][0]["results"][0]["status"] == "unknown_tool"
    agent.external.assert_not_awaited()


def test_model_initiated_retrieval_records_complete_evidence(agent):
    arguments = {"query": "puppy care", "multi_document": True}
    trace, requests = agent.run(
        "What can I do with a new puppy?",
        {"name": RAG_TOOL_NAME, "arguments": arguments},
        GROUNDED_ANSWER,
    )
    agent.rag.assert_called_once_with(arguments)
    assert RAG_TOOL_NAME in requests[0][1]
    assert json.loads(requests[1][0][-1]["content"])["data"]["context"] == CONTEXT
    assert_retrieval(trace, "model", arguments)


def test_empty_retrieval_allows_an_answer_without_grounding(agent):
    agent.rag.return_value = {"context": "", "sources": []}
    trace, requests = agent.run("Hello", "Hello.", rag_mode="on")
    assert trace["retrieval_attempted"] is True
    assert trace["retrieved_context_supplied"] is False
    retrieval, = trace["retrievals"]
    assert retrieval["status"] == "empty"
    assert retrieval["context"] == ""
    assert retrieval["sources"] == trace["sources"] == []
    assert requests[0][0][-1] == {"role": "user", "content": "Hello"}
    assert RAG_TOOL_NAME not in requests[0][1]
    assert trace["answer"] == "Hello."


def test_retrieval_error_continues_without_grounding(agent):
    question = "What does the knowledge base say about puppy care?"
    fallback = "I can't verify that from the available evidence."
    agent.rag.side_effect = ConnectionError("Vector database unavailable")

    trace, requests = agent.run(question, fallback, rag_mode="on")

    agent.rag.assert_called_once_with({"query": question})
    retrieval, = trace["retrievals"]
    assert retrieval["trigger"] == "prefetch"
    assert retrieval["status"] == "tool_error"
    assert "Vector database unavailable" in retrieval["error"]
    assert trace["retrieval_attempted"] is True
    assert trace["retrieved_context_supplied"] is False
    assert retrieval["context"] == ""
    assert retrieval["sources"] == trace["sources"] == []
    (messages, schemas), = requests
    assert messages[-1] == {"role": "user", "content": question}
    assert RAG_TOOL_NAME not in schemas
    assert trace["answer"] == fallback
    assert trace["status"] in {"final_answer", "complete"}


def test_rejects_invalid_mode(agent):
    with pytest.raises(ValueError, match="rag_mode"):
        agent.run("Hello", rag_mode="invalid")
    agent.rag.assert_not_called()
