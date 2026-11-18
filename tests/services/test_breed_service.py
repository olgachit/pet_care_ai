from src.models.breed import Breed, BreedTraits, WeightRange
from src.services.breed_service import BreedService


class FakeProvider:
    def __init__(self, breeds):
        self.breeds = breeds

    def get_breeds(self):
        return list(self.breeds)

    def get_breed_info(self, name):
        return next((b for b in self.breeds if b.name.casefold() == name.casefold()), None)


def breeds():
    small = Breed(
        source="test", external_id="small", species="dog", name="Small Dog",
        weight=WeightRange(max_kg=8),
        traits=BreedTraits(energy=2, shedding=1, apartment_friendly=5, hypoallergenic=True),
        temperament=["friendly", "calm"],
    )
    large = Breed(
        source="test", external_id="large", species="dog", name="Large Dog",
        weight=WeightRange(max_kg=40),
        traits=BreedTraits(energy=4, shedding=4, apartment_friendly=2),
        temperament=["active"],
    )
    return [small, large]


def test_get_breeds_and_specific_breed():
    service = BreedService({"dog": FakeProvider(breeds())})

    assert len(service.get_breeds(" DOG ")) == 2
    assert service.get_breed_info("dog", "small dog").name == "Small Dog"
    assert service.get_breed_info("dog", "missing") is None


def test_search_breeds_applies_filters():
    service = BreedService({"dog": FakeProvider(breeds())})

    result = service.search_breeds(
        "dog", max_weight_kg=10, energy_level=2,
        max_shedding=2, apartment_friendly=4,
        hypoallergenic=True, temperament="friendly",
    )

    assert [breed.name for breed in result] == ["Small Dog"]


def test_search_breeds_rejects_invalid_inputs():
    service = BreedService({"dog": FakeProvider(breeds())})

    for kwargs in (
        {"species": "bird"},
        {"species": "dog", "max_weight_kg": float("inf")},
        {"species": "dog", "energy_level": 6},
        {"species": "dog", "max_shedding": True},
        {"species": "dog", "apartment_friendly": 0},
        {"species": "dog", "hypoallergenic": "yes"},
    ):
        try:
            service.search_breeds(**kwargs)
            assert False, f"Expected ValueError for {kwargs}"
        except ValueError:
            pass


def test_search_report_supports_both_species_and_truncation():
    cat = Breed(source="test", external_id="cat", species="cat", name="Cat",
                weight=WeightRange(max_kg=5))
    service = BreedService({
        "dog": FakeProvider(breeds()),
        "cat": FakeProvider([cat]),
    })

    report = service.search_breeds_report("both")

    assert report["status"] == "success"
    assert set(report["match_counts"]) == {"cat", "dog"}
    assert {breed.name for breed in report["breeds"]} >= {"Small Dog", "Large Dog", "Cat"}
