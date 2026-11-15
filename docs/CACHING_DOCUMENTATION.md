
# Breed Data Caching and Background Preloading

**Project:** PetCare AI
**Architecture:** Caching Proxy Pattern + Cache-Aside Strategy + Background Preloading
**Storage:** In-memory Python objects
**Cache lifetime:** 3600 seconds (1 hour)
**Status:** Implemented

---

## 1. Architecture Decision Record (ADR)

### ADR-001: Introduce Breed Caching and Background Preloading

#### Context

PetCare AI retrieves breed information from external Cat and Dog APIs.

Previously, each breed search could trigger external API requests even when the same data had already been downloaded.

For example:

1. User searches for small dogs.
2. `DogBreedProvider` downloads breed records.
3. User searches for low-shedding dogs.
4. `DogBreedProvider` downloads the same records again.

This resulted in unnecessary API requests and slower tool execution.

Additionally, the first request after application startup could be slow because the cache was initially empty.

#### Decision

Implement two complementary optimizations:

**1. Caching Proxy**

Introduce `CachedBreedProvider`, which wraps the existing Cat and Dog providers.

It stores normalized `Breed` objects in memory and reuses them until they expire.

**2. Background Preloading**

Extend the existing application startup mechanism to load Cat and Dog breed data into their shared caches concurrently.

This allows the cache to become ready before the user submits their first breed search.

#### Expected Benefits

- Fewer repeated external API requests.
- Faster breed searches and named-breed lookups.
- Reduced first-search latency when preloading finishes first.
- Reusable caching logic for both species.
- No changes to the existing API clients or mappers.
- Separation between data retrieval, caching, and startup optimization.

#### Trade-offs

- Cached data can become temporarily outdated.
- Preloading performs API requests even when users do not search.
- Each Python process maintains its own cache.
- Concurrent requests require synchronization.
- Application startup introduces additional background work.

---

## 2. Caching Strategy Overview

The caching implementation combines three concepts.

| Concept | Purpose |
|---|---|
| Proxy Design Pattern | Organizes caching into a reusable wrapper class |
| Cache-Aside Strategy | Determines when cached data is reused or refreshed |
| Background Preloading | Populates the cache before the first user request |

These concepts solve different problems.

**Proxy** defines how the objects are organized.

**Cache-Aside** defines the cache lookup and refresh algorithm.

**Preloading** defines when the first data retrieval happens.

### 2.1 Before and After Caching

**Previous architecture:**

```mermaid
flowchart TB
    A["BreedService"]
    B["CatBreedProvider / DogBreedProvider"]
    C["Cat API / Dog API"]
    D["Mapper"]
    E["Breed Objects"]

    A --> B --> C --> D --> E
```

Every retrieval could require an external API request.

**Current architecture:**

```mermaid
flowchart TB
    A["BreedService"]
    B["CachedBreedProvider"]
    C[("In-Memory Cache")]
    D["CatBreedProvider / DogBreedProvider"]
    E["Cat API / Dog API"]
    F["Mapper"]
    G["Breed Objects"]

    A --> B
    B -->|"Cache hit"| C
    B -->|"Cache miss"| D
    D --> E --> F --> G
    G --> B

    style B fill:#d8f2df,stroke:#39865c,color:#172b20
    style C fill:#fff0c9,stroke:#af862d,color:#382b10
```

The existing provider, API client, mapper, and domain model implementations remain unchanged.

Only the access layer is extended.

---

## 3. Proxy Design Pattern

### 3.1 What Is a Proxy?

The Proxy Pattern is a structural OOP design pattern.

A proxy provides a substitute for another object and controls access to that object.

Both the proxy and the real object implement the same interface.

This allows the client to use either implementation without changing its calling code.

In PetCare AI:

- `BreedService` requests breed data.
- `CachedBreedProvider` checks whether valid data is already available.
- If available, the proxy returns cached objects.
- Otherwise, it delegates to the real provider.

### 3.2 Proxy Pattern Roles

