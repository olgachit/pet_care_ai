# Development updates

## 1. Make breed searches match available API data

### First intuition

**Previously:** You ask, “Find a low-shedding cat.” The API has no Cat shedding ratings, so our tool returns no results—even though suitable cats might exist.

**Now:** The tool explains, “Cat shedding data is unavailable. We can search by weight or temperament instead.” A search for both cats and dogs can return verified Dog matches while explaining that Cats could not be checked against that requirement.

**Benefit:** Missing information no longer looks like proof that no suitable breed exists. Both-species searches also stop failing because of inconsistent species values.

### What changed and why

- Kept the Cat mapper unchanged. Your fresh notebook inspection found no tested trait ratings in any of 107 Cat records. Temperament was present in all 107. The first 20 Dog records supplied the tested traits; this does not establish coverage of every Dog page.
- Added `BreedService.search_breeds_report()`. It accepts `cat`, `dog`, or `both`; `any` is an alias for `both`. Existing single-species `search_breeds()` still returns a list.
- Unsupported Cat filters (`energy_level`, `max_shedding`, `apartment_friendly`, and enabled `hypoallergenic`) produce an explicit limitation before an API fetch. Weight and temperament searches still work. Unknown traits remain `None`; no ratings are invented.
- Changed the search tool's default from invalid `any` to `both`. Its output is now a report dictionary rather than a bare list. Its shared tool description tells both agent implementations how to explain limitations without silently dropping requirements.
- Reserved 10 result slots per species for combined searches, or 20 for a single species. Counts describe all matching records before truncation. This is a size limit, not suitability ranking.

### Connected files

| File | Role |
|---|---|
| `src/services/breed_service.py` | Reject unsupported Cat filters; combine species and report limitations |
| `src/tools/breed_tools.py` | Publish tool guidance and serialize the report for the agent |
| `tests/test_breed_search.py` | Check missing-data handling, valid filters, species aliases, limits, and tool output |
| `src/agents/groq_agent.py`, `src/agents/qwen_local_tools.py` | Existing consumers: serialize arbitrary tool results and read shared descriptions; no edits needed |

```mermaid
flowchart TD
    A[Search request] --> B{Requested species}
    B --> C[Cat: check supported filters]
    B --> D[Dog: apply existing filters]
    C -->|Unsupported criterion| E[Explicit limitation; no Cat fetch]
    C -->|Weight / temperament| F[Fetch and filter Cats]
    D --> G[Search report]
    E --> G
    F --> G
    G --> H[Agent explains verified matches and unavailable information]
```

### Reading the result

- `success`: supported search produced matches.
- `no_matches`: supported search produced no matches.
- `unsupported_filters`: Cat-only search could not evaluate the requested ratings.
- `partial`: combined search could evaluate Dogs but not Cats. Check `match_counts`: Dogs may also have zero matches.
- `breeds`: verified candidates only; unavailable criteria are never silently ignored.
- `limitations`: species, unsupported filter names, and explanation.
- `truncated`: more matches exist than the returned size limit.

Actual API exceptions still become tool errors rather than “no matches.” Specific breed lookups and care plans still require one species. Agent wording is guided by the tool description, not guaranteed by a deterministic UI message.

### Verification and notebook checks

Automated command: `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -p 'test_*.py'`. Result: **76 tests passed**, including 12 new search tests. Live API and hosted-model tests were not run for this change.

After restarting your notebook kernel and running the existing project-path setup, this check needs no network or API key:

```python
from src.tools.breed_tools import search_pets_tool

result = search_pets_tool.invoke({"species": "cat", "max_shedding": 2})
assert result["status"] == "unsupported_filters"
assert result["breeds"] == []
print(result["limitations"][0]["message"])
```

Optional live check (requires your Cat API key):

