from unittest.mock import Mock, patch

from src.mcp_server import petcare_mcp_server as server


def test_mcp_server_metadata():
    assert server.mcp.name == "petcare-ai-mcp-server"
    assert server.mcp.title == "PetCare AI MCP Server"
    assert server.mcp.version == "1.0.0"


def test_search_pets_mcp_delegates_to_langchain_tool(monkeypatch):
    invoke = Mock(return_value={"status": "ok"})
    monkeypatch.setattr(server, "search_pets_tool", Mock(invoke=invoke))
    result = server.search_pets_mcp(species="dog", max_shedding=2)

    assert result == {"status": "ok"}
    invoke.assert_called_once()
    assert invoke.call_args.args[0]["species"] == "dog"
    assert invoke.call_args.args[0]["max_shedding"] == 2


def test_get_breed_info_mcp_delegates(monkeypatch):
    invoke = Mock(return_value={"status": "success"})
    monkeypatch.setattr(server, "get_breed_info_tool", Mock(invoke=invoke))
    result = server.get_breed_info_mcp("dog", "Beagle")

    assert result["status"] == "success"
    invoke.assert_called_once_with({"species": "dog", "name": "Beagle"})


def test_resource_search_mcp_delegates(monkeypatch):
    invoke = Mock(return_value={"status": "success"})
    monkeypatch.setattr(server, "search_pet_care_resources", Mock(invoke=invoke))
    result = server.search_pet_care_resources_mcp(
        "vaccination", "dog", "health", "Finland",
    )

    assert result["status"] == "success"
    invoke.assert_called_once()
