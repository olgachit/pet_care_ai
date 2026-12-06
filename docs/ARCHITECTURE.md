# PetCare AI — System Architecture

This document describes the current application architecture, including the Sprint 2 additions. It provides an overview of how the components work together. Detailed implementation explanations are linked in each section.

## Table of Contents

1. [System Overview](#1-system-overview)
2. [High-Level Architecture](#2-high-level-architecture)
3. [Application Components](#3-application-components)
4. [AI Conversation and Tool Flow](#4-ai-conversation-and-tool-flow)
5. [Breed Data Pipeline and Caching](#5-breed-data-pipeline-and-caching)
6. [Accounts, Profiles, and Persistence](#6-accounts-profiles-and-persistence)
7. [Design Decisions](#7-design-decisions)
8. [Runtime Boundaries and Limitations](#8-runtime-boundaries-and-limitations)
9. [Detailed Documentation](#9-detailed-documentation)

## 1. System Overview

PetCare AI helps users explore cat and dog breeds, search for suitable pets, ask pet-care questions, and estimate food requirements. Users can create an account, save multiple pet profiles and lifestyle preferences, and return to saved conversations.

The application has two main paths:

- **AI chat:** A Qwen model hosted by Groq interprets questions. It can answer directly, use PetCare tools through MCP, or generate an adoption checklist through a local tool.
- **Application pages:** Streamlit pages call Python services directly for breed browsing, compatibility searches, and food calculations. These operations do not need an AI model request.

Breed information comes from the Cat and Dog APIs. A local CSV supplements Cat traits. Approved-source resource searches use Tavily. SQLite stores accounts, profiles, conversations, messages, authentication sessions, and tool execution records.

The local Qwen implementation remains a separate development and evaluation path. The Streamlit chat uses the Groq agent.

## 2. High-Level Architecture

```mermaid
flowchart TD
    User["User"] --> UI["Streamlit application"]

    subgraph App["Application Python process"]
        UI --> Chat["Chat component"]
        UI --> Pages["Breed search and calculator pages"]
        Chat --> Agent["Groq agent and request context"]
        Agent <--> Groq["Groq-hosted Qwen"]
        Agent --> Client["MCPAdapter client"]
        Agent --> Local["Local care-plan tool"]
        Pages --> AppServices["Application services"]
        Local --> AppServices
        AppServices --> AppCache["Application breed cache"]
        Preload["Background preloader"] --> AppCache
        Chat --> Context["Saved profile context service"]
        UI --> Auth["Authentication services"]
        UI --> DBServices["Database services"]
        Context --> DBServices
        Auth --> DBServices
        Agent --> DBServices
    end

    subgraph MCP["Local MCP subprocess"]
        Server["PetCare MCP server"] --> Tools["Breed and resource tool wrappers"]
        Tools --> Services["Breed and resource services"]
        Services --> MCPCache["Separate breed cache"]
        Services --> Tavily["Tavily provider"]
    end

    Client <-->|stdio| Server
    AppCache --> Pipeline["Providers, API clients and mappers"]
    MCPCache --> Pipeline
    Pipeline --> APIs["Cat API and Dog API"]
    Pipeline --> CSV["Local Cat trait CSV"]
    Tavily --> Web["Approved pet-care sources via Tavily"]
    DBServices --> SQLite[("SQLite")]
```

The pipeline box represents shared implementation code used in each process. It does not represent a shared running service or shared memory. The MCP subprocess builds its own providers and cache.

## 3. Application Components

| Component | Main files or directory | Responsibility |
|---|---|---|
| Application entry point | `app/Home.py` | Navigation, shared interface, account controls, and startup preloading. |
| Chat interface | `app/components/chat_component.py` | Displays messages, loads conversations, collects optional profile context, and calls the agent. |
| Feature pages | `app/pages/` | AI Assistant, Explore Breeds, Find Your Pet, and Food Calculator. |
| Groq agent | `src/direct_agents/groq_agent.py` | Tool selection, bounded execution loop, answer generation, execution records, and performance metrics. |
| Agent configuration and context | `src/direct_agents/groq_setup.py`, `request_context.py`, `debug_logging.py` | Model settings, compact model inputs, and configurable redacted debug output. |
| MCP client and server | `src/mcp_client/`, `src/mcp_server/` | Tool discovery and invocation across a local stdio connection. |
| Tool interfaces | `src/tools/` | Structured interfaces to breed, care-plan, and resource functionality. |
| Business services | `src/services/` | Breed filtering, adoption checklists, resource-search policy, and user context. |
| Data pipeline | `src/providers/`, `src/apis/`, `src/mappers/`, `src/models/` | Retrieve external data and convert it into consistent domain objects. |
| Authentication | `src/auth/` | Registration, password verification, and persistent login sessions. |
| Persistence | `src/database/` | SQLite connections, schema, users, pets, preferences, conversations, and tool logs. |

The food calculator performs its calculations in `app/components/calc_result.py`. It uses weight, species, age, and activity factors to estimate calories and portions. Breed selection can obtain weight information through `BreedService`; the calculation itself does not call Groq or MCP.

## 4. AI Conversation and Tool Flow

The chat component saves the user's message and passes the question, recent history, and optional saved profile context to the agent. The agent opens an MCP session and discovers tools before requesting a model response. This discovery currently happens even when the model eventually answers without a tool.

### Available agent tools

| Agent-facing tool | Execution route | Purpose |
|---|---|---|
| `search_pets_mcp` | MCP → `search_pets_tool` → `BreedService` | Search breeds by species and available traits. |
| `get_breed_info_mcp` | MCP → `get_breed_info_tool` → `BreedService` | Retrieve a named breed. |
| `search_pet_care_resources_mcp` | MCP → resource tool → resource service → Tavily provider | Find information from approved pet-care sources. |
| `create_care_plan_tool` | Local tool → care-plan service | Generate a basic adoption preparation checklist. |

MCP provides a discoverable interface around existing functionality. It does not replace the breed services or data pipeline. Tavily is an external search provider behind a PetCare MCP tool, rather than an independently integrated external MCP server.

```mermaid
sequenceDiagram
    autonumber
    actor User
    participant UI as Streamlit chat
    participant DB as Database services
    participant Agent as Groq agent
    participant MCP as MCP client and server
    participant Model as Groq Qwen
    participant Service as Tool and service layers

    User->>UI: Send question
    UI->>UI: Display user message
    UI->>DB: Create or reuse conversation and save message
    opt Profile context enabled for signed-in user
        UI->>DB: Read saved pets and preferences
        DB-->>UI: Profile context
    end
    UI->>Agent: Question, history and optional profile context
    Agent->>MCP: Open session and discover tools
    MCP-->>Agent: Tool definitions
    Agent->>Model: Bounded context and tool schemas
    alt Model requests a tool
        Model-->>Agent: Tool name and arguments
        alt MCP tool
            Agent->>MCP: Invoke discovered tool
            MCP->>Service: Execute existing functionality
            Service-->>MCP: Structured result
            MCP-->>Agent: Tool result
        else Local care-plan tool
            Agent->>Service: Execute local checklist tool
            Service-->>Agent: Structured result
        end
        Agent->>DB: Record tool execution when conversation ID exists
        Agent->>Model: Compact result for final answer
        Model-->>Agent: Generated answer
    else Direct answer
        Model-->>Agent: Generated answer
    end
    Agent-->>UI: Answer and execution trace
    Note over Agent,MCP: MCP session closes when the agent call ends
    UI->>DB: Save assistant message
    UI-->>User: Display answer
```

### Performance and response controls

The agent uses a custom Groq tool-calling loop with default limits of three model rounds and three tool calls. It detects repeated tool requests and reserves the last round for answering. Tool results return to the model, which can answer or request another permitted tool call before the final round.

Model input is bounded: recent history uses at most six messages within a 3,000-character budget, saved context has a 1,500-character budget, and questions have a 6,000-character limit. A separate 24,000-byte request guard limits the serialized model request. These are size controls, not exact token counts.

Only a compact copy of tool results is sent back to the model. The fuller results remain available in the execution trace and database logs. Final synthesis after tool use can stream to the UI; direct answers are returned after their model request completes.

Execution traces include model and tool times, request size, token usage, and time to first displayed text. `DEBUG_AGENT_LOGS` controls additional redacted terminal output. Model and reasoning settings come from `GROQ_MODEL_ID` and `GROQ_REASONING_EFFORT`. The Groq SDK has automatic retries disabled; the agent separately implements one retry for HTTP 429 responses.

For discovery, tool schemas, asynchronous execution, and error handling, see [MCP Integration](MCP_INTEGRATION.md).

## 5. Breed Data Pipeline and Caching

Both direct application pages and breed tools reuse `BreedService`. It obtains data through a common provider interface, applies filters, and returns breed objects or structured search reports.

```mermaid
flowchart LR
    Caller["Page or breed tool"] --> Service["BreedService"]
    Service --> Cache{"CachedBreedProvider"}
    Cache -->|Valid cached collection| Result["Copied Breed objects"]
    Cache -->|Missing or expired| Provider["Cat or Dog provider"]
    Provider --> API["API client fetches JSON"]
    API --> Mapper["Species mapper"]
    CSV["resources/cat_traits.csv"] -->|Cat trait enrichment| Mapper
    Mapper --> Breed["Normalized Breed objects"]
    Breed --> Store["Store collection with expiry"]
    Store --> Result
    Result --> Filter["Service filters or finds named breed"]
    Filter --> Caller
```

### Sources and normalized data

Dog data is retrieved across API pages. Cat data is retrieved through its API client and enriched by matching breed IDs against `resources/cat_traits.csv`. The CSV supplies Cat trait values where available; it is separate from the API response. Cat `exercise_minutes` remains unset in the mapper.

Both mappers produce the same `Breed` model, composed of lifespan, weight, traits, and optional image objects. Missing or incompatible source values can affect which filters are reliable. The current implementation must not be described as if every Cat trait comes from the API or every trait is available for every breed.

See [Data Pipeline and Design Patterns](DATA_PIPELINE_AND_DESIGN_PATTERNS.md) for field mapping, source limitations, service filters, class relationships, and tool contracts.

### Cache behavior and process boundaries

`CachedBreedProvider` wraps each real provider. It stores a normalized collection with a default one-hour lifetime. A lock protects loading, and callers receive deep copies so their changes cannot alter the cached collection. Failed refreshes propagate an error rather than serving expired data. Named-breed lookups reuse the collection.

At application startup, a background preloader imports agent modules and warms the application process's Cat and Dog caches concurrently. It does not block the page until both downloads finish.

The MCP server runs in a separate subprocess and therefore has a separate cache. The current client opens a session for each agent invocation. A warm Streamlit cache does not guarantee a warm MCP cache or reuse across chat messages. Within a running process, service instances reuse the default provider proxies.

See [Caching and Background Preloading](CACHING_DOCUMENTATION.md) for the Proxy pattern, cache-aside flow, locking, expiry, and lifecycle diagrams.

### Resource-search pipeline

Resource searches follow a different route: the resource service selects approved sources according to species, topic, and jurisdiction, then the Tavily provider retrieves and normalizes results. Approved domains include Ruokavirasto, AVMA, PDSA, International Cat Care, and the Merck Veterinary Manual. This route does not use the breed cache.

## 6. Accounts, Profiles, and Persistence

Registration and login use authentication services rather than model tools. Passwords are hashed with bcrypt. Persistent sessions use a browser cookie and a hashed session token stored in SQLite. The authentication service validates expiry and supports revocation on logout.

A user can save multiple pets and one recommendation profile containing lifestyle preferences. When profile context is enabled in chat, `user_context_service.py` reads those records and formats them for the agent. Saved data becomes explicit model input for that request; it is not model training or unlimited conversation memory.

| SQLite table | Responsibility |
|---|---|
| `users` | Account identity and password hashes. |
| `auth_sessions` | Hashed session tokens and expiry times. |
| `pets` | Saved pet profiles associated with a user. |
| `recommendation_profiles` | A user's pet preferences and lifestyle information. |
| `conversations` | Conversation identity, ownership, and timestamps. |
| `messages` | User and assistant messages belonging to a conversation. |
| `tool_execution_logs` | Tool arguments, results, status, errors, and execution time. |

Conversation and message persistence are separate from tool logging. A direct model answer can have saved messages without a tool execution record. Full saved conversation history is also separate from the smaller context sent to Groq.

SQLite is not the breed cache. Breed collections are stored in process memory, while account and conversation records persist in the database.

See [Authentication Documentation](AUTHENTICATION_DOCUMENTATION.md) for session and password flows, and [Database Documentation](DATABASE_DOCUMENTATION.md) for the schema, relationships, service functions, and migration process.

## 7. Design Decisions

| Decision | Reason and effect | Detailed reference |
|---|---|---|
| Layered UI, tools, services, and data access | Pages and agents reuse business logic without implementing API mapping themselves. | [Data pipeline](DATA_PIPELINE_AND_DESIGN_PATTERNS.md) |
| Provider adapters and a common `Breed` model | Cat and Dog source formats become consistent application objects. | [Provider and mapper design](DATA_PIPELINE_AND_DESIGN_PATTERNS.md#3-design-patterns-and-oop-principles) |
| `BreedService` as a facade | Provides one interface for collections, named lookup, and breed filtering. | [Breed service](DATA_PIPELINE_AND_DESIGN_PATTERNS.md#25-breed-service-and-reports) |
| Caching Proxy around providers | Reduces repeat downloads without changing the provider interface. | [Caching ADR](CACHING_DOCUMENTATION.md#1-architecture-decision-record-adr) |
| Background preloading alongside lazy loading | Prepares application data early while allowing cache misses to load normally. | [Preloading](CACHING_DOCUMENTATION.md#7-background-preloading-strategy) |
| MCP wrappers around existing tools | Makes selected capabilities discoverable while retaining existing service logic. | [MCP Integration](MCP_INTEGRATION.md) |
| Local care-plan tool alongside MCP tools | Retains the existing checklist execution route in the agent registry. | [Local tool](MCP_INTEGRATION.md#5-local-tool-care-plan-generation) |
| Bounded model context and compact results | Reduces request size and model processing while keeping fuller persistence records. | `src/direct_agents/request_context.py` |
| SQLite behind dedicated services | Centralizes persistent account, profile, and conversation operations. | [Database architecture](DATABASE_DOCUMENTATION.md#2-database-architecture) |

## 8. Runtime Boundaries and Limitations

- **External dependencies:** Chat inference needs Groq. Uncached breed retrieval needs the relevant API. Resource searches need Tavily. Their availability and response times affect the application.
- **MCP startup:** Tool discovery occurs before the first model request, including direct-answer requests. A server startup failure can therefore prevent a chat answer before any tool is selected.
- **Separate caches:** Application preloading does not warm subprocess memory. MCP startup and cache lifetime remain relevant to chat latency.
- **Cat enrichment quality:** The CSV can contain missing values or numeric types that require normalization. The detailed pipeline document records the current filter limitations. CSV changes require reloading the mapper, rather than only waiting for cache expiry.
- **Database setup:** An existing local database must have the current schema, including `auth_sessions`. Initialization and conversation migration are provided by `python3 -m src.database.schema`.
- **Server logging setup:** The current MCP server creates a file handler for `src/mcp_logs/mcp_server.log` and assumes its parent directory exists. Standard output is reserved for stdio protocol messages; diagnostics use standard error and the log file.
- **Evaluation environment:** Local Qwen is separate from the Streamlit production path. Its results and hardware requirements should be assessed separately from Groq.

These describe the current implementation rather than guarantees that every workflow has passed end-to-end evaluation.

## 9. Detailed Documentation

| Document | Read for |
|---|---|
| [Data Pipeline and Design Patterns](DATA_PIPELINE_AND_DESIGN_PATTERNS.md) | API retrieval, Cat CSV enrichment, providers, mappers, domain objects, filters, and OOP relationships. |
| [Caching and Background Preloading](CACHING_DOCUMENTATION.md) | Caching decision, Proxy pattern, cache-aside retrieval, concurrency, and process boundaries. |
| [MCP Integration](MCP_INTEGRATION.md) | MCP server, client, available tools, Groq integration, and integration tests. |
| [Authentication Documentation](AUTHENTICATION_DOCUMENTATION.md) | Registration, bcrypt verification, session cookies, expiry, and logout. |
| [Database Documentation](DATABASE_DOCUMENTATION.md) | Tables, relationships, database services, initialization, and migrations. |
| [Database Testing](DATABASE_TESTING.md) | Database verification approach. |
| [API Documentation](API_DOCUMENTATION.md) | External breed API integration details. |
| [Setup](SETUP.md) | Application installation and startup instructions. |
| [Sprint 1 Model Evaluation](sprint_01/MODEL_EVALUATION.md) | Historical evaluation of the earlier implementation. |

The linked documents provide subsystem detail. This overview describes how those subsystems connect in the current application.
