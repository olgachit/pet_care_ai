"""Deterministic logic for the Breed & Adoption A2A specialist."""

import json

from src.mcp_client.petcare_mcp_client import petcare_mcp_session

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

                result = await mcp_tools["get_breed_info_mcp"].ainvoke(
                    arguments
                )

            else:
                raise ValueError(
                    f"Unsupported action: {action}"
                )

        return json.dumps(result, ensure_ascii=False, default=str)

    except Exception as error:
        return json.dumps({
            "error": str(error)
        }, ensure_ascii=False)