| Formal Role | PetCare AI Implementation | Responsibility |
|---|---|---|
| Client | `BreedService` | Requests breed information |
| Subject | `BreedProvider` | Defines the common interface |
| Proxy | `CachedBreedProvider` | Controls access and caches results |
| RealSubject | `CatBreedProvider` / `DogBreedProvider` | Fetches and maps data |
| Cache Storage | In-memory list | Stores normalized `Breed` objects |

### 3.3 Proxy Pattern Diagram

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

The diagram illustrates the Cat implementation.

The Dog implementation follows the same structure using `DogBreedProvider`.

### 3.4 UML Class Diagram

```mermaid
classDiagram
    direction TB

    class BreedProvider {
        <<abstract>>
        +get_breeds()
        +get_breed_info(name)
    }

    class CachedBreedProvider {
        -_provider: BreedProvider
        -_cached_breeds: list
        -_expires_at: float
        -_ttl_seconds: float
        -_clock: Callable
        -_lock: Lock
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

    BreedService --> BreedProvider : uses
    CachedBreedProvider --> BreedProvider : wraps
```

### 3.5 OOP Principles

**Abstraction**

`BreedProvider` defines the common operations for breed retrieval.

**Inheritance**

`CachedBreedProvider`, `CatBreedProvider`, and `DogBreedProvider` implement the same abstract interface.

**Polymorphism**

`BreedService` can interact with any implementation of `BreedProvider`.

**Composition**

`CachedBreedProvider` holds a reference to another `BreedProvider` instance.

```python
self._provider = provider
```

**Dependency Injection**

The real provider is supplied through the proxy constructor rather than created inside it.

```python
cached_cat = CachedBreedProvider(
    CatBreedProvider()
)
```

This enables the same caching class to wrap different providers.

---

## 4. Cache-Aside Strategy

### 4.1 What Is Cache-Aside?

Cache-Aside is a caching strategy where the application checks its cache before retrieving data from the original source.

It is sometimes called lazy loading.

The cache is populated only when data is requested and is missing or expired.

### 4.2 Cache Algorithm

```mermaid
flowchart TB
    A["get_breeds()"]
    B["Acquire Lock"]
    C{"Cache empty or expired?"}
    D["Return deep copy"]
    E["Call real provider"]
    F["Deep copy fetched records"]
    G["Store data and expiry time"]
    H["Release Lock"]

    A --> B --> C

    C -->|"No: Cache Hit"| D
    C -->|"Yes: Cache Miss"| E

    E --> F --> G --> D
    D --> H

    style D fill:#d8f2df,stroke:#39865c,color:#172b20
    style E fill:#fff0c9,stroke:#af862d,color:#382b10
```

### 4.3 Core Implementation

The main logic is implemented in `CachedBreedProvider.get_breeds()`.

```python
def get_breeds(self) -> list[Breed]:
    with self._lock:

        if (
            self._cached_breeds is None
            or self._clock() >= self._expires_at
        ):
            breeds = deepcopy(
                self._provider.get_breeds()
            )

            expires_at = (
                self._clock() + self._ttl_seconds
            )

            self._cached_breeds = breeds
            self._expires_at = expires_at

        return deepcopy(self._cached_breeds)
```

The algorithm consists of five steps:

1. Acquire the synchronization lock.
2. Check whether cached data exists and remains valid.
3. Fetch from the real provider if necessary.
4. Store the fetched data with an expiration time.
5. Return a protected copy of the records.

### 4.4 Cache Hit vs. Cache Miss Sequence

```mermaid
sequenceDiagram
    autonumber

    participant Service as BreedService
    participant Proxy as CachedBreedProvider
    participant Cache as In-Memory Cache
    participant Provider as DogBreedProvider
    participant API as Dog API

    Service->>Proxy: get_breeds()

    alt Cache Hit
        Proxy->>Cache: Check saved records
        Cache-->>Proxy: Valid Breed list
        Proxy-->>Service: Return deep copy

    else Cache Miss
        Proxy->>Cache: Check saved records
        Cache-->>Proxy: Empty or expired

        Proxy->>Provider: get_breeds()
        Provider->>API: Fetch breed data
        API-->>Provider: Raw records

        Note over Provider: Map records to Breed objects

        Provider-->>Proxy: Breed objects

        Proxy->>Cache: Save copied data and TTL
        Proxy-->>Service: Return deep copy
    end
```

