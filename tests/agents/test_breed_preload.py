import unittest
from threading import Barrier
from types import SimpleNamespace
from unittest.mock import Mock, patch

from src.direct_agents.preloader import _preload_agent_and_breeds


class TestBreedPreload(unittest.TestCase):
    def test_species_warm_in_parallel_and_failure_does_not_stop_other_species(self):
        started = Barrier(2)
        def dog_load():
            started.wait(timeout=3)
            return []
        def cat_load():
            started.wait(timeout=3)
            raise RuntimeError("Cat API unavailable")
        dog, cat = Mock(), Mock()
        dog.get_breeds.side_effect = dog_load
        cat.get_breeds.side_effect = cat_load
        with patch("src.direct_agents.preloader.importlib", SimpleNamespace(import_module=Mock())), patch(
            "src.providers.cached_breed_provider.DEFAULT_CACHED_PROVIDERS", {"dog": dog, "cat": cat}
        ), patch("builtins.print") as output:
            _preload_agent_and_breeds()
        dog.get_breeds.assert_called_once()
        cat.get_breeds.assert_called_once()
        self.assertTrue(any("Breed cache ready: dog" in str(call) for call in output.call_args_list))
        self.assertTrue(any("Breed preload failed (cat)" in str(call) for call in output.call_args_list))


if __name__ == "__main__":
    unittest.main()
