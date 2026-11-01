
from langchain_core.tools import tool

from src.apis.dog_api import get_dog_breeds, search_dog_breed
from src.apis.cat_api import get_cat_breeds, search_cat_breeds

from src.services.breed_normalizer import (
    normalize_dog_breed,
    normalize_cat_breed
)


@tool
def search_pets_tool(
    species: str = "any",
    hypoallergenic: bool = False,
    apartment_friendly: int | None = None,
    max_weight_kg: float | None = None,
    max_shedding: int | None = None,
    energy_level: str = ""
) -> list:
    """
    Search pet breeds using lifestyle and care requirements.

    Args:
        species: "cat" or "dog".
        max_weight_kg: Maximum breed weight in kilograms.
        energy_level: Maximum energy level (1-5).
        max_shedding: Maximum shedding rating (1-5).
        apartment_friendly: Minimum apartment suitability rating (1-5).
        hypoallergenic: True to filter for hypoallergenic breeds.

    Returns:
        List of matching breed dictionaries.
    """

    results = []

    # Fetch dog breeds
    if species.lower() in ["any", "dog"]:
        dog_response = get_dog_breeds(limit=50)

        for dog in dog_response["data"]:
            results.append(normalize_dog_breed(dog))

    # Fetch cat breeds
    if species.lower() in ["any", "cat"]:
        cat_response = get_cat_breeds()

        for cat in cat_response:
            results.append(normalize_cat_breed(cat))

    # Apply filters
    filtered = []

    for breed in results:

        if hypoallergenic:
            if breed.get("hypoallergenic") not in (True, 1):
                continue

        rating = breed.get("apartment_friendly")

        if apartment_friendly is not None:
            if rating is None or rating < apartment_friendly:
                continue

        if energy_level:
            if str(breed.get("energy", "")).lower() != energy_level.lower():
                continue

        if max_weight_kg is not None:
            if breed.get("weight_max_kg") is None or breed["weight_max_kg"] > max_weight_kg:
                continue

        if max_shedding is not None:
            if breed.get("shedding") is None or breed["shedding"] > max_shedding:
                continue

        filtered.append(breed)

    return filtered[:10]


@tool
def get_breed_info_tool(
    breed_name: str,
    species: str
) -> dict:
    """
    Retrieve detailed information about a specific pet breed.

    Args:
        species: Animal species ("cat" or "dog").
        name: Exact breed name (case-insensitive).

    Returns:
        Dictionary containing breed information or an error message.
    """

    if species.lower() == "dog":

        dog = search_dog_breed(breed_name)

        if dog is not None:
            return normalize_dog_breed(dog)

    elif species.lower() == "cat":

        cats = search_cat_breeds(breed_name)

        for cat in cats:

            breed = normalize_cat_breed(cat)

            if breed["name"].lower() == breed_name.lower():
                return breed

    return {
        "error": f"{breed_name} was not found."
    }

#base care plan, expanded in later sprints
@tool
def create_care_plan_tool(
    species: str,
    breed_name: str,
    climate: str,
    living_environment: str
) -> dict:
    """
    Create a pet preparation checklist covering housing,
    food, equipment, grooming, exercise and veterinary care.
    """

    if species.lower() not in ["dog", "cat"]:
        raise ValueError("Species must be dog or cat.")

    common = {
        "housing": [
            "Prepare a comfortable sleeping area.",
            "Make the home safe for the animal."
        ],
        "food": [
            "Purchase age-appropriate pet food.",
            "Provide fresh drinking water."
        ],
        "equipment": [
            "Food and water bowls.",
            "Suitable toys.",
            "Comfortable sleeping area."
        ],
        "grooming": [
            "Prepare appropriate grooming supplies.",
            "Establish a regular grooming routine."
        ],
        "exercise": [
            "Plan daily physical activity.",
            "Provide mental stimulation."
        ],
        "veterinary": [
            "Arrange an initial veterinary examination.",
            "Discuss vaccinations and parasite prevention.",
            "Discuss microchipping."
        ]
    }

    if species.lower() == "dog":
        common["equipment"].extend([
            "Leash and collar.",
            "Dog bed."
        ])
        common["exercise"].append("Plan regular walks.")

    else:
        common["equipment"].extend([
            "Litter box and litter.",
            "Scratching post.",
            "Cat carrier."
        ])
        common["housing"].append(
            "Secure windows and balconies."
        )

    climate_tips = {
        "hot": [
            "Provide shaded and cool resting areas.",
            "Ensure constant access to fresh water.",
            "Avoid exercise during peak heat."
        ],
        "cold": [
            "Provide warm sleeping areas.",
            "Limit prolonged exposure to extreme cold."
        ],
        "temperate": [
            "Maintain comfortable indoor temperatures."
        ]
    }

    common["climate_considerations"] = climate_tips.get(
        climate.lower(),
        ["Monitor environmental conditions."]
    )

    return {
        "species": species,
        "breed": breed_name,
        "living_environment": living_environment,
        "care_plan": common
    }

