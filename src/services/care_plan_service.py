
from src.services.breed_service import BreedService


def create_care_plan(
    species: str,
    breed_name: str | None = None
) -> dict:
    """
    Create a general adoption preparation checklist for a cat or dog.

    Breed-specific information is retrieved only when a breed is provided.

    Args:
        species: "cat" or "dog".
        breed_name: Optional breed name.

    Returns:
        General checklist with optional breed-specific information.
    """

    if not isinstance(species, str) or species.strip().lower() not in ("cat", "dog"):
        raise ValueError("Species must be either 'cat' or 'dog'.")

    species = species.strip().lower()

    if species not in ("cat", "dog"):
        return {
            "status": "invalid_species",
            "message": "Species must be either 'cat' or 'dog'."
        }

    # General checklist: no API calls required
    checklist = {
        "housing": [
            "Prepare a safe resting area",
            "Remove household hazards"
        ],
        "food_and_water": [
            "Choose species-appropriate food",
            "Provide fresh drinking water"
        ],
        "equipment": [
            "Prepare suitable feeding bowls",
            "Provide a comfortable sleeping area"
        ],
        "grooming": [
            "Prepare appropriate grooming equipment"
        ],
        "exercise_and_enrichment": [],
        "veterinary": [
            "Arrange an initial veterinary appointment",
            "Discuss vaccinations and preventive care"
        ]
    }

    # Add species-specific items
    if species == "cat":
        checklist["equipment"].extend([
            "Prepare a litter box and suitable litter",
            "Provide scratching surfaces"
        ])

        checklist["exercise_and_enrichment"].extend([
            "Provide interactive toys and play opportunities",
            "Create suitable climbing and hiding spaces"
        ])

    else:
        checklist["equipment"].extend([
            "Prepare a suitable harness or collar",
            "Get a leash and identification tag"
        ])

        checklist["exercise_and_enrichment"].extend([
            "Plan regular walks and outdoor activities",
            "Prepare toys for mental stimulation"
        ])

    # General result is available without breed information
    result = {
        "status": "success",
        "species": species,
        "breed": None,
        "breed_information_status": "not_requested",
        "checklist": checklist,
        "checklist_type": "general_adoption_preparation"
    }

    # Optional breed lookup
    if breed_name is not None and breed_name.strip():

        service = BreedService()

        breed = service.get_breed_info(
            species=species,
            name=breed_name.strip()
        )

        if breed is None:
            result["breed_information_status"] = "not_found"
            result["breed_message"] = (
                f"No information was found for '{breed_name}'. "
                "The general checklist is still available."
            )

        else:
            result["breed"] = breed.name
            result["breed_information_status"] = "available"

            # Include documented exercise information only
            if breed.traits.exercise_minutes is not None:
                checklist["exercise_and_enrichment"].append(
                    f"Consider the breed-level exercise estimate "
                    f"of approximately {breed.traits.exercise_minutes} "
                    "minutes daily."
                )

    return result
