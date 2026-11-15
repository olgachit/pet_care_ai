
# PetCare AI — Sprint 2 Update

**Branch:** `test_sprint_2`
**Date:** 15 November 2026
**Status:** Implemented and tested locally. Pending team review before merging.

## 1. Overview

This update introduces several improvements to PetCare AI, focusing on breed search accuracy, data retrieval efficiency, and AI agent response performance.

Previously, some responses required approximately **40–55 seconds**, even for relatively simple breed-related questions. Following the optimizations, several tested tool-assisted requests completed in approximately **1–2 seconds**.

### Main Improvements

- Improved handling of missing information from the Cat API.
- Support for searching Cats, Dogs, or both.
- Implemented a Caching Proxy to reduce repeated external API requests.
- Added background preloading for Cat and Dog breed data.
- Reduced unnecessary information sent to Groq.
- Optimized agent execution and introduced response streaming.
- Improved terminal logging and natural-language responses.

The existing API clients, mappers, domain models, and database structure remain unchanged.

---

## 2. Improved Breed Search

### Previous Issue

The Cat and Dog APIs provide different sets of information.

For example, the Dog API includes shedding and energy ratings, while the Cat API does not provide these fields.

Previously, searching for low-shedding cats could return an empty result, which might incorrectly suggest that no suitable breeds existed.

### Implemented Changes

`BreedService` now distinguishes between three situations:

- **No matches:** The requested information is available, but no breeds meet the conditions.
- **Unsupported filters:** The external API does not provide the requested information.
- **Partial results:** A combined Cat/Dog search can evaluate one species but not the other.

A new method, `search_breeds_report()`, supports searching Cats, Dogs, or both.

For example, a request for low-shedding pets can return matching Dog breeds while explaining that Cat shedding information is unavailable.

This improves search accuracy without generating unsupported breed information.

---

## 3. Caching Proxy — Faster Breed Retrieval

### Previous Issue

Different searches could repeatedly download the same breed collection from external APIs.

For example:

1. A user searches for Dogs weighing less than 10 kg.
2. The application downloads Dog breed records.
3. The user searches for low-shedding Dogs.
4. The application downloads the same Dog breed records again.

This introduced unnecessary API requests and increased response time.

### Implemented Solution

The **Caching Proxy Design Pattern** was introduced to reuse previously downloaded breed data.

### Updated Architecture

```mermaid
flowchart TB
    A["BreedService"]
    B["CachedBreedProvider - Proxy"]
    C[("In-Memory Cache")]
    D["CatBreedProvider / DogBreedProvider"]
    E["Cat API / Dog API"]
    F["Mapper"]
    G["Breed Objects"]

    A --> B
    B -->|"Cache hit"| C
    B -->|"Cache miss"| D
    D --> E
    E --> F
    F --> G
    G --> B

    style B fill:#d8f2df,stroke:#39865c,color:#172b20
    style C fill:#fff0c9,stroke:#af862d,color:#382b10
```

### How Caching Works

`CachedBreedProvider` operates between `BreedService` and the real Cat/Dog providers.

- **Cache hit:** Previously stored breed data is returned.
- **Cache miss:** Data is fetched through the real provider and stored.
- **Cache expired:** Fresh data is retrieved during the next request.

The cache uses a one-hour Time To Live (TTL).

Additional protections include:

- Threading locks to prevent unnecessary simultaneous downloads.
- Deep copies to protect cached data from accidental modification.
- Separate cached collections for Cats and Dogs.
- Shared proxy instances across `BreedService` objects within the same Python process.

### OOP Class Structure

```mermaid
classDiagram
    direction TB

    class BreedProvider {
        <<abstract>>
        +get_breeds()
        +get_breed_info(name)
    }

    class CachedBreedProvider {
        <<Proxy>>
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

    BreedService --> BreedProvider : uses
    CachedBreedProvider --> BreedProvider : wraps
```

The proxy implements the existing `BreedProvider` interface, allowing the same caching implementation to work with either Cat or Dog providers.

This follows the principle of **separation of concerns**: the real providers remain responsible for fetching and mapping data, while the proxy handles caching.

---

## 4. Background Preloading

### Previous Issue

Although caching improved repeated searches, the first request could still be slow because the cache was initially empty.

### Implemented Solution

Background preloading, also known as **cache warming**, was introduced to prepare breed data during application startup.

The application starts two concurrent background tasks to preload Cat and Dog breed collections.

### Preloading Architecture

```mermaid
flowchart TB
    A["Streamlit App Starts"]
    B["Background Preloader"]
    C["Cat Cache Proxy"]
    D["Dog Cache Proxy"]
    E[("107 Cat Records")]
    F[("283 Dog Records")]
    G["User Searches"]

    A --> B
    B --> C
    B --> D

    C --> E
    D --> F

    G --> C
    G --> D

    style B fill:#dbeafe,stroke:#3b82f6,color:#1e3a8a
    style C fill:#d8f2df,stroke:#39865c,color:#172b20
    style D fill:#d8f2df,stroke:#39865c,color:#172b20
```

### How Preloading Works

1. Streamlit starts the background preloader.
2. Two worker threads begin loading Cat and Dog breed records concurrently.
3. Data is stored through the existing shared caching proxies.
4. The application remains usable while preloading continues.
5. Subsequent searches reuse the prepared data when available.

Both preloading and normal breed searches access the same cached provider instances.

This avoids maintaining separate caching systems.

### Observed Preloading Performance

| Data | Loading Time |
|---|---:|
| 107 Cat breeds | 0.67 seconds |
| 283 Dog breeds | 1.36 seconds |

These measurements were recorded during local testing. Loading times may vary depending on external API performance.

---

## 5. Groq Agent Performance Optimization

### Previous Issue

After implementing caching, breed retrieval became significantly faster. However, overall AI responses remained slow.

For example:

| Operation | Execution Time |
|---|---:|
| Cached Chihuahua lookup | 19 ms |
| Total Groq API time | Approximately 55 seconds |

This indicated that the remaining performance bottleneck was primarily associated with Groq processing rather than breed data retrieval.

### Implemented Optimizations

| Optimization | Purpose |
|---|---|
| Shorter system prompt | Reduce repeated instructions sent to Groq |
| Compact tool schemas | Remove duplicated tool descriptions |
| Limited conversation history | Prevent requests from growing indefinitely |
| Smaller tool results | Reduce unnecessary breed information sent to the model |
| Optimized agent loop | Avoid unnecessary tool-selection rounds |
| Configurable Qwen reasoning | Allow different reasoning and performance settings |
| Streaming responses | Display text progressively |
| Timeout and retry configuration | Improve request control and error handling |

### Reduced Tool Result Size

Previously, the search tool could send up to 20 detailed breed records to Groq.

The updated implementation sends up to three candidates per species to the model while preserving the complete result in the application.

Tool-schema metadata was also reduced from approximately **8,030 bytes to 1,919 bytes**, representing a reduction of about 76%.

This reduces repeated request data without modifying the underlying breed retrieval logic.

### Updated Agent Architecture

```mermaid
flowchart TB
    A["User Question"]
    B["Prepare Compact Context"]
    C["Groq Selects Tool"]
    D["PetCare Tool"]
    E["BreedService + Cache"]
    F["Compact Tool Result"]
    G["Groq Generates Answer"]
    H["Streamlit Displays Answer"]

    A --> B --> C
    C -->|"Tool needed"| D
    D --> E
    E --> F
    F --> G
    C -->|"No tool needed"| G
    G --> H

    style B fill:#dbeafe,stroke:#3b82f6,color:#1e3a8a
    style E fill:#d8f2df,stroke:#39865c,color:#172b20
    style F fill:#dbeafe,stroke:#3b82f6,color:#1e3a8a
```

For a typical successful tool-assisted request:

1. Groq identifies the appropriate tool.
2. The selected Python tool executes.
3. A compact tool result is returned to Groq.
4. Groq generates the final answer.

