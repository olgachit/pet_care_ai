# PetCare AI — Sprint 1 System Architecture

## 1. System Overview

PetCare AI is an AI-powered pet information assistant developed as part of the Neural Network Project course. This document describes the system architecture implemented during Sprint 1. The application allows users to ask questions about dogs, cats, breed characteristics, pet care, and responsible pet ownership.

The system integrates a Streamlit user interface, a Qwen-based AI agent, LangChain tools, application services, external pet information APIs, and a SQLite database.

The main architectural components are:

- **Streamlit UI:** Provides the interface through which users submit questions and receive responses.
- **AI Agent:** Interprets user requests, decides whether a tool is required, and generates responses. The current Streamlit application uses Qwen through Groq.
- **LangChain Tools:** Expose pet-related functions for breed searching, breed information retrieval, and care-plan generation.
- **Service Layer:** Coordinates business logic, breed filtering, and care-plan generation.
- **Provider and API Layer:** Retrieves information from the Dog API and The Cat API.
- **Mapper and Model Layer:** Converts external API responses into standardized `Breed` objects.
- **Database Service:** Manages conversation records, messages, and tool execution logs.
- **SQLite Database:** Stores conversation history and recorded tool executions.

The architecture supports two main workflows: pet information retrieval and conversation/execution-history management.

The local Qwen model is also implemented and used in Google Colab for evaluation. However, the current Streamlit interface integrates the Groq-based agent.

## 2. High-Level System Architecture

The following diagram illustrates the PetCare AI workflow implemented during Sprint 1, starting with the user submitting a request and ending with the user receiving the assistant's response.

The AI agent can either answer directly or invoke an appropriate LangChain tool. When a tool is invoked, the application retrieves the necessary data through its service and provider layers before returning the result to the agent.

Conversation messages and Groq tool execution records are handled separately through the database service.

```mermaid
flowchart TD
    USER1["User submits a pet-care question"]
    UI["Streamlit User Interface"]
    AGENT["Groq Qwen AI Agent"]
    DECISION{"Tool required?"}

    TOOLS["LangChain PetCare Tools"]
    SERVICE["Service Layer"]
    DATA["Breed Data Pipeline: Providers, API Clients, Cat/Dog APIs, Mappers"]
    RESULT["Tool result returned to agent"]

    RESPONSE["Agent generates response"]
    DISPLAY["Streamlit displays response"]
    USER2["User receives the answer"]

    DB["Database Service"]
    SQLITE[("SQLite: Conversations, Messages, Tool Executions")]

    USER1 --> UI
    UI --> AGENT
    AGENT --> DECISION

    DECISION -->|No| RESPONSE
    DECISION -->|Yes| TOOLS

    TOOLS --> SERVICE
    SERVICE -->|Retrieve data when needed| DATA
    DATA --> RESULT
    SERVICE -->|Result without external retrieval| RESULT
    RESULT --> RESPONSE

    RESPONSE --> DISPLAY
    DISPLAY --> USER2

    UI -.->|Conversation and messages| DB
    AGENT -.->|Tool execution logging| DB
    DB --> SQLITE
```

## 3. Pet Information Flow

The pet information workflow begins when a user submits a question through the Streamlit interface.

The Groq Qwen agent interprets the request and determines whether an external tool is necessary. If a tool is required, the agent invokes the appropriate LangChain tool, which communicates with the service layer.

The service layer handles breed retrieval, filtering, or care-plan generation. When breed information is required, the relevant Provider retrieves data through the Cat or Dog API client. The Mapper converts the returned API data into standardized `Breed` objects.

The processed information is returned through the service and tool layers to the agent, which generates a response for the user.

For requests that do not require external information, the agent may generate a response without invoking a tool.

### 3.1 Pet Information Sequence Diagram

```mermaid
sequenceDiagram
    autonumber

    actor User
    participant UI as Streamlit UI
    participant Agent as Groq Qwen Agent
    participant Tool as LangChain Tool
    participant Service as Service Layer
    participant Provider as Breed Provider
    participant Client as API Client
    participant API as Cat / Dog API
    participant Mapper as Breed Mapper

    User->>UI: Submit pet-related question
    UI->>Agent: Forward user request

    alt Tool required
        Agent->>Tool: Invoke selected tool
        Tool->>Service: Execute requested operation

        opt Breed information required
            Service->>Provider: Request breed data
            Provider->>Client: Fetch breed records
            Client->>API: Send API request
            API-->>Client: Return raw JSON
            Client-->>Provider: Return API response
            Provider->>Mapper: Normalize raw records
            Mapper-->>Provider: Standardized Breed objects
            Provider-->>Service: Return breed information
        end

        Note over Service: Apply filters or generate care plan

        Service-->>Tool: Return processed result
        Tool-->>Agent: Return structured tool response

    else No tool required
        Note over Agent: Generate response directly
    end

    Agent-->>UI: Return final response
    UI-->>User: Display assistant's answer
```