```python
result = search_pets_tool.invoke({"species": "cat", "max_weight_kg": 6})
assert result["status"] in ("success", "no_matches")
assert not result["limitations"]
assert all(b["weight_max_kg"] <= 6 for b in result["breeds"])
print(result["status"], result["match_counts"])
print([b["name"] for b in result["breeds"]])
```

This step improves correctness. Breed-data caching and its speed measurements belong to the next approved step. The personal `test.ipynb` and your existing normalizer deletion are not part of this change.


# Breed Caching — Architecture and Implementation Plan

> **Status:** Proposed design — not implemented yet.
> **Goal:** Reduce repeated Cat/Dog API requests without changing the existing data pipeline.

---

## 1. Architecture Decision Record (ADR)

### ADR-001: Introduce Caching for Breed Providers

**Context**

Currently, every breed search retrieves data from external Cat/Dog APIs, even when the same breed data was fetched previously.

For example:
- User searches for small dogs → Fetch Dog API data.
- User searches for low-shedding dogs → Fetch the same Dog API data again.

This creates unnecessary network requests and increases response time.

**Decision**

Introduce `CachedBreedProvider`, implementing the existing `BreedProvider` interface and wrapping `CatBreedProvider` or `DogBreedProvider`.

The proxy will:
- Store successfully retrieved `Breed` objects in memory.
- Return cached data when available and not expired.
- Call the real provider when data is missing or expired.
- Keep Cat and Dog caches separate.
- Use a configurable cache lifetime (initially one hour).

**Alternatives Considered**

1. Add caching directly inside each provider.
2. Create a separate caching service.
3. Use a reusable Caching Proxy.

We choose option 3 because it reuses the existing provider interface without duplicating caching logic.

**Consequences**

Advantages:
- Fewer external API requests.
- Faster repeated searches.
- Existing API clients and mappers remain unchanged.
- The same caching implementation works for Cat and Dog providers.

Trade-offs:
- Additional class and cache management.
- Cached information can become outdated.
- Cache disappears when the Python process restarts.
- Concurrent requests require synchronization.

---

## 2. Current Architecture — Before Caching

### 2.1 Overview Class Diagram

The existing architecture uses the Adapter, Facade, and Mapper patterns.

```mermaid
classDiagram
    direction TB

    class BreedTools["breed_tools.py"]
    class BreedService["BreedService — breed_service.py"]
    class BreedProvider["BreedProvider — breed_provider.py"] {
        <<abstract>>
    }
    class CatProvider["CatBreedProvider — cat_breed_provider.py"]
    class DogProvider["DogBreedProvider — dog_breed_provider.py"]
    class CatAPI["cat_api.py"]
    class DogAPI["dog_api.py"]
    class CatMapper["cat_breed_mapper.py"]
    class DogMapper["dog_breed_mapper.py"]
    class Breed["Breed — models/breed.py"]

    BreedTools ..> BreedService : calls
    BreedService --> BreedProvider : uses interface

    BreedProvider <|-- CatProvider
    BreedProvider <|-- DogProvider

    CatProvider ..> CatAPI : fetch
    DogProvider ..> DogAPI : fetch

    CatProvider ..> CatMapper : map
    DogProvider ..> DogMapper : map

    CatMapper ..> Breed : creates
    DogMapper ..> Breed : creates
```

### Responsibilities

| Component | Responsibility |
|---|---|
| `breed_tools.py` | Exposes breed operations to the AI agent |
| `BreedService` | Selects providers and filters results |
| `BreedProvider` | Defines the common interface |
| `CatBreedProvider` | Coordinates Cat API fetching and mapping |
| `DogBreedProvider` | Coordinates Dog API fetching and mapping |
| API modules | Fetch raw external data |
| Mapper modules | Convert raw JSON dictionaries into Breed objects |
| `Breed` | Standardized domain model |

### 2.2 Current Sequence Diagram

Example: User searches for small dogs.

