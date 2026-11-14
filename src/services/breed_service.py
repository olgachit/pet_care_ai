from src.models.breed import Breed
from src.providers.breed_provider import BreedProvider
from src.providers.cat_breed_provider import CatBreedProvider
from src.providers.dog_breed_provider import DogBreedProvider


class BreedService:
    """Centralized access to breed data providers."""

    def __init__(self):
        self.providers: dict[str, BreedProvider] = {
            "cat": CatBreedProvider(),
            "dog": DogBreedProvider()
        }

    def get_breeds(self, species: str) -> list[Breed]:
        """
        Retrieve normalized breeds for a species.

        Input: Species name ("cat" or "dog").
        Output: List of Breed objects.
        """
        if not isinstance(species, str):
            raise ValueError("species must be a string")

        species = species.strip().lower()

        if species not in self.providers:
            raise ValueError(f"Unsupported species: {species}")

        return self.providers[species].get_breeds()



    def search_breeds(
        self,
        species: str,
        max_weight_kg: float | None = None,
        energy_level: int | None = None,
        max_shedding: int | None = None,
        apartment_friendly: int | None = None,
        hypoallergenic: bool = False,
        temperament: str | None = None

    ) -> list[Breed]:
        """
        Search breeds using optional lifestyle filters.

        Input:
            species: "cat" or "dog"
            max_weight_kg: Maximum breed weight in kg.
            energy_level: Energy level (low, medium, high)(1-5).
            max_shedding: Maximum shedding rating (1-5).
            apartment_friendly: Apartment suitability rating (1-5).
            hypoallergenic: True to filter for hypoallergenic breeds.
            temperament: Desired temperament.

        Output:
            List of matching Breed objects.
        """
        # Validate weight
        if max_weight_kg is not None:
            if (
                isinstance(max_weight_kg, bool)
                or not isinstance(max_weight_kg, (int, float))
                or not 0 < max_weight_kg < float("inf")
            ):
                raise ValueError("max_weight_kg must be a positive finite number")


        # Validate energy level
        if energy_level is not None:
            if (
                isinstance(energy_level, bool)
                or not isinstance(energy_level, int)
                or not 1 <= energy_level <= 5
            ):
                raise ValueError("energy_level must be an integer between 1 and 5")

        # Validate hypoallergenic
        if not isinstance(hypoallergenic, bool):
            raise ValueError("hypoallergenic must be a boolean")
        # Validate temperament
        if temperament is not None and not isinstance(temperament, str):
            raise ValueError("temperament must be a string")

        # Validate rating filters
        for field_name, value in {
            "max_shedding": max_shedding,
            "apartment_friendly": apartment_friendly
        }.items():
            if value is not None:
                if (
                    isinstance(value, bool)
                    or not isinstance(value, int)
                    or not 1 <= value <= 5
                ):
                    raise ValueError(
                        f"{field_name} must be an integer between 1 and 5"
                    )

        breeds = self.get_breeds(species)

        # Filter by weight
        if max_weight_kg is not None:
            breeds = [
                breed for breed in breeds
                if breed.weight.max_kg is not None
                and breed.weight.max_kg <= max_weight_kg
            ]

        # Filter by energy level
        if energy_level is not None:
            breeds = [
                breed for breed in breeds
                if breed.traits.energy is not None
                and breed.traits.energy <= energy_level
            ]

        # Filter by shedding
        if max_shedding is not None:
            breeds = [
                breed for breed in breeds
                if breed.traits.shedding is not None
                and breed.traits.shedding <= max_shedding
            ]

        # Filter by hypoallergenic
        if hypoallergenic:
            breeds = [
                breed for breed in breeds
                if breed.traits.hypoallergenic is True
            ]

        # Filter by temperament
        if temperament is not None:
            search_terms = [term.strip().casefold() for term in temperament.split(",")]

            def matches_temperament(breed: Breed) -> bool:
                if not breed.temperament:
                    return False

                if isinstance(breed.temperament, str):
                    breed_terms = [
                        term.strip().casefold()
                        for term in breed.temperament.split(",")
                    ]
                else:
                    breed_terms = [
                        str(term).strip().casefold()
                        for term in breed.temperament
                    ]

                return any(term in breed_terms for term in search_terms)

            breeds = [breed for breed in breeds if matches_temperament(breed)]

        # Filter by apartment suitability
        if apartment_friendly is not None:
            breeds = [
                breed for breed in breeds
                if isinstance(breed.traits.apartment_friendly, int)
                and not isinstance(breed.traits.apartment_friendly, bool)
                and breed.traits.apartment_friendly >= apartment_friendly
            ]

        return breeds



    def get_breed_info(self, species: str, name: str) -> Breed | None:
        """
        Retrieve a specific breed using the appropriate provider.
        """
        if not isinstance(name, str) or not name.strip():
            raise ValueError("Breed name cannot be empty")

        if not isinstance(species, str):
            raise ValueError("species must be a string")

        species = species.strip().lower()

        if species not in self.providers:
            raise ValueError(f"Unsupported species: {species}")

        return self.providers[species].get_breed_info(name.strip())
