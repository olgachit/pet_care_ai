
"""Caching Proxy for normalized breed data (one shared proxy per species)."""

from copy import deepcopy
import math
from threading import Lock
from time import monotonic
from collections.abc import Callable

from src.models.breed import Breed
from src.providers.breed_provider import BreedProvider
from src.providers.cat_breed_provider import CatBreedProvider
from src.providers.dog_breed_provider import DogBreedProvider


class CachedBreedProvider(BreedProvider):
    """
    Wrap a real provider with lazy loading, expiry, and protected copies.

    The lock covers loading as well as publication, so simultaneous
    callers share a successful fetch.

    Failed loads propagate and are never cached.
    Expired records are retained internally on failure
    but are never served.
    """

    def __init__(
        self,
        provider: BreedProvider,
        ttl_seconds: float = 3600,
        clock: Callable[[], float] = monotonic,
    ):
        # Validate cache lifetime
        if (
            isinstance(ttl_seconds, bool)
            or not isinstance(ttl_seconds, (int, float))
            or not math.isfinite(ttl_seconds)
            or ttl_seconds <= 0
        ):
            raise ValueError(
                "ttl_seconds must be a positive finite number"
            )

        # Real provider and cache configuration
        self._provider = provider
        self._ttl_seconds = ttl_seconds
        self._clock = clock

        # Cached data and expiration
        self._cached_breeds: list[Breed] | None = None
        self._expires_at = 0.0

        # Thread synchronization
        self._lock = Lock()

    def get_breeds(self) -> list[Breed]:
        with self._lock:

            # Cache miss or expired cache
            if (
                self._cached_breeds is None
                or self._clock() >= self._expires_at
            ):
                # Fetch data and protect stored objects
                breeds = deepcopy(
                    self._provider.get_breeds()
                )

                # Start TTL after the download completes
                expires_at = (
                    self._clock() + self._ttl_seconds
                )

                # Publish cached data
                self._cached_breeds = breeds
                self._expires_at = expires_at

            # Return a protected copy
            return deepcopy(self._cached_breeds)

    def get_breed_info(
        self,
        name: str,
    ) -> Breed | None:

        # Validate breed name
        if not isinstance(name, str) or not name.strip():
            raise ValueError(
                "Breed name cannot be empty"
            )

        # Normalize name for comparison
        target = name.strip().casefold()

        # Search through cached breeds
        return next(
            (
                breed
                for breed in self.get_breeds()
                if breed.name.strip().casefold() == target
            ),
            None,
        )

    def clear_cache(self) -> None:
        """Discard saved data; the next request fetches it again."""

        with self._lock:
            self._cached_breeds = None
            self._expires_at = 0.0


# Module import constructs lightweight providers only.
# It does not fetch data.
#
# All default BreedService instances in this Python process
# reuse these shared proxy instances.

DEFAULT_CACHED_PROVIDERS: dict[str, CachedBreedProvider] = {
    "cat": CachedBreedProvider(
        CatBreedProvider()
    ),
    "dog": CachedBreedProvider(
        DogBreedProvider()
    ),
}
