"""MCP execution bridge for PetCare Deep Agents."""

def build_mcp_execution_tools(mcp_tools):
    """Create callable bridges to the discovered MCP tools."""

    async def search_pets_mcp(
        species: str = "both",
        hypoallergenic: bool = False,
        apartment_friendly: int | None = None,
        max_weight_kg: float | None = None,
        max_shedding: int | None = None,
        energy_level: int | None = None,
        temperament: str | None = None,
    ) -> dict:
        """Search dog and cat breeds using lifestyle preferences."""

        return await mcp_tools["search_pets_mcp"].ainvoke({
            "species": species,
            "hypoallergenic": hypoallergenic,
            "apartment_friendly": apartment_friendly,
            "max_weight_kg": max_weight_kg,
            "max_shedding": max_shedding,
            "energy_level": energy_level,
            "temperament": temperament,
        })

    async def get_breed_info_mcp(species: str, name: str,) -> dict:
        """Retrieve detailed information about a dog or cat breed."""

        return await mcp_tools["get_breed_info_mcp"].ainvoke({
            "species": species,
            "name": name,
        })

    async def search_pet_care_resources_mcp(
        query: str,
        species: str = "both",
        topic: str = "general",
        jurisdiction: str = "Finland",
    ) -> dict:
        """Search trusted pet-care resources from approved sources."""

        return await mcp_tools["search_pet_care_resources_mcp"].ainvoke({
            "query": query,
            "species": species,
            "topic": topic,
            "jurisdiction": jurisdiction,
        })

    return [
        search_pets_mcp,
        get_breed_info_mcp,
        search_pet_care_resources_mcp,
    ]
