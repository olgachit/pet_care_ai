"""Integration tests for PetCare A2A specialist agents."""

import json
import pytest

from src.a2a.shared.client import discover, send

BREED_ADOPTION_URL = "http://127.0.0.1:8001/"
PET_BUDGET_URL = "http://127.0.0.1:8003/"


def test_breed_adoption_agent_discovery():
    card = discover(BREED_ADOPTION_URL)

    assert card["name"] == "PetCare Breed & Adoption Agent"
    assert card["version"] == "1.0.0"
    assert card["supportedInterfaces"][0]["protocolVersion"] == "1.0"


def test_pet_budget_agent_discovery():
    card = discover(PET_BUDGET_URL)

    assert card["name"] == "PetCare Budget Agent"
    assert card["version"] == "1.0.0"
    assert card["supportedInterfaces"][0]["protocolVersion"] == "1.0"


@pytest.mark.asyncio
async def test_breed_adoption_a2a_request():
    request = {
        "action": "get_breed_info",
        "arguments": {
            "species": "dog",
            "name": "Golden Retriever",
        },
    }

    result = await send(
        BREED_ADOPTION_URL,
        json.dumps(request),
    )

    assert result["state"] == "TASK_STATE_COMPLETED"

    breed_info = json.loads(result["text"])

    assert breed_info["name"] == "Golden Retriever"
    assert breed_info["species"] == "dog"


@pytest.mark.asyncio
async def test_pet_budget_a2a_request():
    request = {
        "action": "calculate_budget",
        "arguments": {
            "currency": "USD",
            "monthly_food": 60,
            "annual_vet": 240,
        },
    }

    result = await send(
        PET_BUDGET_URL,
        json.dumps(request),
    )

    assert result["state"] == "TASK_STATE_COMPLETED"

    budget = json.loads(result["text"])

    assert budget["currency"] == "USD"
    assert budget["monthly_total"] == 80.0
    assert budget["annual_total"] == 960.0