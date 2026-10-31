from src.services.breed_service import BreedService


def create_care_plan(species: str, breed_name: str) -> dict:
    """
    Create a basic pet adoption preparation checklist.

    Input:
        species: "cat" or "dog"
        breed_name: Exact breed name

    Output:
        Dictionary containing breed information and a checklist.
    """
    service = BreedService()
    breed = service.get_breed_info(species, breed_name)

    if breed is None:
        return {
            "status": "not_found",
            "message": f"Breed '{breed_name}' not found."
        }

    checklist = {
        "housing": [
            "Prepare a safe resting area",
            "Remove household hazards"
        ],
        "food": [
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
        "exercise": [],
        "veterinary": [
            "Arrange an initial veterinary appointment",
            "Discuss vaccinations and preventive care"
        ]
    }

    # Add species-specific preparation items
    if species.strip().lower() == "cat":
        checklist["equipment"].extend([
            "Prepare a litter box and litter",
            "Provide scratching surfaces"
        ])

    elif species.strip().lower() == "dog":
        checklist["equipment"].extend([
            "Prepare a suitable harness or collar",
            "Get a leash and identification tag"
        ])

    # Include documented exercise information when available
    if breed.traits.exercise_minutes is not None:
        checklist["exercise"].append(
            f"Plan for approximately "
            f"{breed.traits.exercise_minutes} minutes "
            f"of daily exercise (breed-level estimate)"
        )
    else:
        checklist["exercise"].append(
            "Research suitable daily activity and enrichment needs"
        )

    return {
        "status": "success",
        "species": breed.species,
        "breed": breed.name,
        "checklist": checklist
    }
