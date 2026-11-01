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
        species = species.strip().lower()

        if species not in self.providers:
            raise ValueError(f"Unsupported species: {species}")

        return self.providers[species].get_breeds()



    def search_breeds(
        self,
        species: str,
        max_weight_kg: float | None = None,
        max_exercise_minutes: int | None = None,
        max_shedding: int | None = None,
        min_apartment_rating: int | None = None
    ) -> list[Breed]:
        """
        Search breeds using optional lifestyle filters.

        Input:
            species: "cat" or "dog"
            max_weight_kg: Maximum breed weight in kg.
            max_exercise_minutes: Maximum daily exercise minutes.
            max_shedding: Maximum shedding rating (1-5).
            min_apartment_rating: Minimum apartment suitability rating (1-5).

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

        # Validate exercise minutes
        if max_exercise_minutes is not None:
            if (
                isinstance(max_exercise_minutes, bool)
                or not isinstance(max_exercise_minutes, int)
                or max_exercise_minutes < 0
            ):
                raise ValueError(
                    "max_exercise_minutes must be a non-negative integer"
                )

        # Validate rating filters
        for field_name, value in {
            "max_shedding": max_shedding,
            "min_apartment_rating": min_apartment_rating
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

        # Filter by exercise
        if max_exercise_minutes is not None:
            breeds = [
                breed for breed in breeds
                if breed.traits.exercise_minutes is not None
                and breed.traits.exercise_minutes <= max_exercise_minutes
            ]

        # Filter by shedding
        if max_shedding is not None:
            breeds = [
                breed for breed in breeds
                if breed.traits.shedding is not None
                and breed.traits.shedding <= max_shedding
            ]

        # Filter by apartment suitability
        if min_apartment_rating is not None:
            breeds = [
                breed for breed in breeds
                if isinstance(breed.traits.apartment_friendly, int)
                and not isinstance(breed.traits.apartment_friendly, bool)
                and breed.traits.apartment_friendly >= min_apartment_rating
            ]

        return breeds



    def get_breed_info(
        self,
        species: str,
        name: str
    ) -> Breed | None:
        """
        Retrieve a breed by its exact name.

        Input:
            species: "cat" or "dog"
            name: Breed name

        Output:
            Breed object if found, otherwise None.
        """
        if not isinstance(name, str) or not name.strip():
            raise ValueError("Breed name cannot be empty")

        breeds = self.get_breeds(species)

        search_name = name.strip().casefold()

        for breed in breeds:
            if breed.name.casefold() == search_name:
                return breed

        return None
