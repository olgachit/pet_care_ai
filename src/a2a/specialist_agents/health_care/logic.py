"""Deterministic logic for the Health & Care A2A specialist."""

import json

from src.mcp_client.petcare_mcp_client import petcare_mcp_session

async def health_care_logic(query: str) -> str:
    """Search trusted pet-care resources using the existing MCP tool."""

    try:
        request = json.loads(query)

        if not isinstance(request, dict):
            raise ValueError("Request must be a JSON object.")

        if request.get("action") != "search_care_resources":
            raise ValueError("Unsupported action.")

        arguments = request.get("arguments", {})

        if not isinstance(arguments, dict):
            raise ValueError("Arguments must be a JSON object.")

        allowed_arguments = {
            "query",
            "species",
            "topic",
            "jurisdiction",
        }

        unknown = set(arguments) - allowed_arguments

        if unknown:
            raise ValueError(
                f"Unsupported arguments: {sorted(unknown)}"
            )

        search_query = arguments.get("query")

        if not isinstance(search_query, str) or not search_query.strip():
            raise ValueError("A non-empty query is required.")

        species = arguments.get("species", "both")
        topic = arguments.get("topic", "general")
        jurisdiction = arguments.get("jurisdiction", "Finland")

        if species not in {"dog", "cat", "both"}:
            raise ValueError("Species must be dog, cat, or both.")

        allowed_topics = {
            "general",
            "health",
            "nutrition",
            "behaviour",
            "welfare",
            "legal",
        }

        if not isinstance(topic, str) or topic.strip().lower() not in allowed_topics:
            raise ValueError(
                "Topic must be general, health, nutrition, behaviour, welfare, or legal."
            )

        topic = topic.strip().lower()

        if not isinstance(jurisdiction, str) or not jurisdiction.strip():
            raise ValueError("Jurisdiction must be a non-empty string.")

        mcp_arguments = {
            "query": search_query.strip(),
            "species": species,
            "topic": topic.strip(),
            "jurisdiction": jurisdiction.strip(),
        }

        async with petcare_mcp_session() as (_, mcp_tools):
            result = await mcp_tools["search_pet_care_resources_mcp"].ainvoke(mcp_arguments)

        return json.dumps(result, ensure_ascii=False, default=str,)

    except Exception:
        raise