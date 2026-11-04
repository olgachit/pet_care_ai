import unittest
from unittest.mock import patch

from src.providers.cat_breed_provider import CatBreedProvider
from src.providers.dog_breed_provider import DogBreedProvider
from src.models.breed import Breed


class TestCatBreedProvider(unittest.TestCase):

    @patch("src.providers.cat_breed_provider.search_cat_breeds")
    def test_get_breed_info_returns_matching_breed(self, mock_search):
        mock_search.return_value = [
            {
                "id": "beng",
                "name": "Bengal",
                "temperament": "Active, Curious",
                "life_span": "12-16",
                "weight": {"metric": "3.6-7.3"}
            }
        ]

        provider = CatBreedProvider()
        result = provider.get_breed_info("Bengal")

        self.assertIsInstance(result, Breed)
        self.assertEqual(result.name, "Bengal")
        self.assertEqual(result.species, "cat")
        self.assertEqual(result.external_id, "beng")

        mock_search.assert_called_once_with("Bengal")

    @patch("src.providers.cat_breed_provider.search_cat_breeds")
    def test_get_breed_info_uses_exact_name_match(self, mock_search):
        mock_search.return_value = [
            {
                "id": "beng",
                "name": "Bengal",
                "temperament": "Active",
                "life_span": "12-16"
            },
            {
                "id": "bengmix",
                "name": "Bengal Mix",
                "temperament": "Friendly",
                "life_span": "10-14"
            }
        ]

        provider = CatBreedProvider()
        result = provider.get_breed_info("bengal")

        self.assertIsNotNone(result)
        self.assertEqual(result.name, "Bengal")
        self.assertEqual(result.external_id, "beng")

    @patch("src.providers.cat_breed_provider.search_cat_breeds")
    def test_get_breed_info_returns_none_when_not_found(self, mock_search):
        mock_search.return_value = []

        provider = CatBreedProvider()
        result = provider.get_breed_info("Unknown Cat")

        self.assertIsNone(result)


class TestDogBreedProvider(unittest.TestCase):

    @patch("src.providers.dog_breed_provider.search_dog_breed")
    def test_get_breed_info_returns_matching_breed(self, mock_search):
        mock_search.return_value = {
            "id": "golden-retriever",
            "attributes": {
                "name": "Golden Retriever",
                "life": {"min": 10, "max": 12},
                "traits": {
                    "temperament": ["Friendly", "Intelligent"],
                    "energy": 4,
                    "exercise_minutes": 60
                },
                "images": [
                    {"medium": "https://example.com/golden.jpg"}
                ]
            }
        }

        provider = DogBreedProvider()
        result = provider.get_breed_info("Golden Retriever")

        self.assertIsInstance(result, Breed)
        self.assertEqual(result.name, "Golden Retriever")
        self.assertEqual(result.species, "dog")
        self.assertEqual(result.external_id, "golden-retriever")

        mock_search.assert_called_once_with("Golden Retriever")

    @patch("src.providers.dog_breed_provider.search_dog_breed")
    def test_get_breed_info_returns_none_when_not_found(self, mock_search):
        mock_search.return_value = None

        provider = DogBreedProvider()
        result = provider.get_breed_info("Unknown Dog")

        self.assertIsNone(result)


if __name__ == "__main__":
    unittest.main()