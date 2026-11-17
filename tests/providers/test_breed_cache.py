import unittest
from concurrent.futures import ThreadPoolExecutor
from threading import Event
from unittest.mock import Mock, patch

from src.models.breed import Breed, BreedTraits, WeightRange
from src.providers.breed_provider import BreedProvider
from src.providers.cached_breed_provider import CachedBreedProvider
from src.services.breed_service import BreedService
from src.tools.breed_tools import search_pets_tool, get_breed_info_tool


class TestBreedCache(unittest.TestCase):
    def setUp(self):
        self.now = 100.0
        self.breed = Breed("dogapi", "1", "dog", "Small Dog",
                           temperament=["Gentle"], weight=WeightRange(3, 8),
                           traits=BreedTraits(shedding=2))
        self.provider = Mock(spec=BreedProvider)
        self.provider.get_breeds.return_value = [self.breed]
        self.cache = CachedBreedProvider(
            self.provider, ttl_seconds=60, clock=lambda: self.now)

    def test_repeated_calls_fetch_once(self):
        self.assertEqual(self.cache.get_breeds(), [self.breed])
        self.assertEqual(self.cache.get_breeds(), [self.breed])
        self.provider.get_breeds.assert_called_once_with()

    def test_expiry_refreshes_at_boundary(self):
        self.cache.get_breeds()
        self.now = 159.9
        self.cache.get_breeds()
        self.assertEqual(self.provider.get_breeds.call_count, 1)
        self.now = 160
        replacement = Breed("dogapi", "2", "dog", "New Dog")
        self.provider.get_breeds.return_value = [replacement]
        self.assertEqual(self.cache.get_breeds(), [replacement])
        self.assertEqual(self.provider.get_breeds.call_count, 2)

    def test_ttl_starts_after_fetch_finishes(self):
        def load():
            self.now = 150
            return [self.breed]
        self.provider.get_breeds.side_effect = load
        self.cache.get_breeds()
        self.now = 209
        self.cache.get_breeds()
        self.assertEqual(self.provider.get_breeds.call_count, 1)

    def test_successful_empty_list_is_cached(self):
        self.provider.get_breeds.return_value = []
        self.assertEqual(self.cache.get_breeds(), [])
        self.assertEqual(self.cache.get_breeds(), [])
        self.provider.get_breeds.assert_called_once()

    def test_initial_failure_is_not_cached(self):
        self.provider.get_breeds.side_effect = [RuntimeError("offline"), [self.breed]]
        with self.assertRaisesRegex(RuntimeError, "offline"):
            self.cache.get_breeds()
        self.assertEqual(self.cache.get_breeds(), [self.breed])
        self.assertEqual(self.provider.get_breeds.call_count, 2)

    def test_refresh_failure_does_not_serve_stale_data(self):
        self.cache.get_breeds()
        self.now = 160
        self.provider.get_breeds.side_effect = [RuntimeError("offline"), []]
        with self.assertRaisesRegex(RuntimeError, "offline"):
            self.cache.get_breeds()
        self.assertEqual(self.cache.get_breeds(), [])
        self.assertEqual(self.provider.get_breeds.call_count, 3)

    def test_nested_data_and_provider_objects_are_isolated(self):
        result = self.cache.get_breeds()
        result[0].traits.shedding = 5
        result[0].temperament.append("Changed")
        result.clear()
        self.breed.weight.max_kg = 100
        saved = self.cache.get_breeds()[0]
        self.assertEqual(saved.traits.shedding, 2)
        self.assertEqual(saved.temperament, ["Gentle"])
        self.assertEqual(saved.weight.max_kg, 8)

    def test_named_lookup_reuses_list_and_returns_protected_copy(self):
        self.cache.get_breeds()
        result = self.cache.get_breed_info(" SMALL DOG ")
        self.assertEqual(result.name, "Small Dog")
        result.name = "Changed"
        self.assertEqual(self.cache.get_breed_info("small dog").name, "Small Dog")
        self.assertIsNone(self.cache.get_breed_info("Small"))
        self.provider.get_breeds.assert_called_once()
        self.provider.get_breed_info.assert_not_called()

    def test_named_lookup_can_fill_empty_cache(self):
        self.assertEqual(self.cache.get_breed_info("Small Dog"), self.breed)
        self.cache.get_breeds()
        self.provider.get_breeds.assert_called_once()

    def test_invalid_names_do_not_fetch(self):
        for value in (None, "", "  ", 42):
            with self.subTest(value=value), self.assertRaises(ValueError):
                self.cache.get_breed_info(value)
        self.provider.get_breeds.assert_not_called()

    def test_clear_forces_another_fetch(self):
        self.cache.get_breeds()
        self.cache.clear_cache()
        self.cache.get_breeds()
        self.assertEqual(self.provider.get_breeds.call_count, 2)

    def test_simultaneous_requests_share_one_successful_fetch(self):
        entered, release, second_started = Event(), Event(), Event()
        def load():
            entered.set()
            if not release.wait(3):
                raise TimeoutError("test download not released")
            return [self.breed]
        def second():
            second_started.set()
            return self.cache.get_breeds()
        self.provider.get_breeds.side_effect = load
        with ThreadPoolExecutor(max_workers=2) as pool:
            first = pool.submit(self.cache.get_breeds)
            try:
                self.assertTrue(entered.wait(2))
                later = pool.submit(second)
                self.assertTrue(second_started.wait(2))
            finally:
                release.set()
            self.assertEqual(first.result(timeout=3), [self.breed])
            self.assertEqual(later.result(timeout=3), [self.breed])
        self.provider.get_breeds.assert_called_once()

    def test_cat_and_dog_caches_are_independent(self):
        cat_provider = Mock(spec=BreedProvider)
        cat_provider.get_breeds.return_value = []
        cat_cache = CachedBreedProvider(cat_provider)
        self.cache.get_breeds()
        cat_provider.get_breeds.assert_not_called()
        cat_cache.get_breeds()
        self.cache.clear_cache()
        cat_cache.get_breeds()
        cat_provider.get_breeds.assert_called_once()

    def test_invalid_ttl_is_rejected(self):
        for ttl in (0, -1, float("inf"), float("nan"), True, "60"):
            with self.subTest(ttl=ttl), self.assertRaises(ValueError):
                CachedBreedProvider(self.provider, ttl_seconds=ttl)

    def test_default_services_share_proxies_but_not_registries(self):
        first, second = BreedService(), BreedService()
        self.assertIs(first.providers["dog"], second.providers["dog"])
        self.assertIsNot(first.providers, second.providers)
        first.providers.clear()
        self.assertIn("dog", second.providers)

    def test_search_and_named_tools_share_data_across_services(self):
        def service():
            return BreedService(providers={"dog": self.cache})
        with patch("src.tools.breed_tools.BreedService", side_effect=service):
            search = search_pets_tool.invoke({"species": "dog", "max_weight_kg": 10})
            info = get_breed_info_tool.invoke({"species": "dog", "name": "Small Dog"})
            empty = search_pets_tool.invoke({"species": "dog", "max_weight_kg": 2})
        self.assertEqual(search["breeds"][0]["name"], info["name"])
        self.assertEqual(empty["status"], "no_matches")
        self.provider.get_breeds.assert_called_once()


if __name__ == "__main__":
    unittest.main()
