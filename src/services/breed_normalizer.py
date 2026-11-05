import re

def parse_lifespan(life_span: str | None) -> tuple[int | None, int | None]:
    """Convert a lifespan range into minimum and maximum years."""
    if not life_span:
        return None, None

    # Extract numbers, allowing values such as "12 - 15 years".
    numbers = re.findall(r"\d+", str(life_span))

    if len(numbers) == 2:
        return int(numbers[0]), int(numbers[1])

    return None, None

def require_keys(data: dict, required_keys: list, record_name: str) -> None:
    """Check that a dictionary contains all required keys."""
    if not isinstance(data, dict):
        raise ValueError(f"{record_name} must be a dictionary")

    missing_keys = [
        key for key in required_keys
        if key not in data
    ]

    if missing_keys:
        raise ValueError(
            f"{record_name} is missing required keys: {missing_keys}"
        )
    
def normalize_dog_breed(dog: dict) -> dict:
    """
    Convert a Dog API breed record into a Pet_Care_AI format.

    Args:
        dog (dict): Raw breed record from Dog API.

    Returns:
        dict: Normalized breed information.
    """
    require_keys(dog, ["id", "attributes"], "Dog breed record")
    attributes = dog["attributes"]
    require_keys(attributes, ["name"], "Dog breed attributes")

    traits = attributes.get("traits") or {}
    life = attributes.get("life") or {}
    coat = attributes.get("coat") or {}

    # Dog API v2 image structure
    images = attributes.get("images") or []
    first_image = images[0] if images else {}
    image_urls = first_image.get("urls") or {}

    image_url = (
        image_urls.get("medium")
        or image_urls.get("large")
        or image_urls.get("thumb")
        or first_image.get("url")
    )

    return {
        "external_id": dog["id"],
        "species": "dog",
        "name": attributes["name"],
        "description": attributes.get("description"),

        "lifespan_min": life.get("min"),
        "lifespan_max": life.get("max"),

        "energy": traits.get("energy"),
        "grooming": traits.get("grooming"),
        "shedding": traits.get("shedding"),
        "exercise_minutes": traits.get("exercise_minutes"),

        "apartment_friendly": traits.get("apartment_friendly"),
        "good_with_children": traits.get("good_with_children"),
        "good_with_dogs": traits.get("good_with_dogs"),
        "good_with_cats": None,
        "good_with_strangers": traits.get("good_with_strangers"),

        "hypoallergenic": attributes.get("hypoallergenic"),
        "temperament": traits.get("temperament"),

        "breed_group": None,
        "coat_type": coat.get("type"),
        "coat_length": coat.get("length"),
        "coat_colors": coat.get("colors"),

        "image_url": image_url,
        "image_attribution": first_image.get("attribution"),
        "source": "dogapi"
    }


def normalize_cat_breed(cat: dict) -> dict:
    """
    Convert a Cat API breed record into a Pet_Care_AI format.

    Args:
        cat (dict): Raw breed record from Cat API.

    Returns:
        dict: Normalized breed information.
    """
    require_keys(cat, ["id", "name"], "Cat breed record")

    lifespan_min, lifespan_max = parse_lifespan(cat.get("life_span"))

    return {
        "external_id": cat["id"],
        "species": "cat",
        "name": cat["name"],
        "description": cat.get("description"),

        "lifespan_min": lifespan_min,
        "lifespan_max": lifespan_max,

        "energy": cat.get("energy_level"),
        "exercise_minutes": None,
        "grooming": cat.get("grooming"),
        "shedding": cat.get("shedding_level"),

        "apartment_friendly": (
            5 if cat.get("indoor") is True
            else 1 if cat.get("indoor") is False
            else None
        ),
        "good_with_children": cat.get("child_friendly"),
        "good_with_dogs": cat.get("dog_friendly"),
        "good_with_cats": cat.get("cat_friendly"),
        "good_with_strangers": cat.get("stranger_friendly"),

        "hypoallergenic": cat.get("hypoallergenic"),
        "temperament": [
            item.strip()
            for item in (cat.get("temperament") or "").split(",")
            if item.strip()
        ],

        "breed_group": cat.get("breed_group"),
        "coat_type": None,
        "coat_length": None,  # Not explicitly provided in this response
        "coat_colors": None,

        "image_url": (cat.get("image") or {}).get("url"),
        "image_attribution": None,
        "source": "thecatapi"
    }