```mermaid
sequenceDiagram
    autonumber

    actor User
    participant Agent as AI Agent
    participant Tool as breed_tools.py
    participant Service as BreedService
    participant Provider as DogBreedProvider
    participant API as dog_api.py
    participant Mapper as dog_breed_mapper.py

    User->>Agent: Find small dogs
    Agent->>Tool: Invoke search tool
    Tool->>Service: search_breeds(max_weight=10)

    Service->>Provider: get_breeds()
    Provider->>API: Fetch Dog breeds
    API-->>Provider: Raw JSON data

    Provider->>Mapper: Map raw records
    Mapper-->>Provider: Breed objects

    Provider-->>Service: List of Breed objects

    Note over Service: Filter by weight

    Service-->>Tool: Matching breeds
    Tool-->>Agent: Structured tool result
    Agent-->>User: Natural-language answer
```

**Important observation:**

Even if the next user searches for another dog characteristic, the provider fetches the data again.

This is the problem we want to solve.

---

## 3. Proposed Architecture — After Caching

We introduce only **one new class**:

`CachedBreedProvider`

It acts as a Caching Proxy between `BreedService` and the real Cat/Dog providers.

### 3.1 Updated Overview Class Diagram

```mermaid
classDiagram
    direction TB

    class BreedTools["breed_tools.py"]
    class BreedService["BreedService — breed_service.py"]
    class BreedProvider["BreedProvider — breed_provider.py"] {
        <<abstract>>
    }
    class CachedProvider["CachedBreedProvider — cached_breed_provider.py"] {
        <<caching proxy>>
    }
    class CatProvider["CatBreedProvider — cat_breed_provider.py"]
    class DogProvider["DogBreedProvider — dog_breed_provider.py"]
    class CatAPI["cat_api.py"]
    class DogAPI["dog_api.py"]
    class CatMapper["cat_breed_mapper.py"]
    class DogMapper["dog_breed_mapper.py"]
    class Breed["Breed — models/breed.py"]

    BreedTools ..> BreedService : calls

    BreedService --> BreedProvider : uses interface
    BreedService --> CachedProvider : selects proxy

    BreedProvider <|-- CachedProvider
    BreedProvider <|-- CatProvider
    BreedProvider <|-- DogProvider

    CachedProvider --> BreedProvider : wraps real provider
    CachedProvider ..> Breed : caches objects

    CatProvider ..> CatAPI : fetch
    DogProvider ..> DogAPI : fetch

    CatProvider ..> CatMapper : map
    DogProvider ..> DogMapper : map

    CatMapper ..> Breed : creates
    DogMapper ..> Breed : creates
```

### What Changed?

**Before:**

`BreedService → CatBreedProvider → Cat API → Mapper → Breed`

**After:**

`BreedService → CachedBreedProvider → CatBreedProvider → Cat API → Mapper → Breed`

The important difference:

`CachedBreedProvider` only calls the real provider when the cache is empty or expired.

Everything after the real provider remains unchanged.

### 3.2 Updated Sequence Diagram — Cache Miss and Cache Hit

```mermaid
sequenceDiagram
    autonumber

    participant Tool as breed_tools.py
    participant Service as BreedService
    participant Cache as CachedBreedProvider
    participant Provider as DogBreedProvider
    participant API as Dog API
    participant Mapper as Dog Mapper

    Tool->>Service: Search small dogs
    Service->>Cache: get_breeds()

    alt Cache Miss
        Note over Cache: No valid data stored

        Cache->>Provider: get_breeds()
        Provider->>API: Fetch breed records
        API-->>Provider: Raw JSON

        Provider->>Mapper: Convert records
        Mapper-->>Provider: Breed objects

        Provider-->>Cache: List of Breed objects

        Note over Cache: Store data and expiry time

    else Cache Hit
        Note over Cache: Reuse stored Breed objects
    end

    Cache-->>Service: Breed list
    Note over Service: Apply search filters
    Service-->>Tool: Matching breeds
```

