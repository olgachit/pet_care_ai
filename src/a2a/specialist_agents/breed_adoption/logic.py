"""Deterministic logic for the Breed & Adoption A2A specialist."""

import json

from src.mcp_client.petcare_mcp_client import petcare_mcp_session


def prepare_breed_search_result(result: dict) -> dict:
    """Reduce breed search results before returning them through A2A."""

    if not isinstance(result, dict):
        return result

    breeds = result.get("breeds", [])

    if not isinstance(breeds, list):
        return result

    # Keep up to five candidates for each species.
    selected = []
    species_counts = {}

    for breed in breeds:
        species = breed.get("species", "unknown")
        species_counts[species] = species_counts.get(species, 0) + 1

        if species_counts[species] <= 5:
            selected.append(breed)

    result["breeds"] = selected
    result["candidate_limit_per_species"] = 5
    result["candidate_list_limited"] = len(selected) < len(breeds)

    return result

async def breed_adoption_logic(query: str) -> str:
    """Execute a Breed & Adoption request using existing MCP tools."""

    try:
        request = json.loads(query)

        if not isinstance(request, dict):
            raise ValueError("Request must be a JSON object.")

        action = request.get("action")
        arguments = request.get("arguments", {})

        if not isinstance(arguments, dict):
            raise ValueError("Arguments must be a JSON object.")

        async with petcare_mcp_session() as (_, mcp_tools):

            if action == "search_pets":
                allowed_arguments = {
                    "species",
                    "hypoallergenic",
                    "apartment_friendly",
                    "max_weight_kg",
                    "max_shedding",
                    "energy_level",
                    "temperament",
                }

                unknown = set(arguments) - allowed_arguments

                if unknown:
                    raise ValueError(
                        f"Unsupported search arguments: {sorted(unknown)}"
                    )

                result = await mcp_tools["search_pets_mcp"].ainvoke(
                    arguments
                )

            elif action == "get_breed_info":
                allowed_arguments = {"species", "name"}

                unknown = set(arguments) - allowed_arguments

                if unknown:
                    raise ValueError(f"Unsupported breed information arguments: {sorted(unknown)}")

                if not arguments.get("species") or not arguments.get("name"):
                    raise ValueError("Both species and name are required." )

                result = await mcp_tools["get_breed_info_mcp"].ainvoke(arguments)

                result = prepare_breed_search_result(result)

            else:
                raise ValueError(
                    f"Unsupported action: {action}"
                )

        return json.dumps(result, ensure_ascii=False, default=str)

    except Exception as error:
        return json.dumps({
            "error": str(error)
        }, ensure_ascii=False)
