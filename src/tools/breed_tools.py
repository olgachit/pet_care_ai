from langchain_core.tools import tool

from src.services.breed_service import BreedService
from src.services.care_plan_service import create_care_plan
from pydantic import BaseModel, ConfigDict, Field

@tool
def search_pets_tool(
    species: str = "both",
    hypoallergenic: bool = False,
    apartment_friendly: int | None = None,
    max_weight_kg: float | None = None,
    max_shedding: int | None = None,
    energy_level: int | None = None,
    temperament: str | None = None
) -> dict:
    """
    Search the available pet breed database for users who explicitly
    want to find, discover, or compare suitable breeds.

    DATA LIMITATIONS:
    - Cats support weight and temperament filters only. Energy, shedding,
      apartment suitability and hypoallergenic ratings are unavailable.
    - If the user requests unavailable criteria, still pass those criteria
      so the result reports the limitation. Never silently remove requirements.
    - Explain limitations in the result; do not treat unavailable data as
      no suitable breeds. Do not present excluded cats as verified matches.
    - For mixed searches, partial means one species could not be evaluated,
      even if the evaluated species has no matching breeds.

    WHEN TO USE:
    - The user asks for breed recommendations.
    - The user wants to find a breed matching their lifestyle.
    - The user wants to compare suitable breeds based on preferences.

    DO NOT USE:
    - For greetings or casual conversation.
    - For general questions about dogs, cats, or pet care.
    - When the user only asks what a particular animal or breed is.
    - When the user has not expressed an intention to find a breed.

    Args:
        species: "cat", "dog", or "both" (default); "any" aliases "both".
        max_weight_kg: Maximum breed weight in kilograms.
        energy_level: Energy level rating (1-5).
        max_shedding: Maximum shedding rating (1-5).
        apartment_friendly: Apartment suitability rating (1-5).
        hypoallergenic: True to filter for hypoallergenic breeds.
        temperament: Desired temperament traits, comma-separated.

        ADDITIONAL RECOMMENDATION GUIDANCE:
        When user profile context is available:
        - Consider the user's home and lifestyle preferences.
        - Consider compatibility with their existing pets.
        - Consider whether the recommended breed is suitable
        for households with children.
        - Consider exercise and grooming requirements.
        - Use the available breed search filters where appropriate.

        Do not recommend a breed solely because it matches
        one preference. Consider the overall suitability.
            Returns:
        Search status, breed dictionaries, counts, limitations and truncation flag.
    """
    service = BreedService()

    report = service.search_breeds_report(
        species=species,
        max_weight_kg=max_weight_kg,
        energy_level=energy_level,
        max_shedding=max_shedding,
        apartment_friendly=apartment_friendly,
        hypoallergenic=hypoallergenic,
        temperament=temperament
    )

    report["breeds"] = [
        {
            "source": breed.source,
            "external_id": breed.external_id,
            "species": breed.species,
            "name": breed.name,
            "weight_min_kg": breed.weight.min_kg,
            "weight_max_kg": breed.weight.max_kg,
            "energy_level": breed.traits.energy,
            "shedding": breed.traits.shedding,
            "apartment_friendly": breed.traits.apartment_friendly,
            "hypoallergenic": breed.traits.hypoallergenic,
            "temperament": breed.temperament
        }
        for breed in report["breeds"]
    ]
    return report


@tool
def get_breed_info_tool(species: str, name: str) -> dict:
    """
    Retrieve detailed information about a specific, identified pet breed.

    WHEN TO USE:
    - The user asks for detailed information about a particular breed.
    - The user asks about the characteristics, temperament, lifespan,
    exercise, grooming, or suitability of a named breed.

    DO NOT USE:
    - For general questions about dogs or cats.
    - For breed recommendations without an identified breed.
    - For greetings or casual conversation.

    The user must identify the breed and its species.

    Args:
        species: Animal species ("cat" or "dog").
        name: Exact breed name (case-insensitive).

    Returns:
        Dictionary containing breed information or an error message.
    """
    service = BreedService()

    breed = service.get_breed_info(
        species=species,
        name=name
    )

    if breed is None:
        return {
            "status": "not_found",
            "message": f"Breed '{name}' not found for species '{species}'."
        }

    return {
        "status": "success",
        "source": breed.source,
        "external_id": breed.external_id,
        "species": breed.species,
        "name": breed.name,
        "description": breed.description,
        "temperament": breed.temperament,
        "lifespan": {
            "min_years": breed.lifespan.min_years,
            "max_years": breed.lifespan.max_years
        },
        "weight": {
            "min_kg": breed.weight.min_kg,
            "max_kg": breed.weight.max_kg
        },
        "traits": {
            "energy": breed.traits.energy,
            "exercise_minutes": breed.traits.exercise_minutes,
            "grooming": breed.traits.grooming,
            "shedding": breed.traits.shedding,
            "apartment_friendly": breed.traits.apartment_friendly,
            "good_with_children": breed.traits.good_with_children,
            "good_with_dogs": breed.traits.good_with_dogs,
            "good_with_cats": breed.traits.good_with_cats,
            "good_with_strangers": breed.traits.good_with_strangers,
            "hypoallergenic": breed.traits.hypoallergenic
        },
        "image_url": breed.image.url if breed.image else None,
        "image_attribution": breed.image.attribution if breed.image else None
    }


class CreateCarePlanInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    species: str
    breed_name: str = ""

@tool(args_schema=CreateCarePlanInput)
def create_care_plan_tool(species: str, breed_name: str = "") -> dict:
    """
    Create a general adoption preparation checklist for a cat or dog.

    Use when users ask for help preparing to adopt a cat or dog.
    Breed-specific information is optional.

    Args:
        species: Animal species ("cat" or "dog").
        breed_name: Optional breed name for additional breed-specific information.

    Returns:
        Dictionary containing the adoption preparation checklist.
    """
    return create_care_plan(
        species=species,
        breed_name=breed_name
    )
