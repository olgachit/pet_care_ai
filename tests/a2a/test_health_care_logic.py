import json
from contextlib import asynccontextmanager
from unittest.mock import AsyncMock, patch

import pytest

from src.a2a.specialist_agents.health_care.logic import health_care_logic


@pytest.mark.asyncio
async def test_search_care_resources():
    arguments = {
        "query": "cat vaccination",
        "species": "cat",
        "topic": "health",
        "jurisdiction": "Finland",
    }

    expected = {"resources": ["Vaccination guidance"]}

    mock_tool = AsyncMock()
    mock_tool.ainvoke = AsyncMock(return_value=expected)

    @asynccontextmanager
    async def mock_session():
        yield None, {"search_pet_care_resources_mcp": mock_tool}

    with patch(
        "src.a2a.specialist_agents.health_care.logic.petcare_mcp_session",
        mock_session,
    ):
        result = await health_care_logic(
            json.dumps({
                "action": "search_care_resources",
                "arguments": arguments,
            })
        )

    assert json.loads(result) == expected
    mock_tool.ainvoke.assert_awaited_once_with(arguments)


@pytest.mark.asyncio
async def test_reject_empty_query():
    with pytest.raises(ValueError, match="non-empty query"):
        await health_care_logic(
            json.dumps({
                "action": "search_care_resources",
                "arguments": {"query": ""},
            })
        )

@pytest.mark.asyncio
async def test_reject_unsupported_topic():
    with pytest.raises(ValueError, match="Topic must be"):
        await health_care_logic(
            json.dumps({
                "action": "search_care_resources",
                "arguments": {
                    "query": "cat vaccination",
                    "species": "cat",
                    "topic": "vaccination",
                },
            })
        )
