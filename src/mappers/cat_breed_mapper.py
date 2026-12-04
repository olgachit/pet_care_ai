import re
import pandas as pd

from src.models.breed import Breed, BreedImage, BreedTraits, LifeSpan, WeightRange

CAT_TRAITS = pd.read_csv("resources/cat_traits.csv")
CAT_TRAITS["id"] = CAT_TRAITS["id"].astype(str).str.strip().str.lower()
CAT_TRAITS_LOOKUP = CAT_TRAITS.set_index("id").to_dict("index")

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

    traits_data = CAT_TRAITS_LOOKUP.get(breed_id.strip().lower(), {})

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

        traits = BreedTraits(
            energy=traits_data.get("energy"),
            exercise_minutes=None,
            grooming=traits_data.get("grooming"),
            shedding=traits_data.get("shedding"),
            apartment_friendly=traits_data.get("apartment_friendly"),
            good_with_children=traits_data.get("good_with_children"),
            good_with_dogs=traits_data.get("good_with_dogs"),
            good_with_cats=traits_data.get("good_with_cats"),
            good_with_strangers=traits_data.get("good_with_strangers"),
            hypoallergenic=bool(traits_data.get("hypoallergenic", 0))
        ),

        image=image
    )