### 3.2 Available LangChain Tools

The AI agent can invoke three PetCare tools depending on the user's request:

| Tool | Responsibility |
|---|---|
| `search_pets_tool` | Searches for cat or dog breeds using filters such as size, shedding, energy level, and apartment suitability. |
| `get_breed_info_tool` | Retrieves detailed information about a specific breed. |
| `create_care_plan_tool` | Generates a basic care and adoption preparation checklist for a selected breed. |

These tools provide a controlled interface between the AI agent and the application's service layer. The agent does not need to interact directly with external API clients, Providers, or Mappers.

## 4. Conversation and Execution-History Flow

PetCare AI uses SQLite to persist conversation information and tool execution records. This workflow operates alongside the pet information retrieval process.

The Streamlit application creates a conversation when a session begins and reuses its conversation ID to associate subsequent messages and tool executions with that conversation.

The database service manages interactions with SQLite, allowing application components to store and retrieve information without directly executing SQL queries.

### 4.1 Conversation and Database Sequence Diagram

```mermaid
sequenceDiagram
    autonumber

    actor User
    participant UI as Streamlit UI
    participant Agent as Groq Qwen Agent
    participant Tool as LangChain Tool
    participant DB as Database Service
    participant SQLite as SQLite Database

    User->>UI: Submit a question

    UI->>DB: Create or reuse conversation
    DB->>SQLite: Store or retrieve conversation
    SQLite-->>DB: Conversation information
    DB-->>UI: Conversation ID

    UI->>DB: Save user message
    DB->>SQLite: Insert message record

    UI->>Agent: Process question

    opt Tool invoked
        Agent->>Tool: Execute selected tool
        Tool-->>Agent: Return tool result
        Agent->>DB: Record tool execution
        DB->>SQLite: Insert tool execution record
    end

    Agent-->>UI: Return final answer

    UI->>DB: Save assistant response
    DB->>SQLite: Insert message record

    UI-->>User: Display assistant response
```

### 4.2 Database Responsibilities

The SQLite database supports three main types of records:

| Record | Responsibility |
|---|---|
| Conversations | Identifies and organizes individual user-assistant conversations. |
| Messages | Stores user questions and assistant responses associated with conversations. |
| Tool executions | Records tool invocation details, including the tool name, arguments, and execution information. |

The database service also provides functionality for retrieving stored records, including tool execution history for a particular conversation.

### 4.3 Implementation Considerations

The Groq-based agent supports SQLite tool execution logging during the application workflow.

The Local Qwen implementation also supports optional SQLite tool execution logging when a valid `conversation_id` is provided. Unlike the Groq agent, Local Qwen is not currently integrated into the Streamlit user interface.

Tool execution logging and conversation-message storage are distinct operations. Requests that do not invoke tools can still have conversation and message records without corresponding tool execution records.

The database is used for conversation persistence and execution history, while breed information is retrieved through the external API provider and service layers.

## 5. System Components and Responsibilities

PetCare AI follows a layered architecture that separates user interaction, AI processing, business logic, external data retrieval, and database persistence.

Each component has a defined responsibility, allowing individual parts of the application to be developed, tested, and maintained independently.

### 5.1 Component Overview

| Component | Responsibility |
|---|---|
| Streamlit UI | Provides the user interface for submitting questions, displaying responses, and managing conversations. |
| Groq Qwen Agent | Interprets user requests, selects appropriate LangChain tools when necessary, and generates responses. |
| Local Qwen Agent | Provides a locally executed AI agent implementation used for development and evaluation. |
| LangChain Tools | Connect AI agents to application services through structured tool interfaces. |
| BreedService | Coordinates breed information retrieval, searching, and filtering. |
| Care Plan Service | Generates basic care and adoption preparation checklists using available breed information. |
| Breed Providers | Retrieve breed data through the appropriate external API clients and coordinate data normalization. |
| API Clients | Handle communication with The Cat API and The Dog API. |
| Breed Mappers | Convert API-specific JSON responses into standardized `Breed` objects. |
| Breed Model | Provides a consistent representation of cat and dog breed information. |
| Database Service | Manages conversation creation, message persistence, and tool execution records. |
| SQLite Database | Stores conversations, messages, and recorded tool executions. |

### 5.2 Separation of Responsibilities

The Streamlit interface handles user interaction without directly implementing breed retrieval or data normalization.

The AI agent interprets natural-language requests and uses LangChain tools to access application functionality. These tools act as an interface between the agent and the service layer.

The service layer contains the application's business logic. It uses Providers to obtain breed information and applies the necessary processing before returning results.

Providers and Mappers isolate differences between external API formats. Both cat and dog information are represented using the same standardized `Breed` model, allowing the rest of the application to work with a consistent data structure.

Database operations are handled separately through the database service. This separation allows conversation history and tool execution records to be managed independently of external breed information retrieval.

