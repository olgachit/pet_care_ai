"""Shared tool registration for Groq and Local Qwen agents."""

from src.tools.breed_tools import create_care_plan_tool
from src.rag.retrieval.rag_tools import search_pet_docs

# Approved local application tools
LOCAL_TOOLS = [create_care_plan_tool, search_pet_docs]

def build_shared_tool_registry(mcp_tools):
    """Combine dynamically discovered MCP tools with approved local tools."""

    all_tools = [*mcp_tools.values(), *LOCAL_TOOLS]

    tool_registry = {
        item.name: item
        for item in all_tools
    }

    return all_tools, tool_registry


def remove_tools(tool_registry, tool_schemas, *names):
    """Remove tools from execution and model discovery together."""
    for name in names:
        tool_registry.pop(name, None)
    return [
        schema for schema in tool_schemas
        if schema["function"]["name"] not in names
    ]
