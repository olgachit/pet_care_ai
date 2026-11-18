import asyncio
from pathlib import Path
from contextlib import asynccontextmanager
from types import SimpleNamespace
from unittest.mock import AsyncMock

from src.mcp_client.petcare_mcp_client import petcare_mcp_session
from src.agents.groq_agent import to_groq_schema
from src.tools.breed_tools import create_care_plan_tool
import pytest
import src.mcp_client.petcare_mcp_client as mcp_client_module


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


def test_petcare_mcp_session_discovers_expected_tools(monkeypatch):
    monkeypatch.setattr(
        mcp_client_module,
        "SERVER_PATH",
        SimpleNamespace(is_file=lambda: True),
    )

    tools = [
        SimpleNamespace(name=name)
        for name in (
            "search_pets_mcp",
            "get_breed_info_mcp",
            "search_pet_care_resources_mcp",
        )
    ]

    fake_adapter = SimpleNamespace(list_tools=AsyncMock(return_value=tools))

    @asynccontextmanager
    async def fake_mcp_adapter(_server_path):
        yield fake_adapter

    monkeypatch.setattr(mcp_client_module, "MCPAdapter", fake_mcp_adapter)

    async def run():
        async with petcare_mcp_session() as (adapter, tools_by_name):
            assert adapter is fake_adapter
            assert set(tools_by_name) == {
                "search_pets_mcp",
                "get_breed_info_mcp",
                "search_pet_care_resources_mcp",
            }

    asyncio.run(run())
    fake_adapter.list_tools.assert_awaited_once_with()


def test_petcare_mcp_session_rejects_missing_server_file(monkeypatch):
    monkeypatch.setattr(
        mcp_client_module,
        "SERVER_PATH",
        SimpleNamespace(is_file=lambda: False),
    )

    async def run():
        async with petcare_mcp_session():
            pass

    with pytest.raises(FileNotFoundError, match="PetCare MCP server not found"):
        asyncio.run(run())


def test_petcare_mcp_session_rejects_missing_tools(monkeypatch):
    monkeypatch.setattr(
        mcp_client_module,
        "SERVER_PATH",
        SimpleNamespace(is_file=lambda: True),
    )

    fake_adapter = SimpleNamespace(
        list_tools=AsyncMock(
            return_value=[
                SimpleNamespace(name="search_pets_mcp"),
                SimpleNamespace(name="get_breed_info_mcp"),
            ]
        )
    )

    @asynccontextmanager
    async def fake_mcp_adapter(_server_path):
        yield fake_adapter

    monkeypatch.setattr(mcp_client_module, "MCPAdapter", fake_mcp_adapter)

    async def run():
        async with petcare_mcp_session():
            pass

    with pytest.raises(RuntimeError, match="Missing expected MCP tools"):
        asyncio.run(run())


@pytest.mark.parametrize("failure", [RuntimeError("adapter failed"), OSError("cannot start server")])
def test_petcare_mcp_session_propagates_adapter_failures(monkeypatch, failure):
    monkeypatch.setattr(
        mcp_client_module,
        "SERVER_PATH",
        SimpleNamespace(is_file=lambda: True),
    )

    @asynccontextmanager
    async def failing_mcp_adapter(_server_path):
        raise failure
        yield

    monkeypatch.setattr(mcp_client_module, "MCPAdapter", failing_mcp_adapter)

    async def run():
        async with petcare_mcp_session():
            pass

    with pytest.raises(type(failure), match=str(failure)):
        asyncio.run(run())