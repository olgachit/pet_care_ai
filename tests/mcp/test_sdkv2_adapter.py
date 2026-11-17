import asyncio
import json
from pathlib import Path

from langchain.mcp import MCPAdapter

PROJECT_ROOT = Path(__file__).resolve().parents[2]

SERVER_PATH = PROJECT_ROOT / "src" / "mcp_server" / "petcare_mcp_server.py"

async def main():
    async with MCPAdapter(SERVER_PATH) as adapter:
        petcare_tools = await adapter.list_tools()

        print("=== LANGCHAIN MCP TOOLS ===")

        for tool in petcare_tools:
            print("\nTool name:", tool.name)
            print("Tool description:", tool.description)
            print("Arguments:", json.dumps(tool.args, indent=2, ensure_ascii=False))

        tool_map = {tool.name: tool for tool in petcare_tools}

        expected_tools = ["search_pets_mcp", "get_breed_info_mcp", "search_pet_care_resources_mcp",]

        missing_tools = [name for name in expected_tools if name not in tool_map]

        if missing_tools:
            raise RuntimeError(f"Missing MCP tools: {missing_tools}")

        print("\nAll three expected tools discovered!")

        # Test breed information
        print("\n=== Testing get_breed_info_mcp ===")
        result = await tool_map["get_breed_info_mcp"].ainvoke({
            "species": "dog",
            "name": "Golden Retriever",
        })
        print(json.dumps(result, indent=2, ensure_ascii=False, default=str))

        # Test breed search
        print("\n=== Testing search_pets_mcp ===")
        result = await tool_map["search_pets_mcp"].ainvoke({
            "species": "dog",
            "apartment_friendly": 4,
            "max_shedding": 3,
        })
        print(json.dumps(result, indent=2, ensure_ascii=False, default=str))

        # Test trusted resource search
        print("\n=== Testing search_pet_care_resources_mcp ===")
        result = await tool_map["search_pet_care_resources_mcp"].ainvoke({
            "query": "What vaccinations do puppies need?",
            "species": "dog",
            "topic": "health",
            "jurisdiction": "Finland",
        })
        print(json.dumps(result, indent=2, ensure_ascii=False, default=str))


if __name__ == "__main__":
    asyncio.run(main())
