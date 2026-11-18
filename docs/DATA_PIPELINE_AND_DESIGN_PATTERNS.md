# PetCare AI — Data Pipeline and Design Patterns

PetCare AI combines external breed APIs, a local Cat trait dataset, and an approved-source resource-search service. Provider and service layers prepare structured results for LangChain tools. The Groq agent discovers three tools through MCP and retains adoption-checklist generation as a local tool.

## Table of Contents

1. [Data Pipeline Overview](#1-data-pipeline-overview)
2. [Detailed Data Pipeline](#2-detailed-data-pipeline)
3. [Design Patterns and OOP Principles](#3-design-patterns-and-oop-principles)
   - [Adapter Design Pattern](#adapter-design-pattern)
   - [Mapper — Data Normalization](#mapper--data-normalization)
   - [Breed Model — Composition](#breed-model--composition)
   - [Complete Architecture Integration Diagram](#complete-architecture-integration-diagram)
4. [Sequence Diagram — Breed Search](#4-sequence-diagram--breed-search)
5. [Implementation Status](#5-implementation-status)
6. [LangChain Tools](#6-langchain-tools)

## 1. Data Pipeline Overview

The breed pipeline retrieves records, normalizes them into `Breed` objects, caches collections, and applies requested filters. Cat traits are supplemented from a local CSV rather than supplied solely by the Cat API. A separate Tavily pipeline returns selected web resources as normalized dictionaries rather than `Breed` objects.

```mermaid
flowchart TD
    API[Cat and Dog APIs] --> Clients[HTTP API clients]
    Clients --> Providers[Real breed providers]
    Providers --> Mappers[Cat and Dog mapper functions]
    CSV[resources/cat_traits.csv] -->|ID-based enrichment| Mappers
    Mappers --> Model[Breed objects]
    Model --> Cache[Process-local Caching Proxy]
    Cache --> Service[BreedService: filtering and lookup]
    Service --> BreedTools[LangChain breed tools]
    BreedTools --> Server[MCP server wrappers]
    Server --> Client[MCP client and adapted tools]
    Client --> Agent[Groq/Qwen agent]
    Tavily[Tavily Search API] --> Resource[Resource provider and service]
    Resource --> ResourceTool[LangChain resource-search tool]
    ResourceTool --> Server
    Care[Local adoption-checklist tool] --> Agent
    Service -->|Optional breed enrichment| Care
    Agent --> UI[Streamlit response]
```

Arrows show returned information. A cache hit bypasses external fetching and mapping. The agent's model requests remain separate from MCP tool execution: the application invokes MCP tools and sends their results back to Groq.

## 2. Detailed Data Pipeline

### 2.1 API clients

| Client module | Operations | Returned data |
|---|---|---|
| [cat_api.py](../src/apis/cat_api.py) | `get_cat_breeds()`, `search_cat_breeds(name)` | Raw Cat dictionaries in a list |
| [dog_api.py](../src/apis/dog_api.py) | `get_dog_breeds(limit, page)`, `search_dog_breed(name)` | Page dictionary or a matching raw record/`None` |

The Cat API client uses `CAT_API_KEY`, checks list/record structure, and validates required `id` and `name` keys. The Dog API client validates page inputs and the `data` list for catalogue requests. Requests use a 20-second timeout and raise for unsuccessful HTTP responses.

Catalogue retrieval and individual API search functions remain available. However, default application named lookups pass through the caching proxy and search its full normalized collection rather than call those targeted endpoints.

### 2.2 Provider adapters

`CatBreedProvider` and `DogBreedProvider` implement `BreedProvider.get_breeds()` and `get_breed_info(name)`.

The Cat provider maps the returned list. The Dog provider fetches pages of 20 records until a page is empty or shorter than the requested limit, maps each page, and combines its results. Their direct named-lookup methods apply exact case-insensitive matching after the relevant API search.

The providers coordinate fetching and mapping; they do not perform lifestyle filtering. Default `BreedService` instances access these real providers through shared caching proxies.

### 2.3 Mapping and Cat trait enrichment

Each mapper converts one raw record into one `Breed` object. Providers apply mapping over collections.

| Source | Mapping responsibility |
|---|---|
| Dog API | Read nested attributes, combine valid male/female weight ranges, copy lifespan/traits, normalize optional image information |
| Cat API | Read identity/description/temperament, parse lifespan and metric weight strings, normalize optional image |
| Cat trait CSV | Match normalized breed ID and populate additional Cat `BreedTraits` fields |

[cat_breed_mapper.py](../src/mappers/cat_breed_mapper.py) reads `resources/cat_traits.csv` through pandas at module import, normalizes its ID column, and builds an ID-indexed lookup. `map_cat_breed()` joins that lookup using the API breed ID.

The CSV supplies energy, grooming, shedding, apartment suitability, child/dog/cat/stranger compatibility, and hypoallergenic values. Cat `exercise_minutes` remains explicitly `None`.

```mermaid
flowchart LR
    A[Cat API record] --> B[Validate ID and name]
    B --> C[Parse basic API fields]
    D[Cat trait CSV loaded at import] --> E[Lookup by normalized breed ID]
    B --> E
    C --> F[Create Breed object]
    E --> G[Create BreedTraits]
    G --> F
```

The inspected CSV contains 107 unique IDs. Each of its eight numeric rating columns has 25 blank cells. The hypoallergenic column uses `0` and `1`. These are local dataset observations, not a fresh API catalogue count or proof of the dataset's provenance.

**Current data-quality constraints:** CSV blanks pass through pandas as `NaN`; the mapper does not normalize them to `None`. The apartment-rating column loads as floats, while its service filter requires an integer, so the current CSV-derived apartment values are excluded by that check. Hypoallergenic values load as integers and are not converted to booleans; numeric `1` does not satisfy the allergy filter's strict `is True` check. These type mismatches were reproduced with a controlled mapped record without API requests. Dataclass annotations do not perform runtime coercion.

The file is read using a relative path, so the working directory must allow `resources/cat_traits.csv` to resolve. CSV changes are not reloaded by ordinary breed-cache expiry. The `Breed.source` label remains `thecatapi`, even when traits were supplemented locally; there is no separate field-level provenance record.

### 2.4 Domain model and caching

`Breed` contains identity, description, temperament, lifespan, weight, traits, and an optional image. The same structure is used for both species.

`CachedBreedProvider` stores normalized lists for up to one hour by default, validates lifetime configuration, synchronizes access, and returns deep copies. Exact named lookup searches the cached list. Cache state is shared across default services in one Python process, not across processes.

The implementation and MCP process boundary are documented in [CACHING_DOCUMENTATION.md](CACHING_DOCUMENTATION.md).

### 2.5 Breed service and reports

`BreedService` selects the provider, validates arguments, and applies filters:

| Argument | Matching rule |
|---|---|
| `max_weight_kg` | Known maximum breed weight at or below the requested limit |
| `energy_level` | Known energy rating at or below the requested limit |
| `max_shedding` | Known shedding rating at or below the requested limit |
| `apartment_friendly` | Integer suitability rating at or above the requested minimum |
| `hypoallergenic=True` | Trait value must be exactly boolean `True` |
| `temperament` | At least one comma-separated term exactly matches a temperament item, ignoring case |

Different filters combine with AND logic. Temperament alternatives use OR logic. Unknown values are excluded by the corresponding checks; unnormalized CSV `NaN` values generally fail numeric comparisons, and apartment filtering additionally requires an integer value.

`search_breeds_report()` accepts `cat`, `dog`, or `both`, with `any` as an alias for `both`. Combined searches run the selected species sequentially and reserve up to ten returned records per species; single-species reports return up to twenty.

The current report contains `status`, `species`, `breeds`, `match_counts`, `limitations`, and `truncated`. Status is `success` or `no_matches`, counts precede truncation, and `limitations` is currently always empty. The earlier predefined unsupported-Cat exception and partial-result behavior have been removed. Cat filters now operate on available mapped traits, including the CSV supplement.

Upstream failures propagate rather than becoming a successful empty report. Report ordering follows provider order, not an overall suitability score.

### 2.6 Adoption-checklist service

`create_care_plan()` generates a general Cat/Dog adoption checklist without external retrieval when no breed is supplied. With a breed, it calls `BreedService.get_breed_info()` and may add available exercise minutes. A missing breed retains the general checklist; an upstream exception still propagates.

This tool remains local to the Groq application process. Its optional breed lookup therefore uses that process's cache rather than the MCP server's cache.

### 2.7 Approved-source resource pipeline

`TavilyResourceProvider` sends a validated query to the Tavily Search API using `TAVILY_API_KEY`, basic search depth, and restricted approved domains. It supports one to five requested results.

`PetCareResourceService` selects domains by species, topic, and jurisdiction. It then accepts only HTTP/HTTPS results from approved domains/subdomains, normalizes URLs, removes duplicates, and returns title, source, URL, summary, and optional metadata placeholders.

Configured sources are `ruokavirasto.fi`, `avma.org`, `pdsa.org.uk`, `icatcare.org`, and `merckvetmanual.com`. Finnish legal/welfare requests use Ruokavirasto only. Other jurisdictions' legal/welfare requests raise an error because no jurisdiction-specific source is configured.

Resource results do not become `Breed` objects and are not stored in the breed cache. `language` and `last_updated` are currently `None`; these fields are not inferred from retrieved text. Approved-domain restrictions control source selection but do not automatically verify every statement in a page.

## 3. Design Patterns and OOP Principles

| Pattern or principle | Implementation | Responsibility |
|---|---|---|
| Adapter | Cat and Dog providers behind `BreedProvider` | Hide API-specific fetching and pagination |
| Proxy | `CachedBreedProvider` | Add reusable caching without changing the provider contract |
| Facade | `BreedService` | Centralize retrieval, filtering, and report generation |
| Mapper | Cat/Dog mapping modules | Convert source records into domain objects |
| Composition | Nested dataclasses in `Breed` | Group related attributes |
| Abstraction and polymorphism | `BreedProvider` ABC and implementations | Let services depend on one retrieval contract |
| Dependency injection | Provider/cache/service constructors | Supply production implementations or controlled test doubles |
| Separation of concerns | Care-plan and resource services | Keep checklist generation and web-source policy distinct from breed retrieval |

### Adapter Design Pattern

`BreedService` uses `BreedProvider` rather than handling source JSON itself. Concrete providers adapt the Cat list response and Dog paginated response to a common interface. The resource provider is a separate abstraction and does not inherit the breed interface.

```mermaid
classDiagram
    class BreedService
    class BreedProvider {
        <<abstract>>
        +get_breeds()
        +get_breed_info(name)
    }
    class CachedBreedProvider
    class CatBreedProvider
    class DogBreedProvider
    class CatAPI {
        <<module>>
    }
    class DogAPI {
        <<module>>
    }
    BreedService --> BreedProvider : uses
    BreedProvider <|-- CachedBreedProvider
    BreedProvider <|-- CatBreedProvider
    BreedProvider <|-- DogBreedProvider
    CachedBreedProvider --> BreedProvider : wraps
    CatBreedProvider ..> CatAPI : calls
    DogBreedProvider ..> DogAPI : calls
```

`CatAPI` and `DogAPI` denote function modules, not actual classes. The proxy implements the same interface as the provider adapters but has a different responsibility: reuse rather than source-format adaptation.

### Mapper — Data Normalization

```mermaid
classDiagram
    class CatBreedProvider
    class DogBreedProvider
    class CatMapper {
        <<module>>
        +map_cat_breed(raw)
        +parse_lifespan(value)
        +parse_weight(value)
    }
    class DogMapper {
        <<module>>
        +map_dog_breed(raw)
        +parse_dog_weight(attributes)
    }
    class CatTraitsCSV {
        <<dataset>>
    }
    class Breed
    CatBreedProvider ..> CatMapper : maps each record
    DogBreedProvider ..> DogMapper : maps each record
    CatMapper ..> CatTraitsCSV : joins by breed ID
    CatMapper ..> Breed : creates
    DogMapper ..> Breed : creates
```

The mapper modules contain functions rather than mapper classes. Validation and parsing establish a common shape, but the current CSV path does not fully normalize missing values or booleans. Normalized structure and complete data-quality validation are therefore distinct concerns.

### Breed Model — Composition

```mermaid
classDiagram
    class Breed {
        +source
        +external_id
        +species
        +name
        +description
        +temperament
    }
    class LifeSpan {
        +min_years
        +max_years
    }
    class WeightRange {
        +min_kg
        +max_kg
    }
    class BreedTraits {
        +energy
        +exercise_minutes
        +grooming
        +shedding
        +apartment_friendly
        +good_with_children
        +good_with_dogs
        +good_with_cats
        +good_with_strangers
        +hypoallergenic
    }
    class BreedImage {
        +url
        +attribution
    }
    Breed "1" *-- "1" LifeSpan
    Breed "1" *-- "1" WeightRange
    Breed "1" *-- "1" BreedTraits
    Breed "1" *-- "0..1" BreedImage
```

Defaults allow incomplete records to retain the same object structure. Temperament and weight are separate from `BreedTraits`. `None` represents unknown values where assigned; CSV `NaN` is a separate representation currently present in enriched data.

### Complete Architecture Integration Diagram

```mermaid
flowchart TD
    Agent[Groq agent registry] -->|Async invocation| MCP[MCP client and server tools]
    Agent -->|Local invocation| Care[create_care_plan_tool]
    MCP --> BT[Existing LangChain breed tools]
    BT --> BS[BreedService facade]
    Care --> CS[Care-plan service]
    CS -->|Optional breed lookup| BS
    BS --> CP[Caching Proxy]
    CP -->|Miss or expiry| PA[Provider adapters]
    PA --> AC[API clients]
    PA --> MP[Mapper functions]
    AC -->|Raw records| PA
    CSV[Cat trait CSV] --> MP
    MP --> B[Breed dataclasses]
    B --> PA
    PA -->|Normalized list| CP
    MCP --> RT[Resource-search tool]
    RT --> RS[Resource service]
    RS --> TP[Tavily provider]
```

Components inside the MCP server and those used locally have separate instances and memory. Shared class definitions do not imply shared caches across these processes.

## 4. Sequence Diagram — Breed Search

```mermaid
sequenceDiagram
    actor User
    participant UI as Streamlit
    participant Agent as Groq agent
    participant Client as MCP client
    participant Server as PetCare MCP server
    participant Tool as search_pets_tool
    participant Service as BreedService
    participant Cache as Server cache proxy
    participant Provider as Real breed provider
    participant Mapper as Mapper and optional Cat CSV

    User->>UI: Find suitable breeds
    UI->>Agent: Question and bounded context
    Note over Agent,Client: Open MCP context and discover tools
    Agent->>Client: Model-selected search_pets_mcp arguments
    Client->>Server: MCP tool invocation
    Server->>Tool: invoke(arguments)
    Tool->>Service: search_breeds_report()
    Service->>Cache: get_breeds() for selected species
    alt Cache missing or expired
        Cache->>Provider: get_breeds()
        Note over Provider: Retrieve API records and paginate Dogs
        Provider->>Mapper: Map each record
        Mapper-->>Provider: Breed objects
        Provider-->>Cache: Complete collection
    else Cache fresh
        Note over Cache: No source retrieval
    end
    Cache-->>Service: Protected copy
    Note over Service: Apply filters and count matches
    Service-->>Tool: Report with Breed objects
    Tool-->>Server: Report with breed dictionaries
    Server-->>Client: MCP result
    Client-->>Agent: Adapted tool result
    Note over Agent: Compact model-facing copy and generate answer
    Agent-->>UI: Final answer
    UI-->>User: Display response
```

For `both`, the service evaluates Cat and Dog separately before combining the report. For a Dog request with `max_weight_kg=15` and `max_shedding=2`, both conditions must pass. For Cat search, the same rating filters now use the local CSV-derived traits where present rather than a fixed unsupported-species guard.

## 5. Implementation Status

| Component | Current implementation |
|---|---|
| Cat/Dog APIs and provider adapters | Implemented |
| Shared model and mappers | Implemented; Cat mapper also joins local CSV traits |
| Breed caching and Streamlit preloading | Implemented; process-local scope |
| Search and combined-species reports | Implemented; `success`/`no_matches`, empty limitations list |
| Breed search and information via MCP | Implemented in client/server and Groq registry |
| Local adoption checklist | Implemented; optional cached breed lookup |
| Tavily approved-source search via MCP | Implemented; not breed-cached |
| Function tests | Organized under provider, service, tool, agent, and MCP test directories |

### Current limitations and integration requirements

- CSV provenance is not encoded in field-level source metadata. Some ratings are missing and are not converted from pandas `NaN` to `None`; boolean normalization also requires care as described above.
- The search tool docstring and Groq search description still say Cat ratings are unavailable. This conflicts with the merged CSV enrichment and removed service guard. Documentation describes the implemented service behavior; these tool-description inconsistencies remain in code.
- CSV loading requires the project-root-relative resource path. Pandas is imported directly by the mapper but is not explicitly listed in `requirements.txt`.
- The resource tool constructs its service at module import. Because `src.tools` imports that tool, `TAVILY_API_KEY` is currently needed when the tool package initializes, even for a breed-only import.
- The MCP server configures a file handler at `src/mcp_logs/mcp_server.log` without creating its parent directory. That directory must exist for the current startup path. The documentation update does not create it.
- The Groq runner opens a new adapter context per agent invocation. Streamlit preload does not warm the server-process cache; reuse across chat turns must not be assumed.
- A genuine external API failure is not converted into `no_matches`. A supported search can nevertheless be empty because individual values are missing.

No live catalogue totals or end-to-end success rates are asserted here. Earlier counts and timing logs are historical observations rather than verification of the merged MCP pipeline.

## 6. LangChain Tools

### Available operations and execution routes

| LangChain operation | Groq route | Purpose |
|---|---|---|
| `search_pets_tool` | MCP `search_pets_mcp` | Search/filter breed records |
| `get_breed_info_tool` | MCP `get_breed_info_mcp` | Exact named-breed information |
| `create_care_plan_tool` | Local | General adoption preparation with optional breed details |
| `search_pet_care_resources` | MCP `search_pet_care_resources_mcp` | Supporting material from approved sources |

`PET_TOOLS` contains all four LangChain operations. The Groq runner does not simply register that list: it discovers three tools from the MCP server, combines them with the one local care-plan tool, and builds Groq-compatible schemas. MCP operations use `.ainvoke()`; the local tool uses `.invoke()`.

### Breed search inputs

| Parameter | Meaning |
|---|---|
| `species="both"` | Cat, Dog, both; `any` aliases both in the report service |
| `hypoallergenic=False` | Enable strict boolean allergy-trait filtering when true |
| `apartment_friendly=None` | Minimum integer rating, 1–5 |
| `max_weight_kg=None` | Positive finite maximum weight |
| `max_shedding=None` | Maximum integer rating, 1–5 |
| `energy_level=None` | Maximum integer rating, 1–5 |
| `temperament=None` | Comma-separated exact temperament alternatives |

There is no `max_exercise_minutes` or `min_apartment_rating` argument in the current tool.

Example direct invocation from the repository root, with required package configuration available:

```python
from src.tools.breed_tools import search_pets_tool

report = search_pets_tool.invoke({
    "species": "dog",
    "max_weight_kg": 15,
    "max_shedding": 2,
    "apartment_friendly": 4,
})
print(report["status"])
print(report["match_counts"])
print(report["breeds"])
```

The output is a dictionary report, not a bare candidate list. The agent may compact its copy further before synthesis; that does not change the full tool result.

### Breed information and care plans

```python
from src.tools.breed_tools import get_breed_info_tool, create_care_plan_tool

information = get_breed_info_tool.invoke({"species": "dog", "name": "Affenpinscher"})
checklist = create_care_plan_tool.invoke({"species": "cat"})
```

Breed information returns source/identity, description, temperament, lifespan, weights, traits, and optional image fields, or `status="not_found"`. Care-plan `breed_name` is optional; species-only checklists require no breed fetch.

### Resource search

The resource tool accepts `query`, `species="both"`, `topic="general"`, and `jurisdiction="Finland"`. Supported topics are general, health, nutrition, behaviour, welfare, and legal. It returns normalized `results`, `result_count`, query, status, and an empty limitations list. A successful search may have zero results.

### Verification

Focused tests cover cache behavior, providers, breed reports, care plans, resource-service policy, and resource wrappers. For example:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -p no:cacheprovider tests/providers/test_breed_cache.py tests/providers/test_breed_providers.py tests/tools/test_breed_search.py tests/services/test_care_plan_service.py tests/services/test_pet_care_resource_service.py tests/tools/test_resource_tools.py
```

Documentation verification ran 77 focused offline tests across cache, preload, provider, breed-search, care-plan, and resource modules; all passed. These tests use controlled data for the selected logic and do not establish live MCP/server startup or source-data completeness. The MCP test directory includes real connection scripts that can require credentials and network access; they are separate from these focused offline checks.
