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

## 2. Breed caching — implementation plan, not implemented

### First intuition: the situation

**Currently:** “Find a small dog” downloads Dog breed pages. “Find a low-shedding dog” downloads the same pages again. Repeated downloads slow down tool responses.

**After caching:** The first request saves a temporary copy of the breed list in memory. Later requests reuse it and apply their own filters. Think of keeping a reference book on your desk instead of visiting the library for every question.

**Benefit:** Fewer API requests and faster repeated searches. The first download and Groq response generation still take time. We save public breed data, not personal profiles or chat answers.

### Sequence: first request and repeated request

```mermaid
sequenceDiagram
    participant Service as BreedService
    participant Proxy as CachedBreedProvider
    participant Provider as Cat or Dog provider
    participant API as External API
    Service->>Proxy: get_breeds() — first search
    Note over Proxy: No fresh copy in memory
    Proxy->>Provider: get_breeds()
    Provider->>API: Download breed records
    API-->>Provider: Raw data
    Provider-->>Proxy: Mapped Breed objects
    Note over Proxy: Save list and expiry time
    Proxy-->>Service: Protected copy of breed list
    Note over Service: Apply this search's filters
    Service->>Proxy: get_breeds() — later search
    Note over Proxy: Saved copy is still fresh
    Proxy-->>Service: Reuse data without an API request
    Note over Service: Apply the new search's filters
```

Named-breed lookup will reuse the same list. Its first call may therefore download the full list; later lookups avoid another fetch.

### Cache-Aside: the caching strategy

Cache-Aside describes **when to fetch**. It is a caching/system design strategy, not an OOP class pattern. Our proxy will implement this behavior:

```mermaid
flowchart TD
    A[Need breed data] --> B{Fresh copy saved?}
    B -->|Yes: cache hit| C[Return protected copy]
    B -->|No: cache miss or expired| D[Fetch through real provider]
    D -->|Success| E[Save data for one hour]
    E --> C
    D -->|Failure| F[Report error; do not cache failure]
```

The one-hour lifetime is a starting setting. Expiry does not start a background job: the next request refreshes the data. Restarting the Python process clears the memory cache.

### Caching Proxy: the OOP design pattern

Proxy describes **how we organize the classes**. `CachedBreedProvider` implements the existing `BreedProvider` interface and wraps a real Cat or Dog provider. To `BreedService`, it looks like an ordinary provider, but it handles reuse and expiry before calling the real provider.

```mermaid
classDiagram
    class BreedProvider {
        <<abstract>>
        +get_breeds()
        +get_breed_info(name)
    }
    class CachedBreedProvider {
        -provider: BreedProvider
        -cached_breeds
        -expires_at
        -lock
        +get_breeds()
        +get_breed_info(name)
        +clear_cache()
    }
    class CatBreedProvider {
        +get_breeds()
        +get_breed_info(name)
    }
    class DogBreedProvider {
        +get_breeds()
        +get_breed_info(name)
    }
    class BreedService
    BreedProvider <|-- CachedBreedProvider
    BreedProvider <|-- CatBreedProvider
    BreedProvider <|-- DogBreedProvider
    CachedBreedProvider --> BreedProvider : wraps real provider
    BreedService --> BreedProvider : uses cached providers
```

**Example:** `BreedService → CachedBreedProvider → DogBreedProvider → API`. On a cache hit, the proxy returns data immediately without continuing to the real provider.

Existing Cat/Dog providers already serve an Adapter role: they turn different APIs into the same interface. The new Proxy adds caching around them. These responsibilities stay separate.

### Files and implementation steps

```text
src/providers/
  breed_provider.py          Existing interface — keep it
  cat_breed_provider.py      Existing Cat fetching and mapping — keep it
  dog_breed_provider.py      Existing Dog fetching and mapping — keep it
  cached_breed_provider.py   NEW: Caching Proxy and shared default instances
src/services/
  breed_service.py          Use shared cached providers; keep search rules here
tests/
  test_breed_cache.py        NEW: verify cache behavior
```

1. Implement a proxy per species with a configurable lifetime, a lock, and a clear operation. Use a controllable clock in tests.
2. Share the default proxy instances across `BreedService` instances in one Python process. Allow tests to supply isolated providers.
3. Make `get_breeds()` reuse fresh data and `get_breed_info()` search that same list with the existing exact, case-insensitive name rule.
4. Prevent simultaneous requests from fetching the same species twice. Return protected copies so callers cannot change everyone's saved data.
5. Store successful fetches only. If refresh fails, report the error; do not silently return expired data or replace it with a failure result.
6. Test reuse, expiry, failures, concurrent requests, and copy isolation. Provide notebook cells comparing the first and repeated calls.

