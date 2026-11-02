# Pet Care — Data Pipeline & Design Patterns

> **Important Notes**
>
> - This document describes the current Pet Care architecture, data flow, design patterns, and LangChain tools.
> - **Implemented:** Cat/Dog API integration, Providers, Mappers, standardized Breed models, BreedService, and three LangChain tools.
> - **Pending:** Qwen AI Agent integration.
> - **Database:** No SQLite is currently used. Breed information comes directly from external APIs.
> - **Diagrams:** Some diagrams illustrate conceptual relationships or planned interactions rather than fully implemented end-to-end execution.

## Table of Contents

1. [Data Pipeline Overview](#1-data-pipeline-overview) — High-level flow from external APIs to the AI agent.
2. [Detailed Data Pipeline](#2-detailed-data-pipeline) — Components and responsibilities across the application layers.
3. [Design Patterns & OOP Principles](#3-design-patterns--oop-principles) — Architecture decisions and component relationships.
   - [Adapter Design Pattern](#adapter-design-pattern) — Common interface for different APIs.
   - [Mapper — Data Normalization](#mapper--data-normalization) — Converting raw JSON into standardized Breed objects.
   - [Breed Model — Composition](#breed-model--composition) — Organizing breed attributes using has-a relationships.
   - [Complete Architecture Integration Diagram](#optional--complete-architecture-integration-diagram) *(Optional)* — Combined view of the main components.
4. [Sequence Diagram — Breed Search](#4-sequence-diagram--breed-search) — Order of calls and returned data during a breed search.
   - [Example Interaction](#example-interaction) — Practical example of searching for suitable dogs.
5. [Implementation Status](#5-implementation-status) — Completed features, pending work, and known limitations.
6. [LangChain Tools](#5-langchain-tools) — Installation, tool inputs, usage examples, and teammate integration.

---

## 1. Data Pipeline Overview

This diagram provides a high-level overview of how breed information flows through Pet Care, from external APIs to the Qwen AI Agent. Each layer has a specific responsibility, including retrieving data, normalizing it, filtering breeds, and exposing functionality through LangChain tools.

```mermaid
flowchart TD
    A["External APIs<br/>Cat API / Dog API"]
    B["API Clients<br/>Fetch raw JSON"]
    C["Breed Providers<br/>Retrieve and coordinate mapping"]
    D["Breed Mappers<br/>Normalize API data"]
    E["Breed Objects<br/>Standardized pet information"]
    F["BreedService<br/>Centralized retrieval and filtering"]
    G["LangChain Tools<br/>Search, breed info, care plan"]
    H["Qwen AI Agent<br/>(Team integration)"]

    A --> B
    B --> C
    C --> D
    D --> E
    E -->|Returned to provider| C
    C --> F
    F --> G
    G --> H
```

## 2. Detailed Data Pipeline

This diagram expands the data pipeline into five main layers. The API clients retrieve either complete breed catalogues or individual breed records. Providers coordinate the API-specific retrieval process, and Mappers convert the raw records into standardized `Breed` objects. The Service Layer handles breed searches, individual breed lookups, and care plans, while LangChain tools expose these operations to the planned AI agent.

```mermaid
flowchart TB
    subgraph API["1. External APIs & API Clients"]
        direction LR
        CAT["The Cat API"] --> CA["cat_api.py<br/>
        get_cat_breeds()
        search_cat_breeds(name)"]
        DOG["The Dog API"] --> DA["dog_api.py<br/>
        get_dog_breeds(limit, page)
        search_dog_breed(breed_name)"]
    end

    subgraph PROVIDERS["2. Provider & Mapper Layer"]
        direction LR
        CP["CatBreedProvider<br/>
        get_breeds()
        get_breed_info(name)
        map_cat_breed()"]
        DP["DogBreedProvider<br/>
        get_breeds()
        get_breed_info(name)
        map_dog_breed()"]
    end

    subgraph MODEL["3. Standardized Breed Data"]
        B["Breed Objects<br/>Breed · LifeSpan · WeightRange<br/>BreedTraits · BreedImage"]
    end

    subgraph SERVICE["4. Service Layer"]
        BS["BreedService"]
        SEARCH["search_breeds()"]
        INFO["get_breed_info()"]
        CARE["care_plan_service.py<br/>create_care_plan()"]

        BS --- SEARCH
        BS --- INFO
        CARE -->|uses| INFO
    end

    subgraph TOOLS["5. LangChain Tools"]
        direction LR
        T1["search_pets_tool"]
        T2["get_breed_info_tool"]
        T3["create_care_plan_tool"]
    end

    AGENT["Qwen AI Agent<br/>(Planned integration)"]

    CA --> CP
    DA --> DP

    CP --> B
    DP --> B

    B --> BS

    SEARCH -.-> T1
    INFO -.-> T2
    CARE -.-> T3

    T1 -.-> AGENT
    T2 -.-> AGENT
    T3 -.-> AGENT
```

## 3. Design Patterns & OOP Principles

Our Pet Care architecture uses design patterns and OOP principles to separate responsibilities, reduce dependencies between components, and make the system easier to maintain and extend.

Each pattern addresses a different part of the application, from integrating external APIs to organizing standardized breed information.

| Pattern / Principle | Implementation | Purpose |
|---|---|---|
| **Adapter Pattern** | `CatBreedProvider`, `DogBreedProvider` | Adapt different API retrieval mechanisms to the common `BreedProvider` interface, supporting both full breed lists (`list[Breed]`) and individual breed lookups (`Breed | None`). |
| **Facade Pattern** | `BreedService` | Provides a centralized interface for retrieving, searching, and filtering breeds while hiding Provider details. |
| **Mapper** | `cat_breed_mapper.py`, `dog_breed_mapper.py` | Transform API-specific JSON data into standardized Breed objects. Mappers handle both individual breed records and lists of breed records. |
| **Composition (Has-a)** | `Breed` contains `LifeSpan`, `WeightRange`, `BreedTraits`, `BreedImage` | Organizes related breed attributes into smaller objects rather than placing everything directly inside `Breed`. |
| **Abstraction (ABC)** | `BreedProvider` | Defines the common `get_breeds()` and `get_breed_info(name)` contract that concrete Providers must implement. |
| **Separation of Concerns** | `care_plan_service.py` | Keeps care checklist generation separate from API retrieval, data normalization, and breed filtering. |

## Adapter Design Pattern

The Adapter Pattern allows `BreedService` to retrieve cat and dog information through the same `BreedProvider` interface, even though the external APIs have different request methods, response formats, and pagination mechanisms.

In our implementation, the Provider classes act as Adapters. They coordinate API-specific retrieval for both complete breed lists and individual breed lookups. They then use the appropriate Mapper to convert the raw API responses into standardized Breed objects before returning the results to the Service layer.

**Adapter Pattern roles:**

- **Client:** `BreedService` — requests breed information through the common interface.
- **Target:** `BreedProvider` — defines the abstract `get_breeds()` and `get_breed_info(name)` method expected by the Client.
- **Adapters:** `CatBreedProvider`, `DogBreedProvider` — implement the Target interface, retrieve full breed lists or individual breed records through their respective API functions, and use Mappers to convert the raw API data into standardized Breed objects.
- **Adaptees:** `cat_api.py`, `dog_api.py` — provide API-specific functions that retrieve raw data.

### Class Diagram

The following diagram shows how the Adapter Pattern is organized. `BreedService` depends on the common `BreedProvider` abstraction rather than handling each external API directly.

Both concrete Providers implement `get_breeds()` and `get_breed_info(name)`, allowing the Service to retrieve either complete breed lists or individual breed information through a consistent interface, regardless of the original API.

```mermaid
classDiagram
    direction TB

    class BreedService {
        <<Client>>
        -providers: dict
        +get_breeds(species) list~Breed~
        +search_breeds(species, filters) list~Breed~
        +get_breed_info(species, name) Breed
    }

    class BreedProvider {
        <<Target - Abstract>>
        +get_breeds() list~Breed~
        +get_breed_info(name)
    }

    class CatBreedProvider {
        <<Adapter>>
        +get_breeds() list~Breed~
        +get_breed_info(name)
    }

    class DogBreedProvider {
        <<Adapter>>
        +get_breeds() list~Breed~
        +get_breed_info(name)
    }

    class CatAPI {
        <<Adaptee - Module>>
        +get_cat_breeds() list
        +search_cat_breeds(name) list
    }

    class DogAPI {
        <<Adaptee - Module>>
        +get_dog_breeds(limit, page) dict
        +search_dog_breed(breed_name) dict
    }

    BreedService --> BreedProvider : uses

    BreedProvider <|-- CatBreedProvider
    BreedProvider <|-- DogBreedProvider

    CatBreedProvider --> CatAPI : calls
    DogBreedProvider --> DogAPI : calls
```

**Note:** `CatAPI` and `DogAPI` represent the actual `cat_api.py` and `dog_api.py` modules, not Python classes. The Providers also use their respective Mappers to convert raw API data into standardized `Breed` objects.

### Mapper — Data Normalization

The Mapper is responsible for converting external API data into our application's standardized `Breed` model.

The Cat and Dog APIs return different JSON structures. For example, the Cat API represents lifespan as a string such as `"14 - 17"`, while the Dog API provides separate minimum and maximum values.

Each Mapper handles its source-specific format and creates an instance of the same `Breed` class defined in `src/models/breed.py`.

The Mapper does not retrieve data from the API directly. Instead, the corresponding Provider calls it after retrieving the raw records.

```mermaid
classDiagram
    direction TB

    class CatBreedProvider {
        <<Caller>>
        +get_breeds() list~Breed~
        +get_breed_info(name)
    }

    class DogBreedProvider {
        <<Caller>>
        +get_breeds() list~Breed~
        +get_breed_info(name)
    }

    class CatBreedMapper {
        <<Mapper - Module>>
        +map_cat_breed(raw) Breed
        +parse_lifespan(value) LifeSpan
        +parse_weight(value) WeightRange
    }

    class DogBreedMapper {
        <<Mapper - Module>>
        +map_dog_breed(raw) Breed
        +parse_dog_weight(attributes) WeightRange
    }

    class Breed {
        <<Standardized Model>>
        +name: str
        +species: str
        +lifespan: LifeSpan
        +weight: WeightRange
        +traits: BreedTraits
        +image: BreedImage
    }

    CatBreedProvider --> CatBreedMapper : calls
    DogBreedProvider --> DogBreedMapper : calls

    CatBreedMapper ..> Breed : creates
    DogBreedMapper ..> Breed : creates

    CatBreedProvider ..> Breed : collects and returns
    DogBreedProvider ..> Breed : collects and returns
```

**Key relationships:**

- **Provider → Mapper:** Passes raw API records to the appropriate mapping function.
- **Mapper → Breed:** Converts the fields and values into the standardized structure and creates a `Breed` object.
- **Provider → Breed:** Collects the mapped objects, and returns :
    - `list[Breed]` 
    - a single Breed if found, or None if no matching breed exists to the Service Layer.

**Important:** Both Mappers return exactly the same Python object type (`Breed`), but the values may differ depending on the source API. Missing attributes are preserved as `None` rather than invented.

**Note:** `CatBreedMapper` and `DogBreedMapper` represent Python modules containing mapping functions, not actual classes. Each Mapper converts one raw API record into one Breed object. The Provider uses these mapping functions and returns either a list[Breed] through get_breeds() or a single Breed (or None if no match is found) through get_breed_info(name).

### Breed Model — Composition

The standardized `Breed` model uses **Composition (has-a relationships)** to organize related breed information.

Instead of defining all attributes directly inside `Breed`, we use smaller dataclasses such as `LifeSpan`, `WeightRange`, `BreedTraits`, and `BreedImage`.

For example, a `Breed` object has a `LifeSpan` object containing `min_years` and `max_years`. This keeps the model organized and allows both Mappers to create objects following the same structure.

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

**Composition relationships:**

- `Breed` contains one `LifeSpan` object.
- `Breed` contains one `WeightRange` object.
- `Breed` contains one `BreedTraits` object.
- `Breed` may contain one `BreedImage` object.

The `Breed` class defines the standardized data structure, while the Mappers are responsible for creating and populating these objects.

For missing attributes, our dataclasses use default values such as `None`. This ensures that Cat and Dog breeds have the same structure even when their available information differs.

## Optional — Complete Architecture Integration Diagram

The previous diagrams explain individual patterns and responsibilities. This optional diagram combines them to show how the main components work together in the Pet Care architecture.

`BreedService` acts as the Facade and uses the common `BreedProvider` interface. The Provider Adapters retrieve raw records through their API clients, call the appropriate Mappers, and collect the resulting standardized `Breed` objects.

The objects are then returned to `BreedService`, where they can be searched, filtered, or retrieved by name.

```mermaid
classDiagram
    direction TB

    class BreedService {
        <<Facade>>
        +get_breeds(species) list~Breed~
        +search_breeds(species, filters) list~Breed~
        +get_breed_info(species, name) Breed
    }

    class BreedProvider {
        <<Target - Abstract>>
        +get_breeds() list~Breed~
        +get_breed_info(name)
    }

    class CatBreedProvider {
        <<Adapter>>
        +get_breeds() list~Breed~
        +get_breed_info(name)
    }

    class DogBreedProvider {
        <<Adapter>>
        +get_breeds() list~Breed~
        +get_breed_info(name)
    }

    class CatAPI {
        <<Adaptee - Module>>
        +get_cat_breeds() list
        +search_cat_breeds(name) list
    }

    class DogAPI {
        <<Adaptee - Module>>
        +get_dog_breeds(limit, page) dict
        +search_dog_breeds(breed_name) list
    }

    class CatBreedMapper {
        <<Mapper - Module>>
        +map_cat_breed(raw) Breed
        +parse_lifespan(value) LifeSpan
        +parse_weight(value) WeightRange
    }

    class DogBreedMapper {
        <<Mapper - Module>>
        +map_dog_breed(raw) Breed
        +parse_dog_weight(attributes) WeightRange
    }

    class Breed {
        <<Standardized Model>>
        +source: str
        +external_id: str
        +species: str
        +name: str
        +lifespan: LifeSpan
        +weight: WeightRange
        +traits: BreedTraits
        +image: BreedImage
    }

    BreedService --> BreedProvider : uses

    BreedProvider <|-- CatBreedProvider
    BreedProvider <|-- DogBreedProvider

    CatBreedProvider --> CatAPI : fetches raw data
    DogBreedProvider --> DogAPI : fetches raw data

    CatBreedProvider --> CatBreedMapper : calls
    DogBreedProvider --> DogBreedMapper : calls

    CatBreedMapper ..> Breed : creates
    DogBreedMapper ..> Breed : creates

    CatBreedProvider ..> Breed : returns list
    DogBreedProvider ..> Breed : returns list
```

### Key Architectural Relationships

- **Adapter Pattern:** The Providers implement the common `BreedProvider` interface and hide differences in API retrieval, including Dog API pagination.
- **Mapper:** Converts API-specific data into standardized `Breed` objects without exposing raw JSON structures to the Service layer.
- **Standardized Model:** The shared `Breed` class defines a consistent representation for cat and dog breed information.
- **Composition:** The `Breed` model groups related information into nested objects such as `LifeSpan`, `WeightRange`, and `BreedTraits`.
- **Facade Pattern:** `BreedService` provides a centralized interface for retrieving, searching, and filtering breed information.

**Note:** `CatAPI`, `DogAPI`, `CatBreedMapper`, and `DogBreedMapper` represent Python modules, not actual classes. This is a conceptual UML diagram combining class relationships and module dependencies.

## 4. Sequence Diagram — Breed Search

This sequence diagram shows how the components communicate during a breed search. Unlike the data pipeline diagrams, it focuses on the **order of function calls and returned data**. It also demonstrates how the Adapter Pattern allows the Service to use either the Cat or Dog Provider through the same interface.

```mermaid
sequenceDiagram
    autonumber

    actor User
    participant Agent as Qwen Agent
    participant Tool as search_pets_tool
    participant Service as BreedService
    participant Cat as CatBreedProvider
    participant Dog as DogBreedProvider
    participant CatAPI as Cat API
    participant DogAPI as Dog API
    participant Mapper as Breed Mapper

    User->>Agent: Search for suitable pet breeds
    Agent->>Tool: search_pets_tool(species, filters)
    Tool->>Service: search_breeds(species, filters)

    alt Species is cat
        Service->>Cat: get_breeds()
        Cat->>CatAPI: get_cat_breeds()
        CatAPI-->>Cat: Raw cat records
        Cat->>Mapper: map_cat_breed(raw)
        Mapper-->>Cat: Breed objects
        Cat-->>Service: list[Breed]

    else Species is dog
        Service->>Dog: get_breeds()

        loop Fetch all pages
            Dog->>DogAPI: get_dog_breeds(limit, page)
            DogAPI-->>Dog: Raw dog records
            Dog->>Mapper: map_dog_breed(raw)
            Mapper-->>Dog: Breed objects
        end

        Dog-->>Service: list[Breed]
    end

    Note over Service: Apply requested filters

    Service-->>Tool: Matching Breed objects
    Tool-->>Agent: List of breed dictionaries
    Agent-->>User: Present matching breeds
```

---

## Example Interaction

The following diagram illustrates how `search_pets_tool` retrieves and filters breed information.

For example, when a user requests small, low-shedding dogs, the tool calls `BreedService`, which retrieves normalized breeds through `DogBreedProvider`. The Service applies the requested filters, and the matching results are returned through the LangChain tool for the AI agent to explain.

```mermaid
sequenceDiagram
    autonumber

    actor User
    participant Agent as Qwen Agent
    participant Tool as search_pets_tool
    participant Service as BreedService
    participant Provider as DogBreedProvider
    participant API as Dog API
    participant Mapper as DogBreedMapper

    User->>Agent: Find small, low-shedding dogs
    Agent->>Tool: species="dog", max_weight_kg=15, max_shedding=2

    Tool->>Service: search_breeds(...)
    Service->>Provider: get_breeds()

    loop Fetch all pages
        Provider->>API: get_dog_breeds(limit, page)
        API-->>Provider: Raw JSON records
        Provider->>Mapper: map_dog_breed(raw)
        Mapper-->>Provider: Breed objects
    end

    Provider-->>Service: list[Breed]
    Note over Service: Apply weight and shedding filters

    Service-->>Tool: Matching Breed objects
    Tool-->>Agent: Breed dictionaries
    Agent-->>User: Explain matching breeds
```

## 5. Implementation Status

| Component | Status |
|---|---|
| Cat API integration | Completed — 107 breeds |
| Dog API integration and pagination | Completed — 283 breeds |
| Shared `Breed` model | Implemented |
| Cat and Dog mappers | Implemented |
| Provider adapters and interface | Implemented |
| `BreedService` facade | Implemented |
| Weight normalization | Implemented |
| Basic data-quality checks | Completed |
| Search and filtering | Implemented |
| `search_pets_tool` | Implemented and tested |
| `get_breed_info_tool` | Implemented and tested |
| `create_care_plan_tool` | Implemented and tested |
| LangChain tool execution | Tested locally |
| Qwen agent integration | Pending |
| Diet estimation | Sprint 2 |

**Current catalog:** 390 normalized breed records (107 cats, 283 dogs) at the time of testing.

**Known limitations:** The Cat API responses lack structured care and compatibility ratings. Seven cat records contain malformed weight data. One dog record is missing most numerical traits. Missing data is preserved rather than estimated.

---

## 5. LangChain Tools

The following tools are ready to use. You do not need to interact with API clients, mappers, providers, or `BreedService` directly.

### Installation

From the project root, install the required dependencies:

```bash
pip install -r requirements.txt
```

In Google Colab, clone the repository, enter its root directory, and run:

```python
%pip install -r requirements.txt
```

Make sure the required `CAT_API_KEY` is configured through the runtime's environment or Colab Secrets before calling the tools.

### Import available tools

```python
from src.tools.breed_tools import (
    search_pets_tool,
    get_breed_info_tool,
    create_care_plan_tool
)

# Tools available for LangChain agent registration
pet_tools = [
    search_pets_tool,
    get_breed_info_tool,
    create_care_plan_tool
]
```

### Tool 1 — `search_pets_tool`

Searches cat or dog breeds using optional lifestyle filters.

**Input parameters**

| Parameter | Type | Description |
|---|---|---|
| `species` | `str` | `"cat"` or `"dog"` (required) |
| `max_weight_kg` | `float` | Maximum breed weight in kilograms |
| `max_exercise_minutes` | `int` | Maximum daily exercise requirement |
| `max_shedding` | `int` | Maximum shedding rating (1–5) |
| `min_apartment_rating` | `int` | Minimum apartment suitability rating (1–5) |

All filters except `species` are optional.

```python
results = search_pets_tool.invoke({
    "species": "dog",
    "max_weight_kg": 15,
    "max_exercise_minutes": 60,
    "max_shedding": 2,
    "min_apartment_rating": 4
})

print(f"Matches: {len(results)}")
print(results[:3])
```

**Output:** List of dictionaries containing breed IDs, names, species, weights, exercise needs, shedding, and apartment ratings.

Search filters use AND logic. Breeds with missing values are excluded when the corresponding filter is specified.

### Tool 2 — `get_breed_info_tool`

Retrieves information about a specific breed.

**Input parameters**

| Parameter | Type | Description |
|---|---|---|
| `species` | `str` | `"cat"` or `"dog"` |
| `name` | `str` | Exact breed name, case-insensitive |

```python
result = get_breed_info_tool.invoke({
    "species": "dog",
    "name": "Affenpinscher"
})

print(result)
```

**Output:** Dictionary containing the breed's description, temperament, lifespan, weight, available traits, and image information.

Returns `status="not_found"` if the breed is unavailable.

### Tool 3 — `create_care_plan_tool`

Creates a basic adoption preparation checklist for a selected breed.

**Input parameters**

| Parameter | Type | Description |
|---|---|---|
| `species` | `str` | `"cat"` or `"dog"` |
| `breed_name` | `str` | Exact breed name, case-insensitive |

```python
result = create_care_plan_tool.invoke({
    "species": "dog",
    "breed_name": "Affenpinscher"
})

print(result["checklist"])
```

**Output:** Checklist containing housing, food, equipment, grooming, exercise, and veterinary preparation.

The checklist is a general preparation guide, not an individualized veterinary care plan.

### Registering tools with the agent

All three functions are LangChain-compatible tools.

```python
pet_tools = [
    search_pets_tool,
    get_breed_info_tool,
    create_care_plan_tool
]
```

Pass `pet_tools` to the team's LangChain agent configuration or tool-binding mechanism.

Tool execution can be tested without Qwen by using `.invoke()` directly.

### Reliability and Speed

- **Current fetching:** Full breed-list searches retrieve the selected species' breed catalogue from the external API. The Cat API returns all breeds in one request, while the Dog API requires multiple requests, fetching 20 breeds per page. Individual breed lookups use targeted API functions (search_cat_breeds() or search_dog_breed()) to retrieve a specific breed without fetching the complete catalogue.

- **Potential improvement:** Store breeds in an internal database and refresh them periodically to reduce API calls and improve speed and reliability.
