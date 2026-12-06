"""Shared RAG response handling for Groq and Local Qwen agents."""

import json

from src.direct_agents.request_context import compact_tool_result
from src.direct_agents.shared_modules.shared_execution import execute_shared_tool

RAG_TOOL_NAME = "search_pet_docs"
EXTERNAL_RESOURCE_TOOL_NAME = "search_pet_care_resources_mcp"


def initialize_rag_trace(rag_mode):
    if rag_mode not in ("auto", "on", "off"):
        raise ValueError("rag_mode must be 'auto', 'on', or 'off'")
    return {
        "rag_mode": rag_mode,
        "retrieval_attempted": False,
        "retrieved_context_supplied": False,
        "retrievals": [],
    }


def should_prefetch(rag_mode, question):
    return rag_mode == "on" or (rag_mode == "auto" and requires_pet_docs(question))


def record_retrieval(trace, trigger, arguments, result):
    """Keep the original evidence for each retrieval, including unused sources."""
    status = result["status"]
    data = result.get("data")
    context = data.get("context", "") if isinstance(data, dict) else ""
    sources = extract_rag_sources(result)
    if status in ("ok", "success"):
        status = "success" if context else "empty"
    trace["retrieval_attempted"] = True
    trace["retrievals"].append({
        "trigger": trigger,
        "arguments": arguments,
        "status": status,
        "context": context,
        "sources": sources,
        "execution_time_ms": result["execution_time_ms"],
        "error": result.get("error"),
    })
    return context, sources


async def prefetch_pet_docs(trace, question, tool_registry, conversation_id):
    arguments = {"query": question}
    result = await execute_shared_tool(
        name=RAG_TOOL_NAME,
        arguments=arguments,
        tool_registry=tool_registry,
        conversation_id=conversation_id,
    )
    return record_retrieval(trace, "prefetch", arguments, result)


def mark_retrieved_context_supplied(trace):
    """Call when the accumulated messages are submitted for generation."""
    trace["retrieved_context_supplied"] = any(
        retrieval["context"] for retrieval in trace["retrievals"]
    )


def requires_pet_docs(question):
    """Check whether a question requires local PetCare knowledge-base evidence."""

    question = question.lower()

    required_topics = (
        # Legislation and animal welfare
        "legislation", "law", "legal requirement", "regulation",
        "animal welfare", "animal rights",

        # Nutrition
        "nutrition", "nutritional", "feeding", "food", "diet",

        # Vaccinations
        "vaccination", "vaccinations", "vaccine", "vaccines",

        # Travelling with pets
        "travel with", "travelling with", "traveling with",
        "taking my dog", "taking my cat",

        # Behaviour
        "behaviour", "behavior", "aggression", "anxiety",

        # Responsible ownership
        "responsible ownership", "pet ownership",

        # Finnish topic terms
        "lainsäädäntö", "eläinten hyvinvointi", "ravitsemus",
        "ruokinta", "rokotus", "rokotukset",
        "matkustaminen", "käyttäytyminen",
    )

    return any(topic in question for topic in required_topics)
    
def extract_rag_sources(tool_result):
    """Extract source metadata from a successful RAG tool result."""
    data = tool_result.get("data", {})

    if isinstance(data, dict):
        sources = data.get("sources", [])

        return sources if isinstance(sources, list) else []

    return []


def prepare_tool_result(tool_name, tool_result):
    """Preserve complete RAG evidence and compact other tool results."""
    if tool_name == RAG_TOOL_NAME:
        return tool_result

    return compact_tool_result(tool_result)


def parse_rag_response(content, rag_sources):
    """Extract the answer and only the RAG sources selected by the model."""
    try:
        cleaned_content = (
            content
            .replace("<think>", "")
            .replace("</think>", "")
            .strip()
        )

        # Extract the JSON object, even if text appears before or after it.
        start = cleaned_content.find("{")
        end = cleaned_content.rfind("}")

        if start == -1 or end == -1 or end < start:
            return cleaned_content, []

        json_content = cleaned_content[start:end + 1]
        parsed_response = json.loads(json_content)

        answer = parsed_response.get("answer", "")
        selected_ids = parsed_response.get("sources", [])

        if not isinstance(answer, str):
            answer = ""

        if not isinstance(selected_ids, list):
            selected_ids = []

        selected_ids = set(
            source_id for source_id in selected_ids
            if isinstance(source_id, str)
        )

        sources = [
            source for source in rag_sources
            if source.get("source_id") in selected_ids
        ]

        return answer, sources

    except (json.JSONDecodeError, TypeError, AttributeError):
        return content.strip(), []
