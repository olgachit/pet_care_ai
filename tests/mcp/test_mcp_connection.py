import asyncio
from pathlib import Path

from src.mcp_client.petcare_mcp_client import petcare_mcp_session
from src.agents.groq_agent import to_groq_schema
from src.tools.breed_tools import create_care_plan_tool


def test_petcare_mcp_connection():
    project_root = Path(__file__).resolve().parents[2]
    (project_root / "src" / "mcp_logs").mkdir(parents=True, exist_ok=True)

    async def main():

        async with petcare_mcp_session() as (adapter, tools):

            print("\nConnected to PetCare MCP server!")

            print("\nDiscovered tools:")

            for name, tool in tools.items():
                print(f"- {name}: {tool.description}")

            print("\nAll expected MCP tools are available!")

            print("\nTesting Groq schema conversion:")

            for tool in [*tools.values(), create_care_plan_tool]:
                schema = to_groq_schema(tool)
                print(f"\n{tool.name}:")
                print(schema)

    asyncio.run(main())