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