Notice that filtering remains inside `BreedService`.

We cache the breed collection rather than each individual search query.

This allows multiple searches to reuse the same data.

---

## 4. Complete Request Flow — Real Application

This diagram shows how caching fits into the complete PetCare AI request flow, including the AI agent.

Example:

User: "Find dogs weighing less than 10 kg."

### 4.1 Full Sequence Diagram

```mermaid
sequenceDiagram
    autonumber

    actor User
    participant Agent as Groq AI Agent
    participant Tool as breed_tools.py
    participant Service as BreedService
    participant Cache as CachedBreedProvider
    participant Provider as DogBreedProvider
    participant API as dog_api.py
    participant Mapper as dog_breed_mapper.py

    User->>Agent: Find dogs under 10 kg

    Agent->>Tool: search_pets_tool.invoke()
    Tool->>Service: search_breeds_report()

    Note over Service: Validate species and filters

    Service->>Cache: get_breeds()

    alt Cache Miss or Expired
        Cache->>Provider: get_breeds()

        loop Until all pages retrieved
            Provider->>API: get_dog_breeds()
            API-->>Provider: Raw JSON records
            Provider->>Mapper: map_dog_breed()
            Mapper-->>Provider: Breed objects
        end

        Provider-->>Cache: Complete breed list

        Note over Cache: Save data with TTL

    else Cache Hit
        Note over Cache: Use stored breed list
    end

    Cache-->>Service: Breed objects

    Note over Service: Filter weight <= 10 kg

    Service-->>Tool: Breed search report

    Note over Tool: Convert Breed objects to dictionaries

    Tool-->>Agent: Structured JSON tool result
    Agent-->>User: Generated answer
```

### 4.2 Data Transformation

The data still follows the same transformation pipeline.

```text
External Dog API
       |
       v
Raw JSON dictionaries
       |
       v
Dog Mapper
       |
       v
Breed objects
       |
       v
DogBreedProvider
       |
       v
CachedBreedProvider (NEW)
       |
       v
BreedService (Filtering)
       |
       v
breed_tools.py (Dictionaries)
       |
       v
Groq AI Agent
       |
       v
Natural-language response
```

**Responsibilities stay separated:**

- API client → Fetches data.
- Mapper → Converts data.
- Real provider → Coordinates fetching and mapping.
- Caching Proxy → Reuses previously fetched objects.
- BreedService → Filters and processes results.
- Tool → Prepares structured results for the agent.
- AI agent → Generates the final response.

The data pipeline foundation remains unchanged.

---

## 5. Cache Behavior

The proposed cache uses a **Cache-Aside strategy**.

This means we check the cache before fetching new data.

```mermaid
flowchart TB
    A["BreedService requests breed data"]
    B{"Valid cache exists?"}
    C["Return cached Breed objects"]
    D["Call real provider"]
    E["Fetch API and map records"]
    F["Save Breed objects"]
    G["Return Breed objects"]

    A --> B
    B -->|"Yes: Cache Hit"| C
    B -->|"No: Cache Miss"| D
    D --> E
    E --> F
    F --> G
    C --> G
```

### Cache Rules

- Default cache lifetime: 1 hour (proposed).
- Cache Cat and Dog data separately.
- Cache successful results only.
- Expired data is refreshed on the next request.
- Failed refreshes return an error rather than silently using expired data.
- Restarting the Python process clears the cache.
- Protect cached objects from accidental modification.
- Use a lock to prevent duplicate simultaneous fetches.

**Cache-Aside vs. Proxy**

These are not the same concept.

- **Cache-Aside:** Defines when to fetch and when to reuse stored data.
- **Proxy Pattern:** Defines how the caching behavior is organized into classes.

Our Caching Proxy implements the Cache-Aside behavior.

---

## 6. Proxy Design Pattern — Final Reference

### What is a Proxy?

The **Proxy Pattern** is a structural design pattern that provides a substitute for another object to control access to it.