### 4.5 Cache Expiration (TTL)

TTL stands for **Time To Live**.

It defines how long cached data remains valid.

The default TTL is:

```python
ttl_seconds = 3600
```

This corresponds to one hour.

The expiry timestamp is calculated using:

```python
expires_at = (
    self._clock() + self._ttl_seconds
)
```

The proxy uses `time.monotonic()` rather than the system wall clock.

A monotonic clock is appropriate for measuring elapsed time because changes to the system date or time do not affect its progression.

When the TTL expires, the next request fetches fresh data.

Expiration itself does not trigger a background refresh.

### 4.6 Named-Breed Lookup

The proxy also implements:

```python
get_breed_info(name)
```

Instead of performing a new external lookup, it retrieves the cached breed list through `get_breeds()` and searches that list.

Names are normalized using:

```python
name.strip().casefold()
```

This allows case-insensitive matching while ignoring surrounding whitespace.

The lookup uses a linear search with time complexity:

`O(n)`

where `n` is the number of cached breeds.

This is acceptable for the current breed dataset size.

---

## 5. In-Memory Data Structure

### 5.1 Cache Storage

Each `CachedBreedProvider` instance stores:

```python
self._cached_breeds: list[Breed] | None = None
self._expires_at = 0.0
```

The cached collection is a list of normalized `Breed` objects.

A separate dictionary for individual breed names is not necessary for this design.

Each proxy stores the collection for exactly one species.

### 5.2 Shared Provider Instances

The module defines:

```python
DEFAULT_CACHED_PROVIDERS = {
    "cat": CachedBreedProvider(
        CatBreedProvider()
    ),
    "dog": CachedBreedProvider(
        DogBreedProvider()
    ),
}
```

This creates:

- One shared Cat caching proxy.
- One shared Dog caching proxy.

Each instance maintains independent cached records, expiration timestamps, and locks.

### Shared Cache Diagram

```mermaid
flowchart TB
    A["BreedService Instance A"]
    B["BreedService Instance B"]
    C["DEFAULT_CACHED_PROVIDERS"]

    D["Cat CachedBreedProvider"]
    E["Dog CachedBreedProvider"]

    F[("Cat Cache")]
    G[("Dog Cache")]

    H["CatBreedProvider"]
    I["DogBreedProvider"]

    A --> C
    B --> C

    C --> D
    C --> E

    D --> F
    E --> G

    D -->|"Cache miss"| H
    E -->|"Cache miss"| I

    style D fill:#d8f2df,stroke:#39865c,color:#172b20
    style E fill:#d8f2df,stroke:#39865c,color:#172b20
```

Multiple `BreedService` objects can reuse these proxy instances within one Python process.

The shared registry is a dictionary, providing average `O(1)` lookup by species key.

The cache is not shared across separate Python processes or application servers.

---

## 6. Concurrency and Data Protection

### 6.1 Why Use a Lock?

Without synchronization, two simultaneous requests may both discover that the cache is empty.

Both could then download the same breed data.

This creates unnecessary network requests and potentially inconsistent cache updates.

The implementation uses:

```python
from threading import Lock

self._lock = Lock()
```

The lock protects both fetching and cache publication.

### 6.2 Concurrent Request Sequence

```mermaid
sequenceDiagram
    autonumber

    participant A as Request A
    participant B as Request B
    participant Proxy as CachedBreedProvider
    participant Provider as Real Provider

    A->>Proxy: get_breeds()
    Note over Proxy: Request A acquires lock

    Proxy->>Provider: Fetch breed data

    B->>Proxy: get_breeds()
    Note over B,Proxy: Request B waits for lock

    Provider-->>Proxy: Breed objects

    Note over Proxy: Save cache and expiry
    Proxy-->>A: Return protected copy

    Note over Proxy: Request A releases lock
    Note over Proxy: Request B acquires lock

    Proxy-->>B: Return cached copy
```

