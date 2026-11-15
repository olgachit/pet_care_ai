from src.models.breed import Breed
from src.providers.breed_provider import BreedProvider
from src.providers.cached_breed_provider import DEFAULT_CACHED_PROVIDERS


class UnsupportedCatFilters(ValueError):
    """Requested ratings are not supplied by the current Cat API data."""

    def __init__(self, filters):
        self.filters = filters
        super().__init__(
            "Cat data does not supply these filters: " + ", ".join(filters)
            + ". Search cats by weight or temperament instead. "
            "This does not mean no suitable cats exist."
        )


class BreedService:
    """Centralized access to breed data providers."""

    def __init__(self, providers: dict[str, BreedProvider] | None = None):
        # Copy the registry, not the shared proxies. Tests may inject isolated
        # providers without touching the application's process-wide cache.
        self.providers = dict(
            DEFAULT_CACHED_PROVIDERS if providers is None else providers
        )

    def get_breeds(self, species: str) -> list[Breed]:
        """
        Retrieve normalized breeds for a species.

        Input: Species name ("cat" or "dog").
        Output: List of Breed objects.
        """
        if not isinstance(species, str):
            raise ValueError("species must be a string")

        species = species.strip().lower()

        if species not in self.providers:
            raise ValueError(f"Unsupported species: {species}")

        return self.providers[species].get_breeds()



    def search_breeds_report(self, species: str = "both", **filters) -> dict:
        """Search each requested species and preserve data limitations explicitly.

        Only verified matches are returned. Unsupported Cat criteria are never
        silently dropped. Upstream failures still propagate as tool errors.
        """
        if not isinstance(species, str):
            raise ValueError("species must be a string")
        species = species.strip().lower()
        if species == "any":
            species = "both"
        if species not in ("cat", "dog", "both"):
            raise ValueError(f"Unsupported species: {species}")

        selected = ("cat", "dog") if species == "both" else (species,)
        breeds = []
        limitations = []
        counts = {}
        # Reserve space for each species instead of letting the first fill it.
        per_species_limit = 10 if species == "both" else 20
        for item in selected:
            try:
                matches = self.search_breeds(species=item, **filters)
            except UnsupportedCatFilters as exc:
                limitations.append({
                    "species": item,
                    "unsupported_filters": exc.filters,
                    "message": str(exc),
                })
                continue
            counts[item] = len(matches)
            breeds.extend(matches[:per_species_limit])

        if limitations:
            status = "partial" if counts else "unsupported_filters"
        else:
            status = "success" if breeds else "no_matches"
        return {
            "status": status,
            "species": species,
            "breeds": breeds,
            "match_counts": counts,
            "limitations": limitations,
            "truncated": any(count > per_species_limit for count in counts.values()),
        }

    def search_breeds(
        self,
        species: str,
        max_weight_kg: float | None = None,
        energy_level: int | None = None,
        max_shedding: int | None = None,
        apartment_friendly: int | None = None,
        hypoallergenic: bool = False,
        temperament: str | None = None

    ) -> list[Breed]:
        """
        Search breeds using optional lifestyle filters.

        Input:
            species: "cat" or "dog"
            max_weight_kg: Maximum breed weight in kg.
            energy_level: Energy level (low, medium, high)(1-5).
            max_shedding: Maximum shedding rating (1-5).
            apartment_friendly: Apartment suitability rating (1-5).
            hypoallergenic: True to filter for hypoallergenic breeds.
            temperament: Desired temperament.

        Output:
            List of matching Breed objects.
        """
        # Validate weight
        if max_weight_kg is not None:
            if (
                isinstance(max_weight_kg, bool)
                or not isinstance(max_weight_kg, (int, float))
                or not 0 < max_weight_kg < float("inf")
            ):
                raise ValueError("max_weight_kg must be a positive finite number")


        # Validate energy level
        if energy_level is not None:
            if (
                isinstance(energy_level, bool)
                or not isinstance(energy_level, int)
                or not 1 <= energy_level <= 5
            ):
                raise ValueError("energy_level must be an integer between 1 and 5")

        # Validate hypoallergenic
        if not isinstance(hypoallergenic, bool):
            raise ValueError("hypoallergenic must be a boolean")
        # Validate temperament
        if temperament is not None and not isinstance(temperament, str):
            raise ValueError("temperament must be a string")

        # Validate rating filters
        for field_name, value in {
            "max_shedding": max_shedding,
            "apartment_friendly": apartment_friendly
        }.items():
            if value is not None:
                if (
                    isinstance(value, bool)
                    or not isinstance(value, int)
                    or not 1 <= value <= 5
                ):
                    raise ValueError(
                        f"{field_name} must be an integer between 1 and 5"
                    )

        if not isinstance(species, str):
            raise ValueError("species must be a string")
        species = species.strip().lower()
        if species not in self.providers:
            raise ValueError(f"Unsupported species: {species}")

        unsupported = [
            name for name, enabled in {
                "energy_level": energy_level is not None,
                "max_shedding": max_shedding is not None,
                "apartment_friendly": apartment_friendly is not None,
                "hypoallergenic": hypoallergenic,
            }.items() if enabled
        ]
        if species == "cat" and unsupported:
            raise UnsupportedCatFilters(unsupported)

        breeds = self.get_breeds(species)

        # Filter by weight
        if max_weight_kg is not None:
            breeds = [
                breed for breed in breeds
                if breed.weight.max_kg is not None
                and breed.weight.max_kg <= max_weight_kg
            ]

        # Filter by energy level
        if energy_level is not None:
            breeds = [
                breed for breed in breeds
                if breed.traits.energy is not None
                and breed.traits.energy <= energy_level
            ]

        # Filter by shedding
        if max_shedding is not None:
            breeds = [
                breed for breed in breeds
                if breed.traits.shedding is not None
                and breed.traits.shedding <= max_shedding
            ]

        # Filter by hypoallergenic
        if hypoallergenic:
            breeds = [
                breed for breed in breeds
                if breed.traits.hypoallergenic is True
            ]

        # Filter by temperament
        if temperament is not None:
            search_terms = [term.strip().casefold() for term in temperament.split(",")]

            def matches_temperament(breed: Breed) -> bool:
                if not breed.temperament:
                    return False

                if isinstance(breed.temperament, str):
                    breed_terms = [
                        term.strip().casefold()
                        for term in breed.temperament.split(",")
                    ]
                else:
                    breed_terms = [
                        str(term).strip().casefold()
                        for term in breed.temperament
                    ]

                return any(term in breed_terms for term in search_terms)

            breeds = [breed for breed in breeds if matches_temperament(breed)]

        # Filter by apartment suitability
        if apartment_friendly is not None:
            breeds = [
                breed for breed in breeds
                if isinstance(breed.traits.apartment_friendly, int)
                and not isinstance(breed.traits.apartment_friendly, bool)
                and breed.traits.apartment_friendly >= apartment_friendly
            ]

        return breeds



    def get_breed_info(self, species: str, name: str) -> Breed | None:
        """
        Retrieve a specific breed using the appropriate provider.
        """
        if not isinstance(name, str) or not name.strip():
            raise ValueError("Breed name cannot be empty")

        if not isinstance(species, str):
            raise ValueError("species must be a string")

        species = species.strip().lower()

        if species not in self.providers:
            raise ValueError(f"Unsupported species: {species}")

        return self.providers[species].get_breed_info(name.strip())
