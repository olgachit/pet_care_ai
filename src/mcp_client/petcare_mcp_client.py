from contextlib import asynccontextmanager
from pathlib import Path

from langchain.mcp import MCPAdapter


PROJECT_ROOT = Path(__file__).resolve().parents[2]

SERVER_PATH = PROJECT_ROOT / "src" / "mcp_server" / "petcare_mcp_server.py"

EXPECTED_TOOLS = {"search_pets_mcp", "get_breed_info_mcp", "search_pet_care_resources_mcp"}

@asynccontextmanager
async def petcare_mcp_session():
    """Open the PetCare MCP server and expose its discovered tools."""

    if not SERVER_PATH.is_file():
        raise FileNotFoundError(f"PetCare MCP server not found: {SERVER_PATH}")

    async with MCPAdapter(SERVER_PATH) as adapter:
        tools = await adapter.list_tools()

        tools_by_name = {tool.name: tool for tool in tools}

        missing_tools = EXPECTED_TOOLS - set(tools_by_name)

        if missing_tools:
            raise RuntimeError(f"Missing expected MCP tools: {sorted(missing_tools)}")

        yield adapter, tools_by_name