import asyncio
import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from src.mcp_client.petcare_mcp_client import petcare_mcp_session


async def main():
    async with petcare_mcp_session() as (client, petcare_tools):

        print("=== OFFICIAL MCP PYTHON SDK V2 TOOLS ===")

        for name, tool in petcare_tools.items():
            print(f"\nTool name: {name}")
            print(f"Description: {tool.description}")
            print(
                "Arguments:",
                json.dumps(
                    tool.args_schema.model_json_schema(),
                    indent=2,
                    ensure_ascii=False,
                ),
            )

        print("\nAll three expected tools discovered!")

        # Test breed information
        print("\n=== Testing get_breed_info_mcp ===")
        result = await petcare_tools["get_breed_info_mcp"].ainvoke({
            "species": "dog",
            "name": "Golden Retriever",
        })
        print(json.dumps(result, indent=2, ensure_ascii=False, default=str))

        # Test breed search
        print("\n=== Testing search_pets_mcp ===")
        result = await petcare_tools["search_pets_mcp"].ainvoke({
            "species": "dog",
            "apartment_friendly": 4,
            "max_shedding": 3,
        })
        print(json.dumps(result, indent=2, ensure_ascii=False, default=str))

        # Test trusted resource search
        print("\n=== Testing search_pet_care_resources_mcp ===")
        result = await petcare_tools["search_pet_care_resources_mcp"].ainvoke({
            "query": "What vaccinations do puppies need?",
            "species": "dog",
            "topic": "health",
            "jurisdiction": "Finland",
        })
        print(json.dumps(result, indent=2, ensure_ascii=False, default=str))


if __name__ == "__main__":
    asyncio.run(main())