### 5.3 External Integrations

PetCare AI uses the following external integrations:

| Integration | Purpose |
|---|---|
| The Cat API | Retrieves information about cat breeds. |
| The Dog API | Retrieves information about dog breeds. |
| Groq API | Provides remote inference for the Groq-hosted Qwen agent. |

External breed data is normalized before being returned to the application services and AI agent.

The SQLite database is used for conversation persistence and execution history rather than as the primary source of breed information.

### 5.4 Architectural Design

The application uses several software design principles to maintain separation between components:

- **Adapter Pattern:** Cat and Dog Providers implement a common interface despite differences between the external APIs.
- **Facade Pattern:** `BreedService` provides a centralized interface for breed retrieval and filtering.
- **Mapper:** Converts external API data into standardized application models.
- **Composition:** The `Breed` model contains related objects representing lifespan, weight, traits, and images.
- **Separation of Concerns:** User interaction, AI processing, service operations, external data retrieval, and database persistence are handled by different components.

The detailed implementation of these patterns is documented separately in the project's data-pipeline and design-pattern documentation.

## 6. Implementation Status and Known Limitations

This section summarizes the implementation status of the main components at the end of Sprint 1 and identifies limitations of the current architecture.

### 6.1 Implementation Status

| Component or Feature | Status | Description |
|---|---|---|
| Streamlit user interface | Implemented | Provides the AI Assistant interface for submitting questions and displaying responses. |
| Groq Qwen agent | Implemented | Processes user requests and supports tool invocation through Groq. |
| Local Qwen agent | Implemented | Runs locally for development and evaluation, not integrated into the current Streamlit interface. |
| LangChain pet-care tools | Implemented | Three tools support breed searching, breed information retrieval, and care-plan generation. |
| Cat and Dog API integration | Implemented | Retrieves external breed information through dedicated API clients. |
| Providers and Mappers | Implemented | Retrieve and normalize external API data into standardized Breed objects. |
| BreedService | Implemented | Provides centralized breed retrieval, searching, and filtering. |
| Care Plan Service | Implemented | Generates basic care and adoption preparation checklists. |
| SQLite database | Implemented | Stores conversations, messages, and tool execution records. |
| Streamlit conversation persistence | Implemented | Creates conversation records and saves user and assistant messages. |
| Groq tool execution logging | Implemented | Records tool execution details when a conversation ID is available. |
| Local Qwen tool execution logging | Implemented | Supports optional SQLite tool execution logging when a valid conversation ID is provided. |
| Additional Streamlit features | Planned | Explore Breeds, Find Your Pet, and Care Checklists are represented as future application features. |

### 6.2 Known Architectural Limitations

**External API dependency**

Breed information is retrieved through external Cat and Dog API integrations. Availability, response times, and data completeness therefore depend partly on these external services.

**Incomplete source data**

External APIs may provide incomplete or inconsistent breed attributes. The Mapper layer standardizes available data, but missing information cannot always be recovered.

**Separate AI execution environments**

The Streamlit application currently uses the Groq-hosted Qwen agent. Local Qwen operates separately and requires an appropriate local or notebook execution environment.

**Tool invocation consistency**

The AI agent can generate responses without invoking tools. This is appropriate for general questions, but data-dependent requests may require additional validation to ensure the relevant tools are selected.

**Database scope**

SQLite supports conversation persistence and tool execution history. It is not currently the primary source for breed information, which is retrieved through the external API and service layers.

**Performance considerations**

External API requests, model inference, and tool execution can affect response times. The local model may also experience slower inference when optimized GPU operations are unavailable.

### 6.3 Future Improvements

Future development could improve the system by:

1. Strengthening tool-selection consistency for requests requiring verified breed information.
2. Expanding automated verification of SQLite conversation and tool execution retrieval across both AI agent implementations.
3. Introducing local storage or caching for breed information to reduce repeated external API requests.
4. Expanding and integrating the additional Streamlit application features.
5. Improving error handling, response reliability, and performance monitoring.

These improvements can be introduced without fundamentally changing the existing separation between the user interface, AI agents, tools, services, providers, and database components.

## 7. Related Documentation

The following project documents provide further technical details:

| Document | Purpose |
|---|---|
| [Data Pipeline](docs/DATA_PIPELINE_AND_DESIGN_PATTERNS.md) | Describes API integration, Providers, Mappers, standardized Breed models, and architectural design patterns. |
| [Sprint 1 model evaluation report](docs/MODEL_EVALUATION.md) | Documents the AI assistant evaluation scenarios, results, limitations, and recommendations from Sprint 1. |
| [Model Evaluation Notebook](notebooks/PetCare_AI_Model_Evaluation.ipynb) | Contains the evaluation code, model responses, tool traces, and recorded results. |

This architecture document describes the PetCare AI system and its user-facing workflows as implemented during Sprint 1. The supporting documentation provides further implementation and evaluation details.