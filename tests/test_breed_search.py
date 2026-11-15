import unittest
from unittest.mock import Mock, patch

from src.models.breed import Breed, BreedTraits, WeightRange
from src.services.breed_service import BreedService, UnsupportedCatFilters
from src.tools.breed_tools import search_pets_tool


class TestBreedSearch(unittest.TestCase):
    def setUp(self):
        self.cat = Breed("thecatapi", "cat1", "cat", "Small Cat",
                         temperament=["Gentle"], weight=WeightRange(3, 5))
        self.dog = Breed("dogapi", "dog1", "dog", "Small Dog",
                         weight=WeightRange(4, 8), traits=BreedTraits(shedding=2))
        self.service = BreedService()
        self.service.providers = {
            "cat": Mock(), "dog": Mock(),
        }
        self.service.providers["cat"].get_breeds.return_value = [self.cat]
        self.service.providers["dog"].get_breeds.return_value = [self.dog]

    def test_cat_supported_filters_work_without_inventing_traits(self):
        result = self.service.search_breeds_report(
            "cat", max_weight_kg=6, temperament="gentle")
        self.assertEqual(result["status"], "success")
        self.assertEqual(result["breeds"], [self.cat])
        self.assertIsNone(self.cat.traits.shedding)

    def test_each_unsupported_cat_filter_is_explicit_without_fetch(self):
        for name, value in {"max_shedding": 2, "energy_level": 3,
                            "apartment_friendly": 4, "hypoallergenic": True}.items():
            with self.subTest(name=name):
                result = self.service.search_breeds_report("cat", **{name: value})
                self.assertEqual(result["status"], "unsupported_filters")
                self.assertEqual(result["breeds"], [])
                self.assertEqual(result["limitations"][0]["unsupported_filters"], [name])
        self.service.providers["cat"].get_breeds.assert_not_called()

    def test_direct_search_cannot_silently_drop_cat_filters(self):
        with self.assertRaises(UnsupportedCatFilters):
            self.service.search_breeds("cat", max_shedding=2)

    def test_valid_empty_search_is_no_matches(self):
        result = self.service.search_breeds_report("cat", max_weight_kg=2)
        self.assertEqual(result["status"], "no_matches")
        self.assertEqual(result["limitations"], [])

    def test_dog_filter_still_excludes_unsuitable_breeds(self):
        self.assertEqual(self.service.search_breeds_report("dog", max_shedding=2)["breeds"], [self.dog])
        self.assertEqual(self.service.search_breeds_report("dog", max_shedding=1)["status"], "no_matches")

    def test_default_alias_and_normalization_search_both(self):
        for species in ("both", "any", " BOTH "):
            result = self.service.search_breeds_report(species)
            self.assertEqual(result["species"], "both")
            self.assertEqual(result["breeds"], [self.cat, self.dog])
        self.assertEqual(len(self.service.search_breeds_report()["breeds"]), 2)

    def test_mixed_search_reports_cat_limitation_and_only_verified_dogs(self):
        result = self.service.search_breeds_report("both", max_shedding=2)
        self.assertEqual(result["status"], "partial")
        self.assertEqual(result["breeds"], [self.dog])
        self.assertEqual(result["match_counts"], {"dog": 1})
        self.assertEqual(result["limitations"][0]["species"], "cat")
        result = self.service.search_breeds_report("both", max_shedding=1)
        self.assertEqual(result["status"], "partial")
        self.assertEqual(result["match_counts"], {"dog": 0})

    def test_invalid_inputs_still_raise(self):
        for arguments in ({"species": "bird"}, {"species": None},
                          {"species": "cat", "max_shedding": 6},
                          {"species": "both", "max_weight_kg": -1}):
            with self.subTest(arguments=arguments), self.assertRaises(ValueError):
                self.service.search_breeds_report(**arguments)

    def test_api_failure_is_not_misreported_as_no_matches(self):
        self.service.providers["dog"].get_breeds.side_effect = RuntimeError("upstream down")
        with self.assertRaisesRegex(RuntimeError, "upstream down"):
            self.service.search_breeds_report("dog")

    def test_combined_limit_keeps_room_for_each_species(self):
        self.service.providers["cat"].get_breeds.return_value = [self.cat] * 25
        self.service.providers["dog"].get_breeds.return_value = [self.dog] * 25
        result = self.service.search_breeds_report()
        self.assertEqual(len(result["breeds"]), 20)
        self.assertEqual(sum(b.species == "cat" for b in result["breeds"]), 10)
        self.assertTrue(result["truncated"])
        self.assertEqual(result["match_counts"], {"cat": 25, "dog": 25})

    def test_tool_returns_serializable_report_with_default_species(self):
        with patch("src.tools.breed_tools.BreedService", return_value=self.service):
            result = search_pets_tool.invoke({})
        self.assertEqual(result["species"], "both")
        self.assertEqual(result["breeds"][0]["name"], "Small Cat")
        self.assertIsNone(result["breeds"][0]["shedding"])
        import json
        json.dumps(result)

    def test_tool_exposes_unavailable_filter_explanation(self):
        with patch("src.tools.breed_tools.BreedService", return_value=self.service):
            result = search_pets_tool.invoke({"species": "cat", "max_shedding": 2})
        self.assertEqual(result["status"], "unsupported_filters")
        self.assertIn("weight or temperament", result["limitations"][0]["message"])


if __name__ == "__main__":
    unittest.main()
