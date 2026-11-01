
import re

from src.models.breed import Breed, BreedImage, BreedTraits, LifeSpan, WeightRange


def parse_lifespan(value: str | None) -> LifeSpan:
    """Convert a lifespan range such as '14-17' into a LifeSpan."""
    if not value:
        return LifeSpan()

    match = re.fullmatch(r"\s*(\d+)\s*-\s*(\d+)\s*(?:years?)?\s*", value)

    if not match:
        return LifeSpan()

    minimum, maximum = map(int, match.groups())

    if minimum > maximum:
        return LifeSpan()

    return LifeSpan(min_years=minimum, max_years=maximum)


def parse_weight(value: str | None) -> WeightRange:
    """
    Convert a weight range string into kilograms.

    Input: String such as "3.6-5.4".
    Output: WeightRange object.
    """
    if not isinstance(value, str):
        return WeightRange()

    match = re.fullmatch(
        r"\s*(\d+(?:\.\d+)?)\s*-\s*(\d+(?:\.\d+)?)\s*",
        value
    )

    if not match:
        return WeightRange()

    minimum, maximum = map(float, match.groups())

    if minimum <= 0 or minimum > maximum:
        return WeightRange()

    return WeightRange(min_kg=minimum, max_kg=maximum)


def map_cat_breed(raw: dict) -> Breed:
    """Convert one Cat API record into a Breed domain object."""
    if not isinstance(raw, dict):
        raise ValueError("Cat breed must be a dictionary")

    breed_id = raw.get("id")
    name = raw.get("name")

    if not isinstance(breed_id, str) or not breed_id.strip():
        raise ValueError("Cat breed must have a valid ID")

    if not isinstance(name, str) or not name.strip():
        raise ValueError("Cat breed must have a valid name")

    # Convert comma-separated temperament into a list.
    temperament_value = raw.get("temperament")
    temperament = []

    if isinstance(temperament_value, str):
        temperament = [
            item.strip()
            for item in temperament_value.split(",")
            if item.strip()
        ]

    # Extract an optional image.
    image = None
    image_data = raw.get("image")

    if isinstance(image_data, dict):
        url = image_data.get("url")

        if isinstance(url, str) and url.strip():
            image = BreedImage(url=url)

    return Breed(
        source="thecatapi",
        external_id=breed_id,
        species="cat",
        name=name,
        description=raw.get("description"),
        temperament=temperament,
        lifespan=parse_lifespan(raw.get("life_span")),
        weight=parse_weight(
            (raw.get("weight") or {}).get("metric")
        ),
        breed_group=raw.get("breed_group"),
        coat_type=None,
        coat_length=None,
        coat_colors=[],
        traits=BreedTraits(
            energy=raw.get("energy_level"),
            grooming=raw.get("grooming"),
            shedding=raw.get("shedding_level"),
            apartment_friendly=raw.get("indoor"),
            good_with_children=raw.get("child_friendly"),
            good_with_dogs=raw.get("dog_friendly"),
            good_with_cats=raw.get("cat_friendly"),
            good_with_strangers=raw.get("stranger_friendly"),
            hypoallergenic=raw.get("hypoallergenic"),
        ),
        
        image=image
    )