**Where to debug:** reuse/expiry → proxy; HTTP/pagination → API clients/providers; wrong fields → mappers; wrong matches → service filters.

### Do we need preloading too?

**No. Implement caching first.** Preloading is optional: it fills this same cache in the background before the first search, reducing the chance that the user waits for the initial download.

```mermaid
flowchart LR
    A[Optional app-start preload] --> C[Same shared Caching Proxy]
    B[User search through BreedService] --> C
    C --> D[Reuse data or fetch once]
```

If added later, preload must run once per app process, keep the page usable, and use the same proxy so a simultaneous search waits for the existing download. Each separate server process or notebook kernel has its own cache.

**Status:** design only. No caching code changes, commit, or push. This plan replaces the earlier proposal for a separate service cache module.

## 3. Personal walkthrough: how the breed pipeline connects

**Currently:** The service owns real Cat/Dog providers and calls them for every retrieval.

**Proposed:** The service uses shared cached providers instead. Each cached provider wraps one real provider. The real provider still does the same fetching and mapping work, but only when its saved data is missing or expired.

This is a personal code-reading guide, not official documentation. The two class diagrams compare structure; the final flow diagram follows a request and its return values. Database/authentication code is outside this breed-retrieval path.

### A. Current structure — classes and Python function modules

```mermaid
classDiagram
    direction TB
    class BreedTools["breed_tools.py"] {
        <<function module>>
    }
    class CarePlanService["care_plan_service.py"] {
        <<function module>>
    }
    class BreedService["BreedService — breed_service.py"]
    class BreedProvider["BreedProvider — breed_provider.py"] {
        <<abstract>>
    }
    class CatProvider["CatBreedProvider — cat_breed_provider.py"]
    class DogProvider["DogBreedProvider — dog_breed_provider.py"]
    class CatAPI["cat_api.py"] {
        <<function module>>
    }
    class DogAPI["dog_api.py"] {
        <<function module>>
    }
    class CatMapper["cat_breed_mapper.py"] {
        <<function module>>
    }
    class DogMapper["dog_breed_mapper.py"] {
        <<function module>>
    }
    class Breed["Breed — models/breed.py"]
    class LifeSpan
    class WeightRange
    class BreedTraits
    class BreedImage

    BreedTools ..> BreedService : search and named lookup
    BreedTools ..> CarePlanService : adoption checklist
    CarePlanService ..> BreedService : optional breed lookup
    BreedService --> BreedProvider : common interface
    BreedService --> CatProvider : creates and selects
    BreedService --> DogProvider : creates and selects
    BreedProvider <|-- CatProvider
    BreedProvider <|-- DogProvider
    CatProvider ..> CatAPI : calls fetch functions
    DogProvider ..> DogAPI : calls fetch functions
    CatProvider ..> CatMapper : maps raw records
    DogProvider ..> DogMapper : maps raw records
    CatMapper ..> Breed : creates
    DogMapper ..> Breed : creates
    BreedService ..> Breed : filters returned objects
    Breed *-- LifeSpan
    Breed *-- WeightRange
    Breed *-- BreedTraits
    Breed o-- BreedImage : optional
```

**How to read it:** a triangle arrow means “inherits from”; an ordinary arrow means “uses”; a dotted arrow means a dependency or function call. The diamonds group the small data objects held by `Breed`. These connections show structure, not the order of execution.

The API clients, mappers, tools, and care-plan service are **function modules**, not classes. They appear as boxes so you can connect the diagram to actual Python files. The API functions use `requests` to contact the external services; those external services are not Python objects in our project.

`BreedService` chooses a provider using the requested species. That provider obtains raw dictionaries through its API client, then passes each record to its mapper. The mapper creates a `Breed` object. The provider returns a list of those objects to the service.

The calculator also calls `BreedService` directly; chat reaches it through tools. A general care checklist needs no breed retrieval; only optional breed enrichment enters this pipeline.

### B. Proposed structure — add a Caching Proxy around each provider