The proxy implements the same interface as the real object.

The client can therefore use the proxy without knowing whether the request is handled directly or delegated.

In our project, the proxy checks the cache before calling the real provider.

### Proxy Pattern Diagram

```mermaid
flowchart TB
    A["Client<br/>BreedService (breed_service.py)"]
    B["Subject<br/>BreedProvider (breed_provider.py)"]
    C["Proxy<br/>CachedBreedProvider (cached_breed_provider.py)"]
    D["RealSubject<br/>CatBreedProvider (cat_breed_provider.py)"]
    E[("In-memory cache")]
    F["Cat API + Mapper"]

    A --> B
    B -. implements .-> C
    B -. implements .-> D
    C -->|"Cache hit"| E
    C -->|"Cache miss"| D
    D --> F

    style C fill:#d8f2df,stroke:#39865c,color:#172b20
    style E fill:#fff0c9,stroke:#af862d,color:#382b10
```

### Proxy Pattern Roles

| Formal Role | PetCare AI Class | Responsibility |
|---|---|---|
| Client | `BreedService` | Requests breed information |
| Subject | `BreedProvider` | Defines the common provider interface |
| Proxy | `CachedBreedProvider` | Checks cache and controls access |
| RealSubject | `CatBreedProvider` / `DogBreedProvider` | Performs the actual fetching and mapping |
| Cache Storage | In-memory cache | Temporarily stores Breed objects |

### Key Design Principle

Both the Proxy and RealSubject implement the same abstract interface.

```python
class BreedProvider(ABC):
    @abstractmethod
    def get_breeds(self):
        pass
```

Conceptually, the proxy behaves like this:

```python
class CachedBreedProvider(BreedProvider):

    def __init__(self, real_provider):
        self.real_provider = real_provider
        self.cache = None

    def get_breeds(self):

        if self.cache is not None:
            return self.cache

        breeds = self.real_provider.get_breeds()

        self.cache = breeds

        return breeds
```

This is a simplified teaching example without expiration or concurrency handling.

### Why Use a Proxy?

Without a proxy, caching logic would need to be added directly to `CatBreedProvider` and `DogBreedProvider`.

With a proxy:

- One caching implementation supports both species.
- Real providers remain focused on fetching and mapping.
- `BreedService` continues using the same interface.
- Caching can be changed independently of the existing data pipeline.

**Main takeaway:** The Proxy Pattern allows us to extend the behavior of existing objects without changing their core implementation.

---

## 7. Implementation Summary

### Files to Change

```text
src/
├── providers/
│   ├── breed_provider.py
│   ├── cat_breed_provider.py
│   ├── dog_breed_provider.py
│   └── cached_breed_provider.py    # NEW
│
├── services/
│   └── breed_service.py            # UPDATE
│
└── tools/
    └── breed_tools.py              # No major changes

tests/
└── test_breed_cache.py             # NEW
```

### Implementation Checklist

- [ ] Implement `CachedBreedProvider`.
- [ ] Wrap the existing Cat and Dog providers.
- [ ] Share default cached provider instances within one process.
- [ ] Implement cache expiration (TTL).
- [ ] Add concurrency protection.
- [ ] Return protected copies of cached records.
- [ ] Keep named lookup consistent with the cached breed list.
- [ ] Integrate the proxy with `BreedService`.
- [ ] Test cache hits and misses.
- [ ] Test expiration and API failures.
- [ ] Test concurrent requests and data isolation.
- [ ] Compare first-request and repeated-request performance.

### Final Architecture Summary

**Current:**

`BreedService → Real Provider → API → Mapper → Breed`

**Proposed:**

`BreedService → Caching Proxy → Real Provider → API → Mapper → Breed`

The existing pipeline is preserved. Only the provider access layer is extended with caching.

**Implementation status:** Design only. No caching code changes, commits, or pushes have been made.
