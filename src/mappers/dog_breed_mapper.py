
from src.models.breed import Breed, LifeSpan, BreedTraits, BreedImage, WeightRange


def parse_dog_weight(attributes: dict) -> WeightRange:
    """
    Combine male and female weight ranges.

    Input: Dog API attributes dictionary.
    Output: WeightRange object in kilograms.
    """
    male = attributes.get("male_weight") or {}
    female = attributes.get("female_weight") or {}

    values = []

    for weight in (male, female):
        if not isinstance(weight, dict):
            continue

        minimum = weight.get("min")
        maximum = weight.get("max")

        if (
            isinstance(minimum, (int, float))
            and not isinstance(minimum, bool)
            and isinstance(maximum, (int, float))
            and not isinstance(maximum, bool)
            and 0 < minimum <= maximum
        ):
            values.append((minimum, maximum))

    if not values:
        return WeightRange()

    return WeightRange(
        min_kg=float(min(v[0] for v in values)),
        max_kg=float(max(v[1] for v in values))
    )


def map_dog_breed(raw: dict) -> Breed:
    """
    Convert one Dog API record into a Breed object.

    Input: Raw Dog API breed dictionary.
    Output: Standardized Breed object.
    """
    # 1. Validate required structure
    if not isinstance(raw, dict):
        raise ValueError("Dog breed must be a dictionary")

    attributes = raw.get("attributes")
    breed_id = raw.get("id")

    if not isinstance(attributes, dict):
        raise ValueError("Dog breed attributes must be a dictionary")

    name = attributes.get("name")

    if not isinstance(breed_id, str) or not breed_id.strip():
        raise ValueError("Dog breed must have a valid ID")

    if not isinstance(name, str) or not name.strip():
        raise ValueError("Dog breed must have a valid name")

    # 2. Extract nested data
    life = attributes.get("life") or {}
    traits = attributes.get("traits") or {}
    images = attributes.get("images") or []

    if not isinstance(life, dict):
        raise ValueError("Dog lifespan must be a dictionary")

    if not isinstance(traits, dict):
        raise ValueError("Dog traits must be a dictionary")

    if not isinstance(images, list):
        raise ValueError("Dog images must be a list")

    # 3. Normalize temperament
    temperament = traits.get("temperament") or []

    if not isinstance(temperament, list) or not all(
        isinstance(item, str) for item in temperament
    ):
        raise ValueError("Dog temperament must be a list of strings")

    # 4. Normalize image
    image = None

    if images:
        first_image = images[0]

        if not isinstance(first_image, dict):
            raise ValueError("Dog image must be a dictionary")

        image_url = (
            first_image.get("medium")
            or first_image.get("large")
            or first_image.get("thumb")
            or first_image.get("url")
        )

        attribution = first_image.get("attribution") or {}

        if not isinstance(attribution, dict):
            raise ValueError("Dog image attribution must be a dictionary")

        if isinstance(image_url, str) and image_url.strip():
            image = BreedImage(
                url=image_url,
                attribution=attribution.get("author")
            )

    # 5. Create the shared Breed object
    return Breed(
        source="dogapi",
        external_id=breed_id,
        species="dog",
        name=name,
        description=attributes.get("description"),
        temperament=temperament,

        lifespan=LifeSpan(
            min_years=life.get("min"),
            max_years=life.get("max")
        ),

        weight=parse_dog_weight(attributes),

        # Dog API does not provide compatibility with cats.
        traits=BreedTraits(
            energy=traits.get("energy"),
            exercise_minutes=traits.get("exercise_minutes"),
            grooming=traits.get("grooming"),
            shedding=traits.get("shedding"),
            apartment_friendly=traits.get("apartment_friendly"),
            good_with_children=traits.get("good_with_children"),
            good_with_dogs=traits.get("good_with_dogs"),
            good_with_cats=None,
            good_with_strangers=traits.get("good_with_strangers"),
            hypoallergenic=attributes.get("hypoallergenic")
        ),

        image=image
    )