Only one successful fetch is needed for both requests.

If the first fetch fails, the failure propagates without replacing the cache with an unsuccessful result. The next waiting request may attempt its own fetch.

### 6.3 Why Use Deep Copies?

The cache stores Python objects, which can contain mutable fields.

If callers directly receive references to the internal cached objects, they could accidentally modify shared data.

The implementation uses `deepcopy()` when storing new data:

```python
breeds = deepcopy(
    self._provider.get_breeds()
)
```

And when returning data:

```python
return deepcopy(self._cached_breeds)
```

The first copy protects the cache from modifications to objects owned by the real provider.

The second copy protects it from modifications by callers.

This technique is called **defensive copying**.

### 6.4 Error Handling

The caching proxy follows these rules:

- Only successful provider results replace cached data.
- Failed API requests propagate as errors.
- Failed refreshes do not overwrite cached records.
- Expired records are not returned after a failed refresh.
- Lock resources are automatically released when exiting the `with` block.

The proxy also exposes:

```python
clear_cache()
```

This resets saved records and the expiration time.

The next request fetches data again.

---

## 7. Background Preloading Strategy

### 7.1 What Is Preloading?

Cache-Aside normally waits until the first request before fetching data.

This means the first user may experience additional latency.

Background preloading, also called **cache warming**, attempts to fetch commonly needed data before the user requests it.

PetCare AI uses this strategy for both Cat and Dog breed collections.

### 7.2 How It Works

The application already had a startup preload mechanism for importing agent modules.

The implementation extends this mechanism to warm both breed caches.

When Streamlit starts:

1. The application invokes `start_agent_preload()`.
2. A background daemon thread initializes the agent modules.
3. The worker accesses `DEFAULT_CACHED_PROVIDERS`.
4. A `ThreadPoolExecutor` starts two preload tasks.
5. One worker loads Cat breeds.
6. Another worker loads Dog breeds.
7. Each proxy stores its fetched breed records.
8. Later breed searches reuse the same cached data.

### 7.3 Preloading Architecture

```mermaid
flowchart TB
    A["Streamlit Home.py"]
    B["start_agent_preload()"]
    C["Background Daemon Thread"]
    D["ThreadPoolExecutor"]

    E["Cat CachedBreedProvider"]
    F["Dog CachedBreedProvider"]

    G["CatBreedProvider"]
    H["DogBreedProvider"]

    I[("Cat Cache")]
    J[("Dog Cache")]

    A --> B
    B --> C
    C --> D

    D -->|"Worker 1"| E
    D -->|"Worker 2"| F

    E -->|"Cache miss"| G
    F -->|"Cache miss"| H

    E --> I
    F --> J

    style C fill:#dbeafe,stroke:#3b82f6,color:#1e3a8a
    style D fill:#dbeafe,stroke:#3b82f6,color:#1e3a8a
    style E fill:#d8f2df,stroke:#39865c,color:#172b20
    style F fill:#d8f2df,stroke:#39865c,color:#172b20
```

### 7.4 Preloading Sequence Diagram

```mermaid
sequenceDiagram
    autonumber

    participant UI as Streamlit App
    participant Startup as start_agent_preload()
    participant Thread as Background Thread
    participant Cat as Cat Cache Proxy
    participant Dog as Dog Cache Proxy

    UI->>Startup: Start preload
    Startup->>Thread: Start background task
    Startup-->>UI: Return immediately

    Note over UI: UI remains responsive

    Thread->>Thread: Import agent modules

    par Cat Preloading
        Thread->>Cat: get_breeds()
        Note over Cat: Fetch and cache if needed
        Cat-->>Thread: Cat breeds ready

    and Dog Preloading
        Thread->>Dog: get_breeds()
        Note over Dog: Fetch and cache if needed
        Dog-->>Thread: Dog breeds ready
    end

    Note over Cat,Dog: Caches are ready for subsequent requests
```

