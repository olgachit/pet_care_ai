def normalize_dog_breed(dog: dict) -> dict:
    """
    Convert a Dog API breed record into a Pet_Care_AI format.

    Args:
        dog (dict): Raw breed record from Dog API.

    Returns:
        dict: Normalized breed information.
    """
    attributes = dog["attributes"]
    traits = attributes.get("traits") or {}
    life = attributes.get("life") or {}

    return {
        "external_id": dog["id"],
        "species": "dog",
        "name": attributes["name"],
        "description": attributes.get("description"),
        "lifespan_min": life.get("min"),
        "lifespan_max": life.get("max"),
        "energy": traits.get("energy"),
        "grooming": traits.get("grooming"),
        "exercise_minutes": traits.get("exercise_minutes"),
        "apartment_friendly": traits.get("apartment_friendly"),
        "good_with_children": traits.get("good_with_children"),
        "image_url": (
            attributes["images"][0].get("url")
            if attributes.get("images") else None
        ),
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
    return {
        "external_id": cat["id"],
        "species": "cat",
        "name": cat["name"],
        "description": cat.get("description"),
        "lifespan_min": None,
        "lifespan_max": None,
        "energy": None,
        "grooming": None,
        "exercise_minutes": None,
        "apartment_friendly": None,
        "good_with_children": None,
        "image_url": (cat.get("image") or {}).get("url"),
        "source": "thecatapi"
    }


def parse_lifespan(life_span: str) -> tuple:
    """Convert a lifespan range into minimum and maximum years."""
    if not life_span:
        return None, None

    parts = life_span.replace(" ", "").split("-")

    if len(parts) == 2:
        return int(parts[0]), int(parts[1])

    return None, None
