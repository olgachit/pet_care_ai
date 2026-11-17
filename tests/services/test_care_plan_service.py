import unittest
from unittest.mock import patch, Mock

from src.services.care_plan_service import create_care_plan


class TestCarePlanService(unittest.TestCase):

    @patch("src.services.care_plan_service.BreedService")
    def test_create_general_cat_care_plan_without_breed(self, mock_breed_service):
        result = create_care_plan("cat")

        self.assertEqual(result["status"], "success")
        self.assertEqual(result["species"], "cat")
        self.assertIsNone(result["breed"])
        self.assertIn("checklist", result)

        # Cat-specific checklist items
        equipment = result["checklist"]["equipment"]
        self.assertTrue(any("litter box" in item.lower() for item in equipment))
        self.assertTrue(any("scratching" in item.lower() for item in equipment))

        # General checklist should not call the external API
        mock_breed_service.assert_not_called()

    @patch("src.services.care_plan_service.BreedService")
    def test_create_general_dog_care_plan_without_breed(self, mock_breed_service):
        result = create_care_plan("dog")

        self.assertEqual(result["status"], "success")
        self.assertEqual(result["species"], "dog")
        self.assertIsNone(result["breed"])
        self.assertIn("checklist", result)

        # Dog-specific checklist items
        equipment = result["checklist"]["equipment"]
        self.assertTrue(any("leash" in item.lower() for item in equipment))
        self.assertTrue(any("harness" in item.lower() or "collar" in item.lower()
                            for item in equipment))

        mock_breed_service.assert_not_called()

    def test_species_is_normalized(self):
        result = create_care_plan(" CAT ")

        self.assertEqual(result["status"], "success")
        self.assertEqual(result["species"], "cat")

    def test_invalid_species_is_rejected(self):
        with self.assertRaises(ValueError):
            create_care_plan("rabbit")

    @patch("src.services.care_plan_service.BreedService")
    def test_found_breed_adds_breed_information(self, mock_breed_service):
        mock_breed = Mock()
        mock_breed.species = "dog"
        mock_breed.name = "Golden Retriever"
        mock_breed.traits.exercise_minutes = 60

        mock_breed_service.return_value.get_breed_info.return_value = mock_breed

        result = create_care_plan("dog", "Golden Retriever")

        self.assertEqual(result["status"], "success")
        self.assertEqual(result["breed"], "Golden Retriever")
        self.assertEqual(result["breed_information_status"], "available")

        exercise = result["checklist"]["exercise_and_enrichment"]
        self.assertTrue(
            any("60 minutes" in item for item in exercise)
        )

        mock_breed_service.return_value.get_breed_info.assert_called_once_with(
            species="dog",
            name="Golden Retriever"
        )

    @patch("src.services.care_plan_service.BreedService")
    def test_unknown_breed_keeps_general_checklist(self, mock_breed_service):
        mock_breed_service.return_value.get_breed_info.return_value = None

        result = create_care_plan("cat", "Unknown Breed")

        self.assertEqual(result["status"], "success")
        self.assertEqual(result["species"], "cat")
        self.assertIsNone(result["breed"])
        self.assertEqual(result["breed_information_status"], "not_found")
        self.assertIn("checklist", result)

    @patch("src.services.care_plan_service.BreedService")
    def test_blank_breed_name_does_not_call_api(self, mock_breed_service):
        result = create_care_plan("dog", "   ")

        self.assertEqual(result["status"], "success")
        mock_breed_service.assert_not_called()


if __name__ == "__main__":
    unittest.main()