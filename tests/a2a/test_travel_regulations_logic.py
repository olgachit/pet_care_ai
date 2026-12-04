import json
from contextlib import asynccontextmanager
from unittest.mock import AsyncMock, patch

import pytest

from src.a2a.specialist_agents.travel_regulations.logic import travel_regulations_logic

@pytest.mark.asyncio
async def test_search_travel_requirements():
    arguments = {
        "query": "dog travel requirements",
        "species": "dog",
        "jurisdiction": "Finland",
    }

    expected = {"resources": ["Finnish pet travel requirements"]}

    mock_tool = AsyncMock()
    mock_tool.ainvoke = AsyncMock(return_value=expected)

    @asynccontextmanager
    async def mock_session():
        yield None, {"search_pet_care_resources_mcp": mock_tool}

    with patch(
        "src.a2a.specialist_agents.travel_regulations.logic.petcare_mcp_session",
        mock_session,
    ):
        result = await travel_regulations_logic(
            json.dumps({
                "action": "search_travel_requirements",
                "arguments": arguments,
            })
        )

    assert json.loads(result) == expected

    mock_tool.ainvoke.assert_awaited_once_with({
        "query": "dog travel requirements",
        "species": "dog",
        "topic": "legal",
        "jurisdiction": "Finland",
    })

@pytest.mark.asyncio
async def test_reject_empty_query():
    with pytest.raises(ValueError, match="non-empty query"):
        await travel_regulations_logic(
            json.dumps({
                "action": "search_travel_requirements",
                "arguments": {"query": ""},
            })
        )


@pytest.mark.asyncio
async def test_reject_unsupported_species():
    with pytest.raises(ValueError, match="Species must be"):
        await travel_regulations_logic(
            json.dumps({
                "action": "search_travel_requirements",
                "arguments": {
                    "query": "pet travel requirements",
                    "species": "rabbit",
                },
            })
        )