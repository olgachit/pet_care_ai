"""Deterministic logic for the Travel & Regulations A2A specialist."""

import json

from src.mcp_client.petcare_mcp_client import petcare_mcp_session

async def travel_regulations_logic(query: str) -> str:
    """Search trusted pet-travel and regulatory resources."""

    request = json.loads(query)

    if not isinstance(request, dict):
        raise ValueError("Request must be a JSON object.")

    if request.get("action") != "search_travel_requirements":
        raise ValueError("Unsupported action.")

    arguments = request.get("arguments", {})

    if not isinstance(arguments, dict):
        raise ValueError("Arguments must be a JSON object.")

    allowed_arguments = {
        "query",
        "species",
        "jurisdiction",
    }

    unknown = set(arguments) - allowed_arguments

    if unknown:
        raise ValueError(f"Unsupported arguments: {sorted(unknown)}")

    search_query = arguments.get("query")

    if not isinstance(search_query, str) or not search_query.strip():
        raise ValueError("A non-empty query is required.")

    species = arguments.get("species", "both")
    jurisdiction = arguments.get("jurisdiction", "Finland")

    if not isinstance(species, str) or species not in {"dog", "cat", "both"}:
        raise ValueError("Species must be dog, cat, or both.")

    if not isinstance(jurisdiction, str) or not jurisdiction.strip():
        raise ValueError("Jurisdiction must be a non-empty string.")

    mcp_arguments = {
        "query": search_query.strip(),
        "species": species,
        "topic": "legal",
        "jurisdiction": jurisdiction.strip(),
    }

    async with petcare_mcp_session() as (_, mcp_tools):
        result = await mcp_tools["search_pet_care_resources_mcp"].ainvoke(mcp_arguments)

    # Keep the response compact for the Concierge.
    result["results"] = result.get("results", [])[:3]

    for item in result["results"]:
        item["summary"] = item.get("summary", "")[:350]

    return json.dumps(result, ensure_ascii=False, default=str)