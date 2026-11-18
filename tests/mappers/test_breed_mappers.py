import pytest

from src.mappers.dog_breed_mapper import map_dog_breed, parse_dog_weight
from src.mappers.cat_breed_mapper import map_cat_breed, parse_lifespan, parse_weight


def dog_raw():
    return {
        "id": "dog-1",
        "attributes": {
            "name": "Beagle",
            "description": "Friendly",
            "male_weight": {"min": 10, "max": 12},
            "female_weight": {"min": 9, "max": 11},
            "life": {"min": 10, "max": 15},
            "traits": {
                "temperament": ["friendly", "curious"],
                "energy": 4,
                "shedding": 3,
            },
            "hypoallergenic": False,
            "images": [{"medium": "https://example.test/beagle.jpg", "attribution": {"author": "Test"}}],
        },
    }


def test_dog_mapper_normalizes_fields():
    breed = map_dog_breed(dog_raw())

    assert breed.source == "dogapi"
    assert breed.name == "Beagle"
    assert breed.weight.min_kg == 9
    assert breed.weight.max_kg == 12
    assert breed.traits.hypoallergenic is False
    assert breed.image.url.endswith("beagle.jpg")


@pytest.mark.parametrize("raw", [None, {}, {"id": "x", "attributes": []}])
def test_dog_mapper_rejects_invalid_records(raw):
    with pytest.raises(ValueError):
        map_dog_breed(raw)


def test_dog_weight_handles_missing_invalid_ranges():
    assert parse_dog_weight({}).min_kg is None
    assert parse_dog_weight({"male_weight": {"min": 20, "max": 10}}).max_kg is None


def test_cat_mapper_normalizes_fields():
    breed = map_cat_breed({
        "id": "bengal",
        "name": "Bengal",
        "description": "Active",
        "temperament": "Alert, energetic",
        "life_span": "12-16",
        "weight": {"metric": "3.6-5.4"},
        "image": {"url": "https://example.test/cat.jpg"},
    })

    assert breed.source == "thecatapi"
    assert breed.temperament == ["Alert", "energetic"]
    assert breed.lifespan == breed.lifespan
    assert breed.lifespan.min_years == 12
    assert breed.lifespan.max_years == 16
    assert breed.weight.min_kg == 3.6
    assert breed.weight.max_kg == 5.4


@pytest.mark.parametrize(
    ("lifespan", "expected"),
    [(None, (None, None)), ("bad", (None, None)), ("20-10", (None, None)), ("12-16", (12, 16))],
)
def test_parse_lifespan(lifespan, expected):
    result = parse_lifespan(lifespan)
    assert (result.min_years, result.max_years) == expected


@pytest.mark.parametrize(
    ("weight", "expected"),
    [(None, (None, None)), ("bad", (None, None)), ("0-5", (None, None)), ("3.6-5.4", (3.6, 5.4))],
)
def test_parse_weight(weight, expected):
    result = parse_weight(weight)
    assert (result.min_kg, result.max_kg) == expected
