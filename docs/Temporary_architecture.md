# Pet Care — Data Pipeline & Design Patterns

## 1. Data Pipeline Overview

```mermaid
flowchart TD
    A["External APIs<br/>Cat API / Dog API"]
    B["API Clients<br/>Fetch raw JSON"]
    C["Breed Providers<br/>Retrieve and coordinate mapping"]
    D["Breed Mappers<br/>Normalize API data"]
    E["Breed Objects<br/>Standardized pet information"]
    F["BreedService<br/>Centralized access"]
    G["Search Functions / LangChain Tools<br/>(Planned)"]
    H["Qwen AI Agent<br/>(Planned)"]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> C
    C --> F
    F --> G
    G --> H
```

## 2. Detailed Data Pipeline

```mermaid
flowchart TD
    CAT["The Cat API"] --> CA["cat_api.py<br/>get_cat_breeds()"]
    DOG["The Dog API"] --> DA["dog_api.py<br/>get_dog_breeds(limit, page)"]

    CA --> CP["CatBreedProvider"]
    DA --> DP["DogBreedProvider"]

    CP --> CM["cat_breed_mapper.py<br/>map_cat_breed()"]
    DP --> DM["dog_breed_mapper.py<br/>map_dog_breed()"]

    CM --> CB["list of Cat Breed objects"]
    DM --> DB["list of Dog Breed objects"]

    CB --> CP
    DB --> DP

    CP --> BS["BreedService"]
    DP --> BS

    BS --> APP["Application / AI Tools"]
```

## 3. Design Patterns

| Pattern / Principle | Implementation | Purpose |
|---|---|---|
| Adapter | `CatBreedProvider`, `DogBreedProvider` | Standard interface for different APIs |
| Facade | `BreedService` | Single entry point for breed information |
| Mapper | `map_cat_breed()`, `map_dog_breed()` | Raw JSON to standardized `Breed` objects |
| Composition | `Breed`, `LifeSpan`, `WeightRange`, `BreedTraits`, `BreedImage` | Group related information |
| Abstract Base Class | `BreedProvider` | Common `get_breeds()` contract |

### Provider Architecture — Adapter and Facade

```mermaid
classDiagram
    class BreedProvider {
        <<abstract>>
        +get_breeds() list~Breed~
    }

    class CatBreedProvider {
        +get_breeds() list~Breed~
    }

    class DogBreedProvider {
        +get_breeds() list~Breed~
    }

    class BreedService {
        -providers: dict
        +get_breeds(species) list~Breed~
    }

    BreedProvider <|-- CatBreedProvider
    BreedProvider <|-- DogBreedProvider

    BreedService --> BreedProvider : uses
```

### Breed Model — Composition

```mermaid
classDiagram
    class Breed {
        +source: str
        +external_id: str
        +species: str
        +name: str
        +description: str?
        +temperament: list
    }

    class LifeSpan {
        +min_years: int?
        +max_years: int?
    }

    class WeightRange {
        +min_kg: float?
        +max_kg: float?
    }

    class BreedTraits {
        +energy: int?
        +exercise_minutes: int?
        +grooming: int?
        +shedding: int?
        +apartment_friendly
        +good_with_children
        +good_with_dogs
        +good_with_cats
        +good_with_strangers
        +hypoallergenic
    }

    class BreedImage {
        +url: str
        +attribution: str?
    }

    Breed "1" *-- "1" LifeSpan
    Breed "1" *-- "1" WeightRange
    Breed "1" *-- "1" BreedTraits
    Breed "1" *-- "0..1" BreedImage
```

## 4. Implementation Status

| Component | Status |
|---|---|
| Cat API integration | Completed — 107 breeds |
| Dog API integration and pagination | Completed — 283 breeds |
| `Breed` model | Implemented |
| Cat and Dog mappers | Implemented |
| Provider adapters | Implemented |
| `BreedProvider` interface | Implemented |
| `BreedService` facade | Implemented |
| Basic data-quality checks | Completed |
| Search and filtering | Planned |
| LangChain / Qwen integration | Planned |

**Current total:** 390 normalized breed records.

**Design principle:** API clients retrieve data, mappers standardize it, providers coordinate retrieval and mapping, and `BreedService` exposes a consistent interface to the application.
