"""Shared tool registration for Groq and Local Qwen agents."""

from src.tools.breed_tools import create_care_plan_tool

# Approved local application tools
LOCAL_TOOLS = [create_care_plan_tool]

def build_shared_tool_registry(mcp_tools):
    """Combine dynamically discovered MCP tools with approved local tools."""

    all_tools = [*mcp_tools.values(), *LOCAL_TOOLS]

    tool_registry = {
        item.name: item
        for item in all_tools
    }

    return all_tools, tool_registry