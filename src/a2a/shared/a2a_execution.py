"""A2A execution bridge for PetCare Deep Agents."""

import json

from langchain_core.tools import StructuredTool, ToolException

from src.a2a.shared.client import send
from src.a2a.shared.config import HOST, AGENT_PORTS


def build_a2a_execution_tools():
    """Create callable bridges to the four A2A specialist agents."""

    async def search_pets(
        species: str = "both",
        hypoallergenic: bool = False,
        apartment_friendly: int | None = None,
        max_weight_kg: float | None = None,
        max_shedding: int | None = None,
        energy_level: int | None = None,
        temperament: str | None = None,
    ) -> dict:
        """Search for suitable dog or cat breeds."""
        if hypoallergenic is None:
            hypoallergenic = False

        if not isinstance(hypoallergenic, bool):
            raise ValueError("hypoallergenic must be true or false.")

        arguments = {
            "species": species,
            "hypoallergenic": hypoallergenic,
            "apartment_friendly": apartment_friendly,
            "max_weight_kg": max_weight_kg,
            "max_shedding": max_shedding,
            "energy_level": energy_level,
            "temperament": temperament,
        }

        return await _consult_specialist(
            "breed_adoption",
            "search_pets",
            arguments,
        )


    async def get_breed_info(species: str, name: str) -> dict:
        """Retrieve detailed information about a specific breed."""

        return await _consult_specialist(
            "breed_adoption",
            "get_breed_info",
            {
                "species": species,
                "name": name,
            },
        )

    async def consult_health_care_agent(
        query: str,
        species: str = "both",
        topic: str = "general",
        jurisdiction: str = "Finland",
    ) -> dict:
        """Search trusted pet health and care resources."""

        arguments = {
            "query": query,
            "species": species,
            "topic": topic,
            "jurisdiction": jurisdiction,
        }

        return await _consult_specialist(
            "health_care",
            "search_care_resources",
            arguments,
        )

    async def consult_pet_budget_agent(
        monthly_food: float | None = None,
        monthly_supplies: float | None = None,
        monthly_insurance: float | None = None,
        annual_vet: float | None = None,
        annual_grooming: float | None = None,
        annual_other: float | None = None,
        currency: str = "EUR",
    ) -> dict:
        """Calculate pet ownership costs.

        All amounts must use the same currency.
        """

        arguments = {
            "monthly_food": monthly_food,
            "monthly_supplies": monthly_supplies,
            "monthly_insurance": monthly_insurance,
            "annual_vet": annual_vet,
            "annual_grooming": annual_grooming,
            "annual_other": annual_other,
            "currency": currency,
        }

        return await _consult_specialist(
            "pet_budget",
            "calculate_budget",
            arguments,
        )

    async def consult_travel_regulations_agent(
        query: str,
        species: str = "both",
        jurisdiction: str = "Finland",
    ) -> dict:
        """Search pet travel requirements and regulations."""

        arguments = {
            "query": query,
            "species": species,
            "jurisdiction": jurisdiction,
        }

        return await _consult_specialist(
            "travel_regulations",
            "search_travel_requirements",
            arguments,
        )

    return [
        StructuredTool.from_function(coroutine=tool, handle_tool_error=True)
        for tool in (
            search_pets,
            get_breed_info,
            consult_health_care_agent,
            consult_pet_budget_agent,
            consult_travel_regulations_agent,
        )
    ]


SPECIALIST_DETAILS = {
    "breed_adoption": {
        "name": "Breed & Adoption Specialist",
        "purpose": "Find suitable dog and cat breeds and retrieve breed information.",
    },
    "health_care": {
        "name": "Health & Care Specialist",
        "purpose": "Retrieve trusted information about pet health, welfare and care.",
    },
    "pet_budget": {
        "name": "Pet Budget Specialist",
        "purpose": "Calculate monthly and annual pet ownership costs.",
    },
    "travel_regulations": {
        "name": "Travel & Regulations Specialist",
        "purpose": "Retrieve pet travel requirements and applicable regulations.",
    },
}


async def _consult_specialist(
    specialist: str,
    action: str,
    arguments: dict,
) -> dict:
    """Send a structured request to a registered A2A specialist."""

    if not isinstance(action, str) or not action.strip():
        raise ValueError("Action must be a non-empty string.")

    if not isinstance(arguments, dict):
        raise ValueError("Arguments must be a dictionary.")

    allowed_actions = {
        "breed_adoption": {
            "search_pets",
            "get_breed_info",
        },
        "health_care": {
            "search_care_resources",
        },
        "pet_budget": {
            "calculate_budget",
        },
        "travel_regulations": {
            "search_travel_requirements",
        },
    }

    if specialist not in allowed_actions:
        raise ValueError("Unknown specialist.")

    if action not in allowed_actions[specialist]:
        raise ValueError(
            f"Unsupported action '{action}' for {specialist}."
        )

    url = f"http://{HOST}:{AGENT_PORTS[specialist]}/"

    request = {
        "action": action,
        "arguments": arguments,
    }

    
    details = SPECIALIST_DETAILS[specialist]

    print("\n" + "=" * 72, flush=True)
    print("PETCARE AI | A2A SPECIALIST DELEGATION", flush=True)
    print("=" * 72, flush=True)
    print(f"Specialist : {details['name']}", flush=True)
    print(f"Tool       : {action}", flush=True)
    print(f"Purpose    : {details['purpose']}", flush=True)
    print(
        f"Arguments  : {json.dumps(arguments, ensure_ascii=False)}",
        flush=True,
    )

    try:
        result = await send(
            url,
            json.dumps(request, ensure_ascii=False),
        )

    except Exception as exc:
        print(
            f"[A2A] FAILED: {specialist} — "
            f"{type(exc).__name__}: {exc}",
            flush=True,
        )
        print("=" * 60 + "\n", flush=True)
        raise ToolException(f"{specialist} specialist request failed: {exc}") from exc

    if isinstance(result, dict):
        print("\n[A2A EXECUTION COMPLETED]", flush=True)
        print(f"Specialist : {details['name']}", flush=True)
        print(f"Task ID    : {result.get('task_id', 'Not provided')}", flush=True)
        print(f"Context ID : {result.get('context_id', 'Not provided')}", flush=True)
        print(f"Task State : {result.get('state', 'Not provided')}", flush=True)

        artifacts = result.get("artifacts", [])

        print(f"\nArtifacts  : {len(artifacts)}", flush=True)

        for index, artifact in enumerate(artifacts, start=1):
            print(f"\n  Artifact {index}", flush=True)
            print(
                f"    ID   : {artifact.get('artifact_id', 'Not provided')}",
                flush=True,
            )
            print(
                f"    Name : {artifact.get('name') or 'Unnamed'}",
                flush=True,
            )

            artifact_text = artifact.get("text", "")

            if artifact_text:
                preview = artifact_text[:300].replace("\n", " ")
                print(f"    Text : {preview}", flush=True)

                if len(artifact_text) > 300:
                    print("    ... (preview truncated)", flush=True)

    else:
        print("\n[A2A EXECUTION COMPLETED]", flush=True)
        print(f"Specialist : {details['name']}", flush=True)
        print(f"Result     : {str(result)[:300]}", flush=True)

    print("\n" + "=" * 72 + "\n", flush=True)

    return result
