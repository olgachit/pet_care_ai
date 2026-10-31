# Pet Care — Data Model and Pipeline

## 1. Overview

pet_care_ai uses a structured SQLite database to store normalized pet breed profiles retrieved from two external APIs:

- **Dog API v2:** https://dogapi.dog/docs/api-v2
- **The Cat API:** https://docs.thecatapi.com/

The database supports breed searches, compatibility evaluation, welfare requirements, and LangChain tool calling.

**Design principles:**
- Use a unified breed schema for dogs and cats.
- Separate breed identity, characteristics, images, and welfare requirements.
- Preserve source information and external identifiers.
- Store unavailable attributes as `NULL`.
- Keep data retrieval, transformation, and persistence in separate Python modules.

## 2. Entity Relationship Diagram

```mermaid
erDiagram
    PET_BREEDS ||--o| BREED_TRAITS : has
    PET_BREEDS ||--o{ PET_IMAGES : has
    PET_BREEDS ||--o{ WELFARE_REQUIREMENTS : has
    DATA_SOURCES ||--o{ PET_BREEDS : provides
    DATA_SOURCES ||--o{ WELFARE_REQUIREMENTS : supports

    PET_BREEDS {
        int id PK
        string external_id
        int source_id FK
        string species
        string name
        text description
        text temperament
        int lifespan_min
        int lifespan_max
        float weight_min_kg
        float weight_max_kg
        float height_min_cm
        float height_max_cm
    }

    BREED_TRAITS {
        int id PK
        int breed_id FK
        int energy
        int grooming
        int shedding
        int barking
        int trainability
        int apartment_friendly
        int good_with_children
        int good_with_dogs
        int exercise_minutes
        boolean hypoallergenic
    }

    PET_IMAGES {
        int id PK
        int breed_id FK
        string image_url
        string thumbnail_url
        string author
        string license
        string license_url
    }

    WELFARE_REQUIREMENTS {
        int id PK
        int breed_id FK
        int source_id FK
        string category
        text requirement
        string severity
    }

    DATA_SOURCES {
        int id PK
        string provider
        string source_url
        datetime retrieved_at
    }
```

**Relationships:**

| Relationship | Cardinality |
|---|---|
| `PET_BREEDS` → `BREED_TRAITS` | 1 : 0..1 |
| `PET_BREEDS` → `PET_IMAGES` | 1 : N |
| `PET_BREEDS` → `WELFARE_REQUIREMENTS` | 1 : N |
| `DATA_SOURCES` → `PET_BREEDS` | 1 : N |
| `DATA_SOURCES` → `WELFARE_REQUIREMENTS` | 1 : N |

For Sprint 1, welfare requirements are associated with breeds. Future versions may introduce species-level rules shared across breeds.

## 3. API Data Pipeline

```mermaid
flowchart TD
    dog["Dog API v2"]:::api --> dogfetch["get_dog_breeds()"]:::process
    cat["The Cat API"]:::api --> catfetch["get_cat_breeds() / search_cat_breeds()"]:::process

    dogfetch --> rawdog["Raw Dog JSON"]:::data
    catfetch --> rawcat["Raw Cat JSON"]:::data

    rawdog --> dognormal["normalize_dog_breed()"]:::process
    rawcat --> catnormal["normalize_cat_breed()"]:::process

    dognormal --> schema["Unified pet_care_ai Breed Schema"]:::data
    catnormal --> schema

    schema --> validate["Validate and transform fields"]:::process
    validate --> database[("SQLite pet_care_ai Database")]:::data

    database --> queries["Database query functions"]:::process
    queries --> tools["LangChain database tools"]:::process
    tools --> agent["Qwen AI Agent"]:::model
    agent --> result["Compatibility explanation"]:::output

    classDef api fill:#e1f5fe,stroke:#0288d1,color:#15324a;
    classDef process fill:#fff3e0,stroke:#ef6c00,color:#4b2b0a;
    classDef data fill:#e8f5e9,stroke:#388e3c,color:#17391e;
    classDef model fill:#f3e5f5,stroke:#8e24aa,color:#4a235a;
    classDef output fill:#e8f5e9,stroke:#388e3c,color:#17391e;
```

The intended production workflow retrieves breed records from SQLite. External APIs are primarily used for initial imports and data updates.

## 4. API-to-Database Field Mapping

### 4.1 Dog API

