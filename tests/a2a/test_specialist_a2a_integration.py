"""Integration tests for PetCare A2A specialist agents."""

import json
import pytest

from src.a2a.shared.client import discover, send

BREED_ADOPTION_URL = "http://127.0.0.1:8001/"
HEALTH_CARE_URL = "http://127.0.0.1:8002/"
PET_BUDGET_URL = "http://127.0.0.1:8003/"
TRAVEL_REGULATIONS_URL = "http://127.0.0.1:8004/"

def test_breed_adoption_agent_discovery():
    card = discover(BREED_ADOPTION_URL)

    assert card["name"] == "PetCare Breed & Adoption Agent"
    assert card["version"] == "1.0.0"
    assert card["supportedInterfaces"][0]["protocolVersion"] == "1.0"

def test_health_care_agent_discovery():
    card = discover(HEALTH_CARE_URL)

    assert card["name"] == "PetCare Health & Care Agent"
    assert card["version"] == "1.0.0"
    assert card["supportedInterfaces"][0]["protocolVersion"] == "1.0"

def test_pet_budget_agent_discovery():
    card = discover(PET_BUDGET_URL)

    assert card["name"] == "PetCare Budget Agent"
    assert card["version"] == "1.0.0"
    assert card["supportedInterfaces"][0]["protocolVersion"] == "1.0"

def test_travel_regulations_agent_discovery():
    card = discover(TRAVEL_REGULATIONS_URL)

    assert card["name"] == "PetCare Travel & Regulations Agent"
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
async def test_health_care_a2a_request():
    request = {
        "action": "search_care_resources",
        "arguments": {
            "query": "cat vaccination recommendations",
            "species": "cat",
            "topic": "health",
            "jurisdiction": "Finland",
        },
    }

    result = await send(HEALTH_CARE_URL, json.dumps(request))

    assert result["state"] == "TASK_STATE_COMPLETED"

    resources = json.loads(result["text"])

    assert resources["status"] == "success"
    assert resources["result_count"] > 0
    assert any(
        "cat" in item["title"].lower()
        or "feline" in item["summary"].lower()
        for item in resources["results"]
    )


@pytest.mark.asyncio
async def test_pet_budget_a2a_request():
    request = {
        "action": "calculate_budget",
        "arguments": {
            "currency": "USD",
            "monthly_food": 60,
            "monthly_supplies": 0,
            "monthly_insurance": 0,
            "annual_vet": 240,
            "annual_grooming": 0,
            "annual_other": 0,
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

@pytest.mark.asyncio
async def test_travel_regulations_a2a_request():
    request = {
        "action": "search_travel_requirements",
        "arguments": {
            "query": "dog travel requirements",
            "species": "dog",
            "jurisdiction": "Finland",
        },
    }

    result = await send(
        TRAVEL_REGULATIONS_URL,
        json.dumps(request),
    )

    assert result["state"] == "TASK_STATE_COMPLETED"

    resources = json.loads(result["text"])

    assert resources["status"] == "success"
    assert resources["result_count"] > 0