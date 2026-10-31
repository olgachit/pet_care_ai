
from dataclasses import dataclass, field


@dataclass
class LifeSpan:
    """Expected lifespan range in years."""

    min_years: int | None = None
    max_years: int | None = None


@dataclass
class WeightRange:
    """Expected breed weight range in kilograms."""

    min_kg: float | None = None
    max_kg: float | None = None


@dataclass
class BreedTraits:
    """Care requirements and compatibility characteristics."""

    # Care requirements
    energy: int | None = None
    exercise_minutes: int | None = None
    grooming: int | None = None
    shedding: int | None = None

    # Compatibility
    apartment_friendly: int | bool | None = None
    good_with_children: int | None = None
    good_with_dogs: int | None = None
    good_with_cats: int | None = None
    good_with_strangers: int | None = None

    # Allergy-related information
    hypoallergenic: bool | None = None


@dataclass
class BreedImage:
    """Image information and attribution for a breed."""

    url: str
    attribution: str | None = None


@dataclass
class Breed:
    """Standardized representation of a pet breed."""

    # Identity
    source: str
    external_id: str
    species: str
    name: str

    # General information
    description: str | None = None
    temperament: list[str] = field(default_factory=list)

    # Lifespan
    lifespan: LifeSpan = field(default_factory=LifeSpan)
    weight: WeightRange = field(default_factory=WeightRange)
    traits: BreedTraits = field(default_factory=BreedTraits)
    image: BreedImage | None = None
