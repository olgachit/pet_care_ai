def parse_lifespan(life_span: str) -> tuple:
    """Convert a lifespan range into minimum and maximum years."""
    if not life_span:
        return None, None

    parts = str(life_span).replace(" ", "").replace("–", "-").split("-")

    if len(parts) == 2:
        return int(parts[0]), int(parts[1])

    return None, None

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
        "shedding": traits.get("shedding"),
        "exercise_minutes": traits.get("exercise_minutes"),

        "apartment_friendly": traits.get("apartment_friendly"),
        "good_with_children": traits.get("good_with_children"),
        "good_with_dogs": traits.get("good_with_dogs"),
        "good_with_strangers": traits.get("good_with_strangers"),

        "hypoallergenic": attributes.get("hypoallergenic"),
        "temperament": traits.get("temperament"),
        "coat_type": coat.get("type"),
        "coat_length": coat.get("length"),
        "coat_colors": coat.get("colors"),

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

        "apartment_friendly": cat.get("indoor"),
        "good_with_children": cat.get("child_friendly"),
        "good_with_dogs": cat.get("dog_friendly"),
        "good_with_cats": cat.get("cat_friendly"),
        "good_with_strangers": cat.get("stranger_friendly"),

        "hypoallergenic": cat.get("hypoallergenic"),
        "temperament": cat.get("temperament"),
        "coat_type": cat.get("breed_group"),
        "coat_length": None,  # Not explicitly provided in this response
        "coat_colors": None,

        "image_url": (cat.get("image") or {}).get("url"),
        "source": "thecatapi"
    }
