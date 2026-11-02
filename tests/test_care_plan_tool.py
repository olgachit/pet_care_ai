import unittest
from unittest.mock import patch

from src.tools.breed_tools import create_care_plan_tool


class TestCarePlanTool(unittest.TestCase):

    @patch("src.tools.breed_tools.create_care_plan")
    def test_tool_accepts_species_without_breed_name(self, mock_create_care_plan):
        mock_create_care_plan.return_value = {
            "status": "success",
            "species": "cat",
            "breed": None,
            "checklist": {}
        }

        result = create_care_plan_tool.invoke({
            "species": "cat"
        })

        self.assertEqual(result["status"], "success")

        mock_create_care_plan.assert_called_once_with(
            species="cat",
            breed_name=""
        )

    @patch("src.tools.breed_tools.create_care_plan")
    def test_tool_accepts_species_with_breed_name(self, mock_create_care_plan):
        mock_create_care_plan.return_value = {
            "status": "success",
            "species": "dog",
            "breed": "Golden Retriever",
            "checklist": {}
        }

        result = create_care_plan_tool.invoke({
            "species": "dog",
            "breed_name": "Golden Retriever"
        })

        self.assertEqual(result["status"], "success")
        self.assertEqual(result["breed"], "Golden Retriever")

        mock_create_care_plan.assert_called_once_with(
            species="dog",
            breed_name="Golden Retriever"
        )


if __name__ == "__main__":
    unittest.main()