The updated agent normally completes this process using two model requests.

---

## 6. Response Streaming and User Experience

Previously, the application waited for the complete Groq response before displaying the answer.

The updated implementation supports progressive streaming of final tool-assisted responses.

This allows users to begin reading while the remaining response is still being generated.

The system prompt was also improved to encourage:

- Natural and friendly language.
- Shorter, clearer explanations.
- Practical breed recommendations.
- Simple explanations when information is unavailable.
- Consistent PetCare AI identity developed by Group 6 at Metropolia University of Applied Sciences.

The existing SQLite persistence system remains unchanged. Complete user and assistant messages continue to be stored through the existing database services.

---

## 7. Performance Results

The following results were recorded during local testing.

### Before Optimization

Some requests required approximately **38–56 seconds**.

Even after caching reduced breed retrieval to milliseconds, the Groq API sometimes required tens of seconds to generate the final response.

### After Optimization

| Measurement | Observed Result |
|---|---:|
| Cached search tool execution | 2–35 ms |
| Total tool-assisted response | Approximately 1.04–1.84 seconds |
| First visible text in one test | 802 ms |
| Care-plan tool execution | 43 ms |
| Total care-plan response | 1.41 seconds |

### Performance Comparison

```text
BEFORE OPTIMIZATION

User
  ↓
External API
  ↓
Breed Tool
  ↓
Groq Processing
  ↓
Final Answer

Total: Approximately 40–55 seconds


AFTER OPTIMIZATION

User
  ↓
Cached Breed Tool
  ↓
Optimized Groq Processing
  ↓
Streamed Answer

Total: Approximately 1–2 seconds
       in several local tests
```

The observed improvement is substantial.

However, multiple optimizations were applied together, so the exact contribution of each change has not been measured independently.

The results also depend on external API latency, Groq availability, and provider queue times.

---

## 8. Testing and Verification

Automated tests cover the following areas:

- Breed searching and unsupported filters.
- Cache hits, misses, expiration, and failures.
- Concurrent cache access.
- Background preloading.
- Agent request handling.
- Tool-result compaction.
- Response streaming.
- Error handling.
- Debug logging and privacy protections.

### Latest Recorded Verification

**116 automated tests passed.**

```bash
python3 -m unittest discover -s tests -p 'test_*.py'
```

Additional live testing is recommended to evaluate response quality, tool selection, and performance under different conditions.

---

## 9. Current Limitations

The optimizations introduce several trade-offs:

- Cached breed data remains in memory and is cleared when the application process restarts.
- Cached data may remain unchanged for up to one hour.
- Background preloading performs API requests even when no breed search occurs.
- Groq receives a limited set of breed candidates, potentially reducing comparison options.
- Older conversation context may be omitted to control request size.
- The optimized agent loop is primarily suited to straightforward tool workflows.
- Lower reasoning effort may affect complex questions.
- External Groq queue times and rate limits remain outside application control.

Reasoning effort is configurable through `GROQ_REASONING_EFFORT`, allowing further performance and response-quality comparisons.

---

## 10. Summary

The Sprint 2 changes focus on two main areas.

### 1. Breed Data Retrieval

The Caching Proxy and background preloading reduce repeated external API calls and prepare breed data before user requests.

### 2. AI Agent Performance

Smaller model inputs, optimized tool execution, configurable reasoning, and streaming improve response speed and user experience.

The existing breed data pipeline remains intact:

```text
BreedService
     ↓
CachedBreedProvider
     ↓ (Cache miss only)
CatBreedProvider / DogBreedProvider
     ↓
Cat API / Dog API
     ↓
Mapper
     ↓
Breed Domain Objects
```

The application demonstrated significantly faster responses during local testing, with several requests completing in approximately 1–2 seconds compared with the previous delays of tens of seconds.

**Overall, these changes improve data retrieval and AI agent performance while preserving the existing software architecture.**

The `test_sprint_2` branch is available for team review and further testing before merging.
