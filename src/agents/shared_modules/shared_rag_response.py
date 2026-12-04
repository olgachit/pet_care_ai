"""Shared RAG response handling for Groq and Local Qwen agents."""

import json

from src.agents.request_context import compact_tool_result


RAG_TOOL_NAME = "search_pet_docs"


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
    """Parse the final RAG answer and resolve its selected source IDs."""
    try:
        parsed_response = json.loads(content.strip())

        answer = parsed_response.get("answer", "")
        selected_ids = parsed_response.get("sources", [])

        print("DEBUG selected source IDs:", selected_ids)
        
        if not isinstance(selected_ids, list):
            selected_ids = []

        sources = [
            source
            for source in rag_sources
            if source.get("source_id") in selected_ids
        ]

        return answer, sources

    except (json.JSONDecodeError, TypeError, AttributeError):
        # Preserve retrieved sources when the model returns plain text.
        return content.strip(), rag_sources
