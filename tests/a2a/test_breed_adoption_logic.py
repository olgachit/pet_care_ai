import json
from contextlib import asynccontextmanager
from unittest.mock import AsyncMock, patch

import pytest

from src.a2a.specialist_agents.breed_adoption.logic import breed_adoption_logic


@pytest.mark.asyncio
async def test_search_pets_calls_correct_mcp_tool():
    arguments = {
        "species": "dog",
        "apartment_friendly": 4,
        "max_shedding": 2,
    }

    mock_tool = AsyncMock()
    mock_tool.ainvoke = AsyncMock(
        return_value={"matches": ["Golden Retriever"]}
    )

    @asynccontextmanager
    async def mock_session():
        yield None, {"search_pets_mcp": mock_tool}

    with patch(
        "src.a2a.specialist_agents.breed_adoption.logic.petcare_mcp_session",
        mock_session,
    ):
        result = await breed_adoption_logic(
            json.dumps({
                "action": "search_pets",
                "arguments": arguments,
            })
        )

    assert json.loads(result) == {"matches": ["Golden Retriever"]}
    mock_tool.ainvoke.assert_awaited_once_with(arguments)


@pytest.mark.asyncio
async def test_get_breed_info_calls_correct_mcp_tool():
    arguments = {
        "species": "dog",
        "name": "Golden Retriever",
    }

    mock_tool = AsyncMock()
    mock_tool.ainvoke = AsyncMock(
        return_value={"name": "Golden Retriever", "species": "dog"}
    )

    @asynccontextmanager
    async def mock_session():
        yield None, {"get_breed_info_mcp": mock_tool}

    with patch(
        "src.a2a.specialist_agents.breed_adoption.logic.petcare_mcp_session",
        mock_session,
    ):
        result = await breed_adoption_logic(
            json.dumps({
                "action": "get_breed_info",
                "arguments": arguments,
            })
        )

    assert json.loads(result)["name"] == "Golden Retriever"
    mock_tool.ainvoke.assert_awaited_once_with(arguments)