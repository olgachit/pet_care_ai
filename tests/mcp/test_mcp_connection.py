import asyncio
from contextlib import asynccontextmanager
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

import src.mcp_client.petcare_mcp_client as mcp_client_module
from src.direct_agents.groq_agent import to_groq_schema
from src.tools.breed_tools import create_care_plan_tool


EXPECTED_TOOLS = {
    "search_pets_mcp",
    "get_breed_info_mcp",
    "search_pet_care_resources_mcp",
}


def make_fake_tools(names=None):
    """Create fake MCP tools with valid input schemas."""

    names = names or EXPECTED_TOOLS

    return [
        SimpleNamespace(
            name=name,
            description=f"Test description for {name}",
            input_schema={
                "type": "object",
                "properties": {
                    "query": {"type": "string"},
                },
                "required": ["query"],
            },
        )
        for name in names
    ]


def install_fake_sdk(monkeypatch, tools):
    """Replace the official SDK transport and client with test doubles."""

    fake_client = SimpleNamespace(
        list_tools=AsyncMock(
            return_value=SimpleNamespace(tools=tools)
        )
    )

    class FakeClientContext:
        def __init__(self, transport):
            self.transport = transport

        async def __aenter__(self):
            return fake_client

        async def __aexit__(self, exc_type, exc, tb):
            return False

    fake_transport = object()

    monkeypatch.setattr(
        mcp_client_module,
        "stdio_client",
        lambda *args, **kwargs: fake_transport,
    )

    monkeypatch.setattr(
        mcp_client_module,
        "Client",
        FakeClientContext,
    )

    return fake_client


def test_petcare_mcp_connection():
    """Integration test using the real official SDK v2 client."""

    project_root = mcp_client_module.PROJECT_ROOT
    (project_root / "src" / "mcp_logs").mkdir(
        parents=True,
        exist_ok=True,
    )

    async def main():
        async with mcp_client_module.petcare_mcp_session() as (
            client,
            tools,
        ):
            print("\nConnected to PetCare MCP server!")

            print("\nDiscovered tools:")
            for name, tool in tools.items():
                print(f"- {name}: {tool.description}")

            assert set(tools) == EXPECTED_TOOLS

            print("\nTesting Groq schema conversion:")

            for tool in [*tools.values(), create_care_plan_tool]:
                schema = to_groq_schema(tool)
                print(f"\n{tool.name}:")
                print(schema)

    asyncio.run(main())


def test_petcare_mcp_session_discovers_expected_tools(
    monkeypatch,
    tmp_path,
):
    server_path = tmp_path / "petcare_mcp_server.py"
    server_path.touch()

    monkeypatch.setattr(
        mcp_client_module,
        "SERVER_PATH",
        server_path,
    )

    fake_client = install_fake_sdk(
        monkeypatch,
        make_fake_tools(),
    )

    async def run():
        async with mcp_client_module.petcare_mcp_session() as (
            client,
            tools_by_name,
        ):
            assert client is fake_client
            assert set(tools_by_name) == EXPECTED_TOOLS

            for tool in tools_by_name.values():
                assert tool.args_schema is not None
                assert tool.description

    asyncio.run(run())

    fake_client.list_tools.assert_awaited_once_with()


def test_petcare_mcp_session_rejects_missing_server_file(
    monkeypatch,
    tmp_path,
):
    missing_path = tmp_path / "missing_server.py"

    monkeypatch.setattr(
        mcp_client_module,
        "SERVER_PATH",
        missing_path,
    )

    async def run():
        async with mcp_client_module.petcare_mcp_session():
            pass

    with pytest.raises(
        FileNotFoundError,
        match="PetCare MCP server not found",
    ):
        asyncio.run(run())


def test_petcare_mcp_session_rejects_missing_tools(
    monkeypatch,
    tmp_path,
):
    server_path = tmp_path / "petcare_mcp_server.py"
    server_path.touch()

    monkeypatch.setattr(
        mcp_client_module,
        "SERVER_PATH",
        server_path,
    )

    install_fake_sdk(
        monkeypatch,
        make_fake_tools([
            "search_pets_mcp",
            "get_breed_info_mcp",
        ]),
    )

    async def run():
        async with mcp_client_module.petcare_mcp_session():
            pass

    with pytest.raises(
        RuntimeError,
        match="Missing expected MCP tools",
    ):
        asyncio.run(run())


@pytest.mark.parametrize(
    "failure",
    [
        RuntimeError("client failed"),
        OSError("cannot start server"),
    ],
)
def test_petcare_mcp_session_propagates_connection_failures(
    monkeypatch,
    tmp_path,
    failure,
):
    server_path = tmp_path / "petcare_mcp_server.py"
    server_path.touch()

    monkeypatch.setattr(
        mcp_client_module,
        "SERVER_PATH",
        server_path,
    )

    def failing_transport(*args, **kwargs):
        raise failure

    monkeypatch.setattr(
        mcp_client_module,
        "stdio_client",
        failing_transport,
    )

    async def run():
        async with mcp_client_module.petcare_mcp_session():
            pass

    with pytest.raises(type(failure), match=str(failure)):
        asyncio.run(run())
