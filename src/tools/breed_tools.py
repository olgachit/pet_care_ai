
from langchain_core.tools import tool

from src.services.breed_service import BreedService
from src.services.care_plan_service import create_care_plan


@tool
def search_pets_tool(
    species: str = "any",
    hypoallergenic: bool = False,
    apartment_friendly: int | None = None,
    max_weight_kg: float | None = None,
    max_shedding: int | None = None,
    energy_level: int | None = None,
    temperament: str | None = None
) -> list[dict]:
    """
    Search pet breeds using lifestyle and care requirements.

    Args:
        species: "cat" or "dog".
        max_weight_kg: Maximum breed weight in kilograms.
        energy_level: Energy level rating(1-5).
        max_shedding: Maximum shedding rating (1-5).
        apartment_friendly: Apartment suitability rating (1-5).
        hypoallergenic: True to filter for hypoallergenic breeds.
        temperament: Desired temperament traits, comma-separated.
                     Examples: "playful", "confident, curious".

    Returns:
        List of matching breed dictionaries.
    """
    service = BreedService()

    breeds = service.search_breeds(
        species=species,
        max_weight_kg=max_weight_kg,
        energy_level=energy_level,
        max_shedding=max_shedding,
        apartment_friendly=apartment_friendly,
        hypoallergenic=hypoallergenic,
        temperament=temperament
    )

    breeds = list(breeds)[:20]

    return [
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
        for breed in breeds
    ]


@tool
def get_breed_info_tool(species: str, name: str) -> dict:
    """
    Retrieve detailed information about a specific pet breed.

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


@tool
def create_care_plan_tool(species: str, breed_name: str) -> dict:
    """
    Create a basic adoption preparation checklist for a pet breed.

    Use when users ask how to prepare for adopting a cat or dog.

    Args:
        species: Animal species ("cat" or "dog").
        breed_name: Exact breed name (case-insensitive).

    Returns:
        Dictionary containing preparation checklist categories.
    """
    return create_care_plan(
        species=species,
        breed_name=breed_name
    )
