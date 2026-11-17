from langchain_core.tools import tool

from src.services.pet_care_resource_service import PetCareResourceService


resource_service = PetCareResourceService()

@tool
def search_pet_care_resources(
    query: str,
    species: str = "both",
    topic: str = "general",
    jurisdiction: str = "Finland",
) -> dict:
    """
    Search trusted pet-care resources from approved veterinary,
    animal welfare, and official sources.

    Use this tool when the user needs reliable supporting
    information about pet health, nutrition, behaviour,
    welfare, or legal requirements.

    Args:
        query: The specific pet-care question to research.
        species: dog, cat, or both.
        topic: general, health, nutrition, behaviour, welfare, or legal.
        jurisdiction: Country relevant to the question. Defaults to Finland.
    """

    return resource_service.search_resources(
        query=query,
        species=species,
        topic=topic,
        jurisdiction=jurisdiction,
    )
