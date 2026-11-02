from abc import ABC, abstractmethod

from src.models.breed import Breed


class BreedProvider(ABC):
    """Common interface for all breed data providers."""

    @abstractmethod
    def get_breeds(self) -> list[Breed]:
        """
        Retrieve normalized breed information.

        Input: None
        Output: List of Breed objects.
        """
        pass

    @abstractmethod
    def get_breed_info(self, name: str) -> Breed | None:
        """
        Retrieve one breed by name.

        Input: Breed name.
        Output: Breed object if found, otherwise None.
        """
        pass
