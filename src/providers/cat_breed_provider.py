from src.apis.cat_api import get_cat_breeds
from src.mappers.cat_breed_mapper import map_cat_breed
from src.models.breed import Breed
from src.providers.breed_provider import BreedProvider


class CatBreedProvider(BreedProvider):
    """Retrieve and normalize cat breed data."""

    def get_breeds(self) -> list[Breed]:
        """
        Fetch and normalize all cat breeds.

        Input: None
        Output: List of Breed objects.
        """
        raw_cats = get_cat_breeds()

        breeds = [
            map_cat_breed(raw_cat)
            for raw_cat in raw_cats
        ]

        return breeds
