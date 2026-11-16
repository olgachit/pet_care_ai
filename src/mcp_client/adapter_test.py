import asyncio
import json
from pathlib import Path

from langchain.mcp import MCPAdapter

PROJECT_ROOT = Path(__file__).resolve().parents[2]

SERVER_PATH = PROJECT_ROOT / "src" / "mcp_server" / "server.py"

async def main():
    async with MCPAdapter(SERVER_PATH) as adapter:
        petcare_tools = await adapter.list_tools()

        print("=== LANGCHAIN MCP TOOLS ===")

        for tool in petcare_tools:
            print("\nTool name:", tool.name)
            print("Tool description:", tool.description)
            print("Arguments:", json.dumps(tool.args, indent=2, ensure_ascii=False))

        breed_info_tool = next(
            tool for tool in petcare_tools
            if tool.name == "get_breed_info"
            )

        print("\n=== TESTING LANGCHAIN TOOL INVOCATION ===")

        result = await breed_info_tool.ainvoke({
            "species": "dog",
            "name": "Golden Retriever"
        })

        print("\nTool result:", result)


if __name__ == "__main__":
    asyncio.run(main())