| Original API field | Database field | Table |
|---|---|---|
| `id` | `external_id` | `pet_breeds` |
| `attributes.name` | `name` | `pet_breeds` |
| `attributes.description` | `description` | `pet_breeds` |
| `attributes.traits.temperament` | `temperament` | `pet_breeds` |
| `attributes.life.min/max` | `lifespan_min/max` | `pet_breeds` |
| `attributes.male_weight`, `female_weight` | `weight_min_kg/max_kg` | `pet_breeds` |
| `attributes.male_height`, `female_height` | `height_min_cm/max_cm` | `pet_breeds` |
| `attributes.traits.energy` | `energy` | `breed_traits` |
| `attributes.traits.grooming` | `grooming` | `breed_traits` |
| `attributes.traits.shedding` | `shedding` | `breed_traits` |
| `attributes.traits.barking` | `barking` | `breed_traits` |
| `attributes.traits.trainability` | `trainability` | `breed_traits` |
| `attributes.traits.apartment_friendly` | `apartment_friendly` | `breed_traits` |
| `attributes.traits.good_with_children` | `good_with_children` | `breed_traits` |
| `attributes.traits.good_with_dogs` | `good_with_dogs` | `breed_traits` |
| `attributes.traits.exercise_minutes` | `exercise_minutes` | `breed_traits` |
| `attributes.hypoallergenic` | `hypoallergenic` | `breed_traits` |
| `attributes.images[]` | URL and attribution | `pet_images` |

For physical ranges, minimum and maximum values across male and female records require a defined transformation rule.

### 4.2 Cat API

| Original API field | Database field | Table |
|---|---|---|
| `id` | `external_id` | `pet_breeds` |
| `name` | `name` | `pet_breeds` |
| `description` | `description` | `pet_breeds` |
| `temperament` | `temperament` | `pet_breeds` |
| `life_span` | `lifespan_min/max` | `pet_breeds` |
| `weight.metric` | `weight_min_kg/max_kg` | `pet_breeds` |
| `height.metric` | `height_min_cm/max_cm` | `pet_breeds` |
| `image.url` | `image_url` | `pet_images` |

The free Cat API response does not include numeric compatibility traits such as energy, grooming, or child friendliness. These remain `NULL` until supported by verified additional data.

## 5. Normalization

Both APIs use different JSON structures. Normalization converts their records into a shared format before database insertion.

**Example normalized record:**

```json
{
  "external_id": "abys",
  "species": "cat",
  "name": "Abyssinian",
  "description": "Medium-sized, elegant cat...",
  "lifespan_min": 14,
  "lifespan_max": 17,
  "energy": null,
  "grooming": null,
  "exercise_minutes": null,
  "apartment_friendly": null,
  "good_with_children": null,
  "image_url": "https://cdn2.thecatapi.com/images/KWdLHmOqc.jpg",
  "source": "thecatapi"
}
```

This represents the **target format**, not the current complete implementation.

### Python modules

| File | Responsibility |
|---|---|
| `src/apis/dog_api.py` | Fetch dog breed JSON |
| `src/apis/cat_api.py` | Fetch and search cat breed JSON |
| `src/services/breed_normalizer.py` | Normalize both API response formats |
| `src/database/connection.py` | SQLite connection and initialization |
| `src/database/queries.py` | Database search and filtering |
| `src/database/import_dogs.py` | Import normalized dog records |
| `src/tools/database_tool.py` | Expose queries as LangChain tools |

## 6. Implementation Status

| Component | Status |
|---|---|
| Dog API connection | Tested |
| Dog breed JSON inspection | Completed |
| Cat API connection | Tested — 107 breeds returned |
| Cat breed search | Tested |
| Cat JSON inspection | Completed |
| `normalize_dog_breed()` | Basic version tested |
| `normalize_cat_breed()` | Basic version tested |
| `parse_lifespan()` | Implemented; verification pending |
| Complete field normalization | Pending |
| SQLite schema implementation | Pending |
| API-to-database import | Pending |
| LangChain database tool | Pending |
| Qwen integration | Pending |

## 7. Future Extensions

- **Compatibility engine:** Rule-based scoring using breed characteristics and verified welfare requirements.
- **RAG:** Retrieval of relevant passages from trusted animal-welfare documentation, with source references.
- **MCP:** Standardized access to existing database, API, and retrieval tools.
- **Streamlit:** Display recommendations, breed profiles, images, and explanations.

The database schema should support these features without requiring them during Sprint 1.

## 8. Next Steps

1. Complete normalization of both API response formats.
2. Parse lifespan, weight, height, and temperament into the agreed format.
3. Finalize SQLite schema and constraints.
4. Implement import and database search functions.
5. Expose database queries through LangChain tools.
6. Test database retrieval and tool calling independently before Qwen integration.
