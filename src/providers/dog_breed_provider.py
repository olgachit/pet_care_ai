
from src.apis.dog_api import get_dog_breeds, search_dog_breed
from src.mappers.dog_breed_mapper import map_dog_breed
from src.models.breed import Breed
from src.providers.breed_provider import BreedProvider


class DogBreedProvider(BreedProvider):
    """Retrieve and normalize dog breed data."""

    def get_breeds(self) -> list[Breed]:
        """
        Fetch all available dog breeds using pagination.

        Input: None
        Output: List of normalized Breed objects.
        """
        all_breeds = []
        page = 1
        limit = 20

        while True:
            # Fetch one page of dog breeds
            response = get_dog_breeds(limit=limit, page=page)

            raw_dogs = response["data"]

            # Stop when the API returns an empty page
            if not raw_dogs:
                break

            # Convert raw dictionaries into Breed objects
            breeds = [
                map_dog_breed(raw_dog)
                for raw_dog in raw_dogs
            ]

            all_breeds.extend(breeds)

            # A partially filled page indicates the last page
            if len(raw_dogs) < limit:
                break

            page += 1

        return all_breeds

    def get_breed_info(self, name: str) -> Breed | None:
        """
        Retrieve one dog breed by exact name.
        """
        raw_dog = search_dog_breed(name)

        if raw_dog is None:
            return None

        return map_dog_breed(raw_dog)
    