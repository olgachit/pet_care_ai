# Pet Care — Data Pipeline & Design Patterns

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

This diagram expands the data pipeline into five main layers. The API clients fetch raw information, Providers coordinate retrieval and mapping, and Mappers convert records into standardized `Breed` objects. The Service Layer handles breed searches and care plans, while LangChain tools expose these operations to the planned AI agent.

```mermaid
flowchart TB
    subgraph API["1. External APIs & API Clients"]
        direction LR
        CAT["The Cat API"] --> CA["cat_api.py<br/>get_cat_breeds()"]
        DOG["The Dog API"] --> DA["dog_api.py<br/>get_dog_breeds(limit, page)"]
    end

    subgraph PROVIDERS["2. Provider & Mapper Layer"]
        direction LR
        CP["CatBreedProvider<br/>map_cat_breed()"]
        DP["DogBreedProvider<br/>map_dog_breed()"]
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

## 3. Design Patterns

Our architecture uses several design patterns and OOP principles to separate responsibilities and make the application easier to maintain and extend.

| Pattern / Principle | Implementation | Purpose |
|---|---|---|
| Adapter | `CatBreedProvider`, `DogBreedProvider` | Common interface across APIs |
| Facade | `BreedService` | Centralized breed retrieval and filtering |
| Mapper | `map_cat_breed()`, `map_dog_breed()` | Convert raw JSON into standardized `Breed` objects |
| Composition | `Breed`, `LifeSpan`, `WeightRange`, `BreedTraits`, `BreedImage` | Group related breed information |
| Abstract Base Class | `BreedProvider` | Define the `get_breeds()` contract |
| Service separation | `CarePlanService` functionality | Separate care checklist logic from breed retrieval |

## Adapter Design Pattern

The Adapter Pattern allows `BreedService` to work with different external APIs through a common `BreedProvider` interface.

- **Client:** `BreedService` — uses the common interface.
- **Target:** `BreedProvider` — defines the abstract `get_breeds()` method.
- **Adapters:** `CatBreedProvider`, `DogBreedProvider` — adapt API-specific retrieval and return standardized `Breed` objects.
- **Adaptees:** `cat_api.py`, `dog_api.py` — provide API-specific functions that fetch raw data.

### Class Diagram

The class diagram illustrates how the Adapter Pattern is implemented in Pet Care. `BreedService` communicates through the abstract `BreedProvider` interface, while `CatBreedProvider` and `DogBreedProvider` adapt their respective API clients. This hides API-specific differences from the Service Layer.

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
    }

    class CatBreedProvider {
        <<Adapter>>
        +get_breeds() list~Breed~
    }

    class DogBreedProvider {
        <<Adapter>>
        +get_breeds() list~Breed~
    }

    class CatAPI {
        <<Adaptee - Module>>
        +get_cat_breeds() list
    }

    class DogAPI {
        <<Adaptee - Module>>
        +get_dog_breeds(limit, page) dict
    }

    BreedService --> BreedProvider : uses

    BreedProvider <|-- CatBreedProvider
    BreedProvider <|-- DogBreedProvider

    CatBreedProvider --> CatAPI : calls
    DogBreedProvider --> DogAPI : calls
```

**Note:** `CatAPI` and `DogAPI` represent the actual `cat_api.py` and `dog_api.py` modules, not Python classes. The Providers also use their respective Mappers to convert raw API data into standardized `Breed` objects.

### Breed Model — Composition

This diagram illustrates the **Composition (has-a) relationship** in our standardized data model. A `Breed` object contains smaller objects such as `LifeSpan`, `WeightRange`, and `BreedTraits` to organize related attributes. Both Cat and Dog Mappers create objects using this same structure, even when some attribute values are missing.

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
| Qwen agent integration | Teammates / Pending |
| Diet estimation | Sprint 2 |

**Current catalog:** 390 normalized breed records (107 cats, 283 dogs) at the time of testing.

**Known limitations:** The Cat API responses lack structured care and compatibility ratings. Seven cat records contain malformed weight data. One dog record is missing most numerical traits. Missing data is preserved rather than estimated.

---

## 5. Sequence Diagram — Breed Search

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

### Notes for integration

- Tools retrieve breed profiles from external APIs; they do not search a SQLite database or live adoption listings.
- API access requires internet connectivity and the appropriate credentials.
- `search_pets_tool` returns all matching records; callers should consider limiting results before including them in an LLM context.
- Numerical compatibility filters currently work best for dogs because equivalent cat ratings are unavailable.
- Repeated tool calls currently retrieve API data again; caching can be added later.
- Qwen agent configuration and orchestration are handled separately by the team.

**Tool interface:** LangChain tools → Python services → normalized breed records. Teammates only need the imports, input parameters, and `.invoke()` examples above.
