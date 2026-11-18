# Breed Data Caching and Background Preloading

PetCare AI caches normalized breed records using a Caching Proxy and a Cache-Aside strategy. Background preloading prepares the Streamlit process's breed caches. MCP-backed tools use the same cache implementation in the MCP server process, with a separate memory lifetime.

## Table of Contents

1. [Architecture Decision Record (ADR)](#1-architecture-decision-record-adr)
2. [Caching Strategy Overview](#2-caching-strategy-overview)
3. [Proxy Design Pattern](#3-proxy-design-pattern)
4. [Cache-Aside Strategy](#4-cache-aside-strategy)
5. [In-Memory Data Structure](#5-in-memory-data-structure)
6. [Concurrency and Data Protection](#6-concurrency-and-data-protection)
7. [Background Preloading Strategy](#7-background-preloading-strategy)
8. [How Caching and Preloading Work Together](#8-how-caching-and-preloading-work-together)
9. [Cache Lifecycle](#9-cache-lifecycle)
10. [Performance Characteristics](#10-performance-characteristics)
11. [Responsibilities and Debugging](#11-responsibilities-and-debugging)
12. [Architecture Summary](#12-architecture-summary)

## 1. Architecture Decision Record (ADR)

### ADR-001: Cache normalized breed collections behind the provider interface

**Context:** Cat and Dog data originate from external APIs. Repeated downloads, including sequential Dog API pages, add network work even when the underlying records have not changed.

**Decision:** Wrap each real provider in `CachedBreedProvider`, preserving the `BreedProvider` interface. Store successful normalized collections in process memory with a configurable lifetime, defaulting to 3,600 seconds. Use the same collection for filtering and exact named lookup.

**Rationale:** A shared wrapper avoids duplicating cache behavior in both real providers and keeps caching separate from fetching, mapping, and filtering. Background loading can call the same interface without introducing another cache implementation.

**Consequences:** Data may remain unchanged for up to its configured lifetime. Defensive copies and synchronization add local work. The cache is not persistent, distributed, or automatically shared with an MCP subprocess. Benefits apply only when requests reuse the same proxy in the same running process.

## 2. Caching Strategy Overview

| Mechanism | Responsibility |
|---|---|
| Caching Proxy | Provides cached access through the existing provider abstraction |
| Cache-Aside | Retrieves from the real provider when records are absent or expired |
| Background preloading | Calls the proxies early in the Streamlit process |
| MCP transport | Invokes tools in a separate server process; it does not share Python memory |

The cache stores the full normalized collection for each species, not individual questions, filter combinations, model answers, or personal profiles. Filtering runs after retrieval, so different searches can reuse the same collection.

```mermaid
flowchart LR
    A[BreedService] --> B[CachedBreedProvider]
    B -->|Fresh records| C[Protected copy]
    B -->|Missing or expired| D[Real breed provider]
    D --> E[API client and mapper]
    E --> F[Normalized Breed collection]
    F --> B
```

## 3. Proxy Design Pattern

### 3.1 Pattern roles

| Role | Implementation |
|---|---|
| Client | `BreedService` |
| Subject | Abstract `BreedProvider` |
| Proxy | `CachedBreedProvider` |
| Real subject | `CatBreedProvider` or `DogBreedProvider` |

### 3.2 Class relationships

```mermaid
classDiagram
    direction TB
    class BreedProvider {
        <<abstract>>
        +get_breeds()
        +get_breed_info(name)
    }
    class CachedBreedProvider {
        -_provider
        -_cached_breeds
        -_expires_at
        -_ttl_seconds
        -_clock
        -_lock
        +get_breeds()
        +get_breed_info(name)
        +clear_cache()
    }
    class CatBreedProvider
    class DogBreedProvider
    class BreedService
    BreedProvider <|-- CachedBreedProvider
    BreedProvider <|-- CatBreedProvider
    BreedProvider <|-- DogBreedProvider
    BreedService --> BreedProvider : depends on interface
    CachedBreedProvider --> BreedProvider : wraps one real provider
```

Inheritance supplies the common contract; composition allows the proxy to hold the real provider. Constructor injection supports either species and controlled test providers. `BreedService(providers=...)` can inject isolated providers without changing shared application defaults.

## 4. Cache-Aside Strategy

### 4.1 Retrieval algorithm

`CachedBreedProvider.get_breeds()` acquires its lock and checks whether the saved list is missing or the clock has reached its expiry. On a miss, it retrieves and copies the real provider's result, then stores the collection and expiry. Every caller receives a separate deep copy.

```python
def get_breeds(self) -> list[Breed]:
    with self._lock:
        if self._cached_breeds is None or self._clock() >= self._expires_at:
            breeds = deepcopy(self._provider.get_breeds())
            expires_at = self._clock() + self._ttl_seconds
            self._cached_breeds = breeds
            self._expires_at = expires_at
        return deepcopy(self._cached_breeds)
```

The lifetime starts after fetching finishes. `time.monotonic` measures elapsed time without depending on calendar-clock adjustments. The constructor rejects non-positive, non-finite, boolean, and non-numeric lifetime values.

### 4.2 Hit and miss sequence

```mermaid
sequenceDiagram
    participant Service as BreedService
    participant Proxy as CachedBreedProvider
    participant Provider as Real provider
    Service->>Proxy: get_breeds()
    Note over Proxy: Acquire lock
    alt Empty or expired
        Proxy->>Provider: get_breeds()
        Provider-->>Proxy: Normalized records
        Note over Proxy: Copy and publish records and set expiry
    else Fresh
        Note over Proxy: Reuse saved collection
    end
    Proxy-->>Service: Deep copy and release lock
```

### 4.3 Named-breed lookup

The proxy's `get_breed_info(name)` searches the same cached collection using an exact `strip().casefold()` comparison. Invalid names raise `ValueError`; unmatched names return `None`.

A first named lookup can download the full collection. It does not delegate to the real provider's separate search endpoint. Subsequent lookups reuse the collection while the same proxy remains alive.

## 5. In-Memory Data Structure

`DEFAULT_CACHED_PROVIDERS` in [cached_breed_provider.py](../src/providers/cached_breed_provider.py) constructs two module-level proxy objects:

```python
DEFAULT_CACHED_PROVIDERS = {
    "cat": CachedBreedProvider(CatBreedProvider()),
    "dog": CachedBreedProvider(DogBreedProvider()),
}
```

Importing this registry does not itself fetch breed lists. A proxy holds:

| State | Meaning |
|---|---|
| `_cached_breeds` | Saved `list[Breed]`, or `None` before loading |
| `_expires_at` | Expiry in monotonic-clock units |
| `_ttl_seconds` | Configured lifetime; default 3,600 seconds |
| `_provider` | Real Cat or Dog provider |
| `_clock` | Elapsed-time function, replaceable in tests |
| `_lock` | Synchronizes this proxy's retrieval and mutation |

A successful empty list is cached normally and is distinct from `None`. Each default `BreedService` copies the registry dictionary while retaining references to its existing proxies. Separate Python processes import their own registry and create different objects.

The Cat collection now includes trait values joined from `resources/cat_traits.csv`. That lookup is loaded when the mapper module imports. Expiring or clearing the breed cache does not reload an edited CSV lookup; a fresh mapper import/process is required to read that file again.

## 6. Concurrency and Data Protection

### 6.1 Synchronization

The lock covers the cache check, real-provider fetch, publication, and returned copy. Successful concurrent requests for one species therefore share one fetch. Cat and Dog use independent locks and can load concurrently.

The lock coordinates threads in one process. It does not synchronize Streamlit and an MCP server, multiple server processes, or separate notebook kernels.

### 6.2 Defensive copying

The copy made before storage prevents a provider-held object from modifying saved records. The returned copy prevents callers from changing records used by other requests. This protection includes nested traits, weight ranges, and temperament lists.

### 6.3 Failures and clearing

Only successful retrieval/copying publishes a replacement. On failure, the exception propagates, the lock is released, and any previous records remain internally unchanged. Expired records are not returned as a fallback.

Failures are not cached. Waiting callers can retry one after another during an outage. `clear_cache()` acquires the same lock, removes the list, and resets expiry; the next request fetches again.

## 7. Background Preloading Strategy

The existing `start_agent_preload()` is called by the Streamlit entry point and decorated with `st.cache_resource`. It starts a daemon thread running `_preload_agent_and_breeds()`.

The worker imports Groq setup/agent modules, then submits the two shared proxies' `get_breeds()` calls to a `ThreadPoolExecutor(max_workers=2)`. Completion and errors are handled independently for each species.

```mermaid
sequenceDiagram
    participant UI as Streamlit
    participant Startup as start_agent_preload
    participant Worker as Background worker
    participant Cat as Streamlit Cat proxy
    participant Dog as Streamlit Dog proxy
    UI->>Startup: Start warmup
    Startup->>Worker: Launch background thread
    Startup-->>UI: Return thread
    Worker->>Worker: Import agent modules
    par Cat loading
        Worker->>Cat: get_breeds()
        Cat-->>Worker: Records or error
    and Dog loading
        Worker->>Dog: get_breeds()
        Dog-->>Worker: Records or error
    end
```

The page thread does not wait for these downloads. Preloading runs once per Streamlit resource-cache lifetime and may run again after restart or cache clearing. It is not a recurring TTL-refresh task and does not perform a model inference request.

## 8. How Caching and Preloading Work Together

### 8.1 Direct application requests

Within Streamlit, the preloader, calculator, and local breed-specific care-plan lookup use the same default registry. A direct request arriving during preload waits for that species' lock, then reuses the completed fetch.

### 8.2 MCP-backed requests

The Groq runner now opens `petcare_mcp_session()` inside each agent invocation. The client constructs `MCPAdapter(SERVER_PATH)`, discovers tools, and holds the adapter context for that invocation. The path target selects a local stdio server process.

The MCP server invokes the existing LangChain breed tools, which create `BreedService` objects using the **server process's** default registry. Streamlit's background warmup does not populate those objects.

```mermaid
flowchart TB
    subgraph App[Streamlit process]
        P[Background preloader] --> AC[Application Cat and Dog proxies]
        L[Calculator and local care-plan lookup] --> AC
        G[Groq agent] --> Client[MCP client context per agent invocation]
    end
    subgraph Server[Local MCP server process]
        M[MCP breed tools] --> S[BreedService]
        S --> SC[Server Cat and Dog proxies]
        SC --> R[Real providers and data sources on a miss]
    end
    Client -->|stdio requests| M
    AC -. separate memory and not shared .- SC
```

Cache reuse is possible while the same server process is alive. The application does not retain one persistent MCP adapter across chat messages. Consequently, the one-hour TTL is an upper bound within a process, not a guarantee that MCP breed data survives across separate agent invocations. Fresh server processes start with empty breed caches.

This distinction is essential when interpreting the current warmup logs: an application-side “cache ready” message does not establish an MCP-side cache hit.

## 9. Cache Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Empty
    Empty --> Loading: First request or preload
    Loading --> Fresh: Successful fetch
    Loading --> Empty: Initial fetch failure
    Fresh --> Fresh: Cache hit
    Fresh --> Expired: Lifetime elapsed
    Expired --> Loading: Next request
    Loading --> Expired: Refresh failure with old records retained
    Fresh --> Empty: clear_cache
    Expired --> Empty: clear_cache
```

Process termination discards every state. TTL expiry does not create a scheduled task. The next request decides whether to refresh. For a short-lived MCP server, process termination can occur before TTL matters.

## 10. Performance Characteristics

Caching removes repeated API downloads only when calls share a live proxy. A first fetch, an expired entry, or a new MCP server can still require Cat retrieval or sequential Dog pagination. Deep copying and local filtering remain part of tool execution.

The cache does not cover Tavily resource-search responses, MCP tool discovery, Groq answers, or personal context. Model latency, rate-limit retries, server startup, and MCP transport add separate costs.

Earlier direct-tool measurements are not benchmarks of the merged MCP execution path. Current evaluation should distinguish:

| Measurement | Purpose |
|---|---|
| First and repeated calls inside one server context | Verify server-local reuse |
| Calls across separate agent invocations | Observe server/process-lifetime effects |
| Streamlit preload versus direct local lookup | Verify application-local reuse |
| Tool time versus total agent time | Separate retrieval from transport and model work |

No new live performance measurements were made for this documentation update.

## 11. Responsibilities and Debugging

| Component | Responsibility | Relevant issue |
|---|---|---|
| `CachedBreedProvider` | TTL, copies, lock, clearing | Unexpected local misses or mutation |
| Real providers | Retrieval and mapping coordination | Pagination or catalogue assembly |
| API clients | HTTP requests | Upstream/network errors |
| Cat mapper and CSV | Cat enrichment | Missing IDs, NaN values, working-directory assumptions |
| `BreedService` | Validation and filtering | Unexpected candidate selection |
| `preloader.py` | Streamlit cache warming | Application-side startup loading |
| MCP client/server | Tool transport and server lifetime | Cache not reused between chat messages |

The cache stores mapper output without repairing its data types. CSV blanks or incorrectly represented booleans must therefore be addressed in mapping/data validation, not described as cache behavior.

## 12. Architecture Summary

The Caching Proxy remains reusable and independent of the language model. It provides lazy loading, TTL expiry, defensive copying, and synchronization for normalized breed collections.

Background preloading warms the Streamlit process's instances. MCP-backed breed operations use separate server-process instances. The implementation supports efficient reuse inside a process; current documentation must not present it as a shared cache across the full application/MCP boundary.