### 7.5 Why Use ThreadPoolExecutor?

Cat and Dog data are retrieved through separate network requests.

These are primarily I/O-bound operations.

Using two worker threads allows both downloads to progress concurrently instead of waiting for one species to finish before starting the other.

The implementation uses:

```python
ThreadPoolExecutor(max_workers=2)
```

This is appropriate because there are only two independent breed collections to preload.

It is not necessary to introduce multiprocessing or distributed task queues for this feature.

---

## 8. How Caching and Preloading Work Together

The important architectural decision is that preloading and normal searches use **the exact same shared caching proxy instances**.

Preloading does not maintain a separate cache.

### 8.1 Combined Architecture

```mermaid
flowchart TB
    A["Background Preloader"]
    B["BreedService"]

    C["Shared CachedBreedProvider"]

    D[("In-Memory Breed Cache")]
    E["Real Breed Provider"]
    F["External API + Mapper"]

    A -->|"Warm cache"| C
    B -->|"Read breed data"| C

    C <-->|"Read / Write"| D

    C -->|"Missing or expired"| E
    E --> F
    F --> E
    E --> C

    style C fill:#d8f2df,stroke:#39865c,color:#172b20
    style D fill:#fff0c9,stroke:#af862d,color:#382b10
```

The same proxy method supports both operations:

```python
cached_provider.get_breeds()
```

The difference is only who calls it and when.

**Preloader:** Calls it during application startup.

**BreedService:** Calls it when handling a user request.

### 8.2 What Happens if a User Searches During Preloading?

Suppose the Dog cache is still downloading its initial collection.

A user submits:

"Find dogs under 10 kg."

The request reaches the same Dog caching proxy.

Because the preloader already holds the proxy lock, the user request waits.

When preloading finishes:

1. The Dog cache contains valid records.
2. The lock becomes available.
3. The user request checks the cache.
4. It retrieves the saved records without another API download.

This prevents duplicate successful downloads for the same species.

### 8.3 Combined Sequence Diagram

```mermaid
sequenceDiagram
    autonumber

    participant App as Streamlit App
    participant Preloader as Background Preloader
    participant Service as BreedService
    participant Proxy as Shared Dog Cache Proxy
    participant Provider as DogBreedProvider

    App->>Preloader: Start background warmup

    Preloader->>Proxy: get_breeds()
    Note over Proxy: Acquire lock

    Proxy->>Provider: Download breed records

    App->>Service: User searches for small dogs
    Service->>Proxy: get_breeds()

    Note over Service,Proxy: Wait for ongoing preload

    Provider-->>Proxy: Breed objects
    Note over Proxy: Store records and expiry
    Proxy-->>Preloader: Preload complete

    Note over Proxy: Release lock

    Proxy-->>Service: Return cached records

    Note over Service: Filter by weight
    Service-->>App: Matching breeds
```

---

## 9. Cache Lifecycle

The in-memory cache follows this lifecycle:

```mermaid
stateDiagram-v2
    [*] --> Empty

    Empty --> Loading: First request or preload
    Loading --> Valid: Successful fetch
    Loading --> Empty: Fetch failure

    Valid --> Valid: Cache hit
    Valid --> Expired: TTL elapsed

    Expired --> Loading: Next request
    Loading --> Expired: Failed refresh

    Valid --> Empty: clear_cache()
    Expired --> Empty: clear_cache()

    Empty --> [*]: Process ends
    Valid --> [*]: Process ends
    Expired --> [*]: Process ends
```

### Important Lifetime Rules

- Cache records exist only in process memory.
- Restarting the Python process clears them.
- Preloading runs once per Streamlit resource-cache lifetime unless restarted or cleared.
- Each deployed application process has its own cache.
- TTL expiration does not schedule a refresh.
- The next request after expiration triggers the refresh.
- Preloading can run again after a restart.

This architecture is sufficient for the current application without requiring Redis or another external cache service.

---

## 10. Observed Performance

### Before Caching

The first measured Dog breed search required:

`7,913 ms`

for tool execution.

Repeated searches could previously fetch the same external data again.

### After Caching

Subsequent cached requests showed tool times such as:

- 20 ms for a repeated Dog search.
- 19 ms for a named-breed lookup.
- 1 ms for a Cat search rejected by validation.

The 1 ms unsupported-filter request did not require a breed-cache lookup, so it should not be counted as evidence of cache-hit speed.

### After Background Preloading

In the recorded performance run:

| Measurement | Observed result |
|---|---:|
| Cat cache warmup | 107 records, 0.67 seconds |
| Dog cache warmup | 283 records, 1.36 seconds |
| Cached search tool execution | 2–35 milliseconds |

These measurements demonstrate that breed data can be loaded before the first user search and reused efficiently afterward.

They do not mean every request is guaranteed to complete in the same time.

External API latency, cache expiration, resource contention, and runtime conditions can still affect performance.

**Important:** Later improvements to total AI response time also involved separate Groq agent optimizations. Those are outside the scope of this caching documentation.

---

## 11. Testing Strategy

The most important caching tests verify the following behaviors.

| Test | Expected behavior |
|---|---|
| First request | Calls real provider once |
| Repeated request | Reuses cached data |
| Expired cache | Fetches fresh data |
| Empty successful result | Caches empty list correctly |
| Provider failure | Propagates error without caching failure |
| Failed refresh | Does not serve expired data |
| Concurrent requests | Share a successful fetch |
| Deep-copy protection | Modifications do not affect cache |
| Named-breed lookup | Searches the cached collection |
| Clear cache | Forces the next request to fetch |
| Cat/Dog independence | Each species has separate cache state |

### Preloading Tests

The startup worker should also verify that:

1. Cat and Dog preloading can run concurrently.
2. Failure in one species does not prevent the other from loading.
3. The same shared cache instances are used by normal breed searches.
4. Streamlit remains usable while background loading runs.

Codex's Phase 2 implementation included a dedicated `test_breed_preload.py` test using controlled fake loaders. The existing caching implementation was also covered by the project's broader test suite.

---

## 12. Responsibilities and Debugging

| Component | Responsibility | Debug here when... |
|---|---|---|
| `CachedBreedProvider` | Cache hit/miss, TTL, synchronization | Data refresh or reuse fails |
| `CatBreedProvider` / `DogBreedProvider` | Coordinate external data retrieval | Provider behavior is incorrect |
| `cat_api.py` / `dog_api.py` | Fetch external records | HTTP or pagination fails |
| Mapper modules | Convert raw JSON to Breed objects | Fields or types are incorrect |
| `BreedService` | Select providers and filter breeds | Search results are incorrect |
| `preloader.py` | Warm shared caches on startup | Initial data loading fails |
| `test_breed_cache.py` | Verify cache behavior | Cache regression occurs |
| `test_breed_preload.py` | Verify startup warmup behavior | Preloading regression occurs |

The caching and preloading mechanisms are intentionally independent of the AI model.

They optimize the Python breed-retrieval layer, not Groq model inference.

---

## 13. Final Summary

PetCare AI uses two complementary performance strategies.

### Caching Proxy

The `CachedBreedProvider` implements the `BreedProvider` interface and wraps the existing Cat/Dog providers.

It uses lazy loading, TTL expiration, locking, and defensive copying to reuse normalized breed data safely.

### Background Preloading

During application startup, background workers call the shared Cat and Dog caching proxies to populate their caches ahead of user requests.

### Key Architectural Principle

**One shared cache implementation serves both normal breed requests and background preloading.**

```text
                  Background Preloader
                          |
                          v
BreedService ---> Shared Caching Proxy
                          |
                    In-Memory Cache
                          |
                   (Cache miss only)
                          |
                          v
                    Real Provider
                          |
                          v
                   API + Mapper
                          |
                          v
                      Breed Data
```

This design preserves the existing Adapter, Facade, Mapper, and domain-model architecture.

Caching improves repeated data retrieval, while preloading reduces the likelihood of a slow first request.

Both strategies work without modifying the fundamental breed data pipeline.