```mermaid
classDiagram
    direction TB
    class BreedTools["breed_tools.py"] {
        <<function module>>
    }
    class CarePlanService["care_plan_service.py"] {
        <<function module>>
    }
    class BreedService["BreedService — breed_service.py"]
    class BreedProvider["BreedProvider — breed_provider.py"] {
        <<abstract>>
    }
    class CachedProvider["CachedBreedProvider — NEW cached_breed_provider.py"] {
        <<caching proxy>>
    }
    class CatProvider["CatBreedProvider — cat_breed_provider.py"]
    class DogProvider["DogBreedProvider — dog_breed_provider.py"]
    class CatAPI["cat_api.py"] {
        <<function module>>
    }
    class DogAPI["dog_api.py"] {
        <<function module>>
    }
    class CatMapper["cat_breed_mapper.py"] {
        <<function module>>
    }
    class DogMapper["dog_breed_mapper.py"] {
        <<function module>>
    }
    class Breed["Breed — models/breed.py"]
    class LifeSpan
    class WeightRange
    class BreedTraits
    class BreedImage

    BreedTools ..> BreedService : search and named lookup
    BreedTools ..> CarePlanService : adoption checklist
    CarePlanService ..> BreedService : optional breed lookup
    BreedService --> BreedProvider : same common interface
    BreedService --> CachedProvider : selects shared Cat or Dog proxy
    BreedProvider <|-- CachedProvider
    BreedProvider <|-- CatProvider
    BreedProvider <|-- DogProvider
    CachedProvider --> BreedProvider : wraps one real provider
    CachedProvider ..> CatProvider : Cat instance wraps this
    CachedProvider ..> DogProvider : Dog instance wraps this
    CachedProvider o-- Breed : temporarily stores mapped records
    CatProvider ..> CatAPI : fetch on cache miss
    DogProvider ..> DogAPI : fetch on cache miss
    CatProvider ..> CatMapper : maps raw records
    DogProvider ..> DogMapper : maps raw records
    CatMapper ..> Breed : creates
    DogMapper ..> Breed : creates
    BreedService ..> Breed : filters returned copies
    Breed *-- LifeSpan
    Breed *-- WeightRange
    Breed *-- BreedTraits
    Breed o-- BreedImage : optional
```

There is **one new class**, with **two shared default objects**: a Cat proxy wrapping `CatBreedProvider`, and a Dog proxy wrapping `DogBreedProvider`. Each holds its own saved list, expiry time, and lock. Each proxy wraps only one real provider, not both at once.

Because the proxy inherits the same `BreedProvider` interface, the service can use it through the same methods. That is the OOP **Proxy pattern**. Checking the saved copy before fetching is the **Cache-Aside strategy** implemented inside that proxy. They describe different aspects of the same design.

The rest of the pipeline remains familiar. Fetching problems still belong in API/provider files, mapping problems in mapper files, matching problems in `breed_service.py`, and cache reuse/expiry problems in the new proxy file.

### C. Code journey — calls travel down, values return up

Example: `search_pets_tool.invoke({"species": "dog", "max_weight_kg": 10})`.

```mermaid
flowchart TD
    A[Groq requests a search tool call] --> B[Agent executor invokes search_pets_tool]
    B --> C[breed_tools.py creates BreedService]
    C --> D[search_breeds_report selects species]
    D --> E[search_breeds validates filters]
    E --> F[BreedService.get_breeds selects Dog provider]
    F --> G[PROPOSED: shared Dog CachedBreedProvider]
    G --> H{Fresh Dog list exists?}
    H -->|Yes| N[Proxy returns protected list of Breed objects]
    H -->|No| I[DogBreedProvider.get_breeds]
    I --> J[dog_api.get_dog_breeds fetches a page]
    J --> K[External Dog API returns JSON dictionaries]
    K --> L[map_dog_breed creates Breed objects]
    L --> M{More pages needed?}
    M -->|Yes| J
    M -->|No| O[Provider returns full list to proxy]
    O --> P[Proxy saves list and expiry]
    P --> N
    N --> Q[Service filters by maximum weight]
    Q --> R[Report collects candidates, counts and limitations]
    R --> S[Tool converts Breed objects into dictionaries]
    S --> T[Executor sends JSON tool result back to Groq]
    T --> U[Groq writes answer; chat displays it]
```

**Today:** skip the proposed proxy and its saved-data branches: `BreedService.get_breeds()` calls the real provider directly. **After implementation:** that same call reaches the proxy first.

Notice the change in data shape on the return journey:

```text
External API response
    → Python dictionaries in the API client
    → Breed objects created by the mapper
    → list of Breed objects assembled by the provider
    → protected copy returned by the proxy (proposed)
    → filtered Breed objects in the service report
    → ordinary dictionaries returned by the tool
    → JSON tool message sent to Groq
    → natural-language answer shown to the user
```

The API client fetches; the mapper converts; the provider coordinates pages and mapping; the proxy reuses; the service filters; the tool packages; the model explains. The mapper does not call the service back: normal Python return values travel back through the callers.

A supported Cat search follows the same route through Cat files, normally with a single list fetch. An unsupported Cat trait request stops at service validation and returns its limitation without fetching. A `both` search evaluates the two species separately and combines their report. Named lookup will use the proxy's same cached list; the current direct provider lookup paths remain available underneath.

**Status:** personal explanation of the proposed design. No caching implementation, commit, or push.
