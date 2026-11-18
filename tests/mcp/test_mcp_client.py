import sys
import asyncio
import json
from pathlib import Path
from mcp import Client, StdioServerParameters


PROJECT_DIR = Path(__file__).resolve().parents[2]

SERVER_PATH = PROJECT_DIR / "src" / "mcp_server" / "petcare_mcp_server.py"

PETCARE_SERVER = StdioServerParameters(
    command=sys.executable,
    args=[str(SERVER_PATH)]
)

async def main():
    async with Client(PETCARE_SERVER) as client:
        print("Server:", repr(client.server_info))

        if client.server_info:
            print("Name:", client.server_info.name)
            print("Version:", client.server_info.version)
            print("Title:", getattr(client.server_info, "title", None))
        else:
            print("Server information is not available.")

        tools_result = await client.list_tools()

        print("\n=== Available Tools ===")

        for tool in tools_result.tools:
            print("\nTool name:", tool.name)
            print("Tool description:", tool.description)
            print("Input schema:", json.dumps(tool.input_schema, indent=2, ensure_ascii=False))


        print("\n=== Testing get_breed_info_mcp ===")
        result = await client.call_tool(
            "get_breed_info_mcp",
            arguments={
                "species": "dog",
                "name": "Golden Retriever"
            }
        )
        print("\nTool result:", result)


        print("\n=== Testing search_pets_mcp ===")
        result = await client.call_tool(
            "search_pets_mcp",
            arguments={
                "species": "dog",
                "apartment_friendly": 4,
                "max_shedding": 3
            }
        )
        print("\nTool result:", result)

        print("\n=== Testing search_pet_care_resources_mcp ===")
        result = await client.call_tool(
            "search_pet_care_resources_mcp",
            arguments={
                "query": "What vaccinations do puppies need?",
                "species": "dog",
                "topic": "health",
                "jurisdiction": "Finland"
            }
        )
        print("\nTool result:", result)


if __name__ == "__main__":
    asyncio.run(main())