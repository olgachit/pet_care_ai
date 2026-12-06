# PetCare AI

**An AI-powered pet companion for prospective and existing pet owners.**

PetCare AI helps users explore dog and cat breeds, understand breed characteristics, manage pet profiles, and receive practical pet-care guidance through a conversational AI assistant.

The project combines language models, LangChain tool calling, the Model Context Protocol (MCP), external breed APIs, trusted pet-care resource search, and SQLite persistence.

The project was developed incrementally through two main development milestones: Sprint 1 established the AI assistant and its tool-calling workflows, while Sprint 2 introduced a reusable MCP server and integrated MCP-based tool execution into the application.

---

## Project Links

- **GitHub Repository:** [View the source code](https://github.com/olgachit/pet_care_ai.git)
- **Trello Board:** [View the project board](https://trello.com/b/Mn31IIVd)
- **Documentation:** See the [`docs/`](docs/) folder for project setup, architecture, database design, MCP integration, sprint backlogs and evaluation records.

---

## Features

### Currently implemented

- **AI assistant:** Conversational assistant that uses tool calling to retrieve pet information and respond to user requests.
- **Breed discovery:** Search and explore dog and cat breeds using available breed data.
- **Breed recommendations:** Find suitable breeds based on user preferences and requirements.
- **Breed information:** Retrieve available information such as size, energy level, shedding, temperament, and suitability for different living environments.
- **Care guidance:** Generate basic care and adoption-preparation checklists.
- **MCP integration:** Expose selected PetCare AI tools through a reusable MCP server and connect the application to it using LangChain's MCPAdapter.
- **Trusted resource search:** Search approved veterinary and pet-care sources through the resource-search tool.
- **Model selection:** Compare a Groq-hosted Qwen model with a locally running Qwen model.
- **User authentication:** Support user accounts and persistent login sessions.
- **Database:** Store users, conversations, messages, pet and recommendation profiles, and tool-execution records in SQLite.

### Example interaction

A user might ask:

```text
I live in an apartment and am looking for a calm, low-shedding dog suitable for a first-time owner. Can you recommend some breeds?
```

The assistant processes the request and can use the breed-search tool to retrieve matching information from the available data sources before generating a response.

---

## Sprint 3 - RAG, Deep Agents and A2A

###  Technical Documentation

Detailed documentation for the multi-agent implementation is available here:

- [A2A and Deep Agents Architecture](docs/A2A_AND_DEEP_AGENTS.md) — explains the four specialist agents, shared A2A infrastructure, MCP integration, Deep Agents Concierge, Reviewer subagent, execution workflows, and Mermaid sequence diagrams.

Additional Sprint 3 evaluation documentation re maintained separately under `docs/`.

## Sprint 2 - MCP Integration

PetCare AI includes its own MCP server, allowing compatible MCP clients to discover and use selected pet-care tools.

Sprint 2 introduced the `Model Context Protocol (MCP)` to make selected PetCare AI capabilities available through a reusable MCP server.

The application connects its Groq agent to the local MCP server using LangChain's `MCPAdapter`. The server uses the official **Python MCP SDK** and the standard `stdio` transport.


### MCP server tools

The MCP server exposes three tools:

| MCP tool | Responsibility| 
|----------|---------------|
| `search_pets_mcp` | Searches dog and cat breeds using available criteria | 
| `get_breed_info_mcp` | Retrieves information about a specific breed | 
| `search_pet_care_resources_mcp` | Searches approved external pet-care and veterinary resources | 

The application also retains its local `create_care_plan_tool` for the adoption checklist workflow. This tool is not exposed through the MCP server.

> Resource search: **Tavily** is used as the backend search provider for the resource-search tool. It is not a separate MCP server.

### MCP architecture

```mermaid
graph TD
    A[User] --> B[Streamlit Application]
    B --> C[Groq AI Agent]
    B --> Q[(SQLite Database)]

    C --> D{Tool Needed?}

    D -->|No| E[Generate Direct Response]
    D -->|Yes| F[Tool Selection and Execution]

    F --> G[MCPAdapter Client]
    G --> H[PetCare AI MCP Server]

    H --> I[Breed Search]
    H --> J[Breed Information]
    H --> K[Pet-Care Resource Search]

    F --> L[Local Care Plan Tool]

    I --> M[Dog API / The Cat API]
    J --> M
    K --> N[Approved Sources via Tavily]

    M --> O[Tool Results]
    N --> O
    L --> O

    O --> Q
    E --> P[Final Response]
    P --> Q
    P --> B

    classDef user fill:#FFF0E6,stroke:#E8A77D,stroke-width:2px,color:#593B2B;
    classDef app fill:#EAF3FF,stroke:#8BB8E8,stroke-width:2px,color:#24476B;
    classDef agent fill:#F0EAFE,stroke:#B29AE8,stroke-width:2px,color:#49366F;
    classDef decision fill:#FFF5D9,stroke:#E6C36F,stroke-width:2px,color:#69521C;
    classDef mcp fill:#E5F5ED,stroke:#83C5A1,stroke-width:2px,color:#24583B;
    classDef local fill:#FCEAF1,stroke:#D99AB5,stroke-width:2px,color:#713B53;
    classDef external fill:#E8F7F8,stroke:#83C5CA,stroke-width:2px,color:#28575B;
    classDef result fill:#F1F3F5,stroke:#ADB5BD,stroke-width:2px,color:#343A40;
    classDef database fill:#FFF0F5,stroke:#D99BB4,stroke-width:2px,color:#713B53;

    class A user;
    class B app;
    class C agent;
    class D decision;
    class E,F,G agent;
    class H,I,J,K mcp;
    class L local;
    class M,N external;
    class O,P result;
    class Q database;

    linkStyle default stroke:#9AA5B1,stroke-width:1.5px;
```

See [MCP Integration](docs/MCP_INTEGRATION.md) for the architecture, implementation, and testing details.

---

## Technology Stack

| Area | Technologies |
|---|---|
| User interface | Streamlit |
| Programming language | Python |
| LLM integration | LangChain |
|MCP implementation | Python MCP SDK, LangChain MCPAdapter |
| Hosted model | Qwen 3.8 27B through Groq|
| Local model | Qwen 3.5 4B |
| External data | Dog API and The Cat API |
| Pet-care resource search | Tavily |
| Database | SQLite |
| Model evaluation | Groq and local Qwen comparison |
|Development environment | Google Colab and Visual Studio Code |

---

## Project Structure

```text
pet_care_ai/
    ├── app/                # Streamlit application and user interface
    ├── data/               # Local SQLite database files
    ├── docs/               # Project documentation
    ├── notebooks/          # Experiments and model evaluation
    ├── src/                # Application logic
    │    ├── agents/        # LLM agents and model setup
    │    ├── apis/          # External API clients
    │    ├── database/      # SQLite connection and persistence 
    │    ├── mappers/       # External API data mapping and normalization
    |    ├── mcp_server/    # PetCare AI MCP server
    │    ├── mcp_client/    # Application MCP client connection
    │    ├── models/        # Application  data models
    │    ├── providers/     # Data-source and external-service providers
    │    ├── services/      # Application services and business logic
    │    └── tools/         # LangChain tools
    ├── tests/              # Tests
    ├── .gitignore
    ├── README.md
    └── requirements.txt
```

---

## Getting Started

### 1. Install Dependencies

Install the required Python packages:
```python
pip install -r requirements.txt
```

### 2. Configure Environment Variables

Required API credentials should be configured securely using environment variables, a .env file, or Google Colab secrets.

Depending on the features being used, the project may require environment variables such as:
```text
GROQ_API_KEY=your_groq_api_key
CAT_API_KEY=your_cat_api_key
TAVILY_API_KEY=your_tavily_api_key
```

> Never commit real API keys or .env files to the repository.

### 3. Set Up the Database

PetCare AI uses SQLite for application persistence.

The database includes the following tables:

| Table | Purpose |
|-------|---------|
| users | Registered user accounts |
| auth_sessions | Persistent login sessions |
| pets | Users' pet profiles |
| recommendation_profiles | Pet and breed recommendation preferences |
| conversations | Chat conversation records |
| messages | User and assistant messages |
| tool_execution_logs | Tool execution history, results, status, and related metadata |

Breed information is retrieved from external APIs rather than maintained as a local breed database.

See the [Database Documentation](docs/DATABASE_DOCUMENTATION.md) for database schema and initialization instructions.

### 4. Run the Application

Follow the [Setup Guide](docs/SETUP.md) for complete local and Google Colab setup instructions, environment configuration, database initialization, and application startup.

The application can be launched locally using:
```bash
streamlit run app/Home.py
```

---

## Documentation

Additional project documentation is available in the docs/ folder:

- [API Documentation](docs/API_DOCUMENTATION.md)
- [System Architecture](docs/ARCHITECTURE.md)
- [Data Pipeline and Design Patterns](docs/DATA_PIPELINE_AND_DESIGN_PATTERNS.md)

---

## Sprint 1 – AI Assistant and Model Evaluation

Sprint 1 established the assistant-level workflow and evaluated the integrated system from the perspective of a user's task.

The evaluation examines the workflow:

```text
User Request
    ↓
AI Model
    ↓
Tool Selection
    ↓
Tool Execution
    ↓
External API / Database
    ↓
Final Answer
```

The evaluation compares the Groq-hosted and locally running Qwen configurations across representative scenarios.

The scenarios examine:

- Tool selection
- Argument extraction
- Tool execution
- External API retrieval
- Database persistence and retrieval
- Final-answer grounding
- Edge and failure handling
- Execution time

The evaluation also checks observed answers against the actual tool results rather than only evaluating whether the responses sound plausible.

See the [Sprint 1 Model Evaluation Report](docs/MODEL_EVALUATION.md)

---

## Model Configurations

The project currently compares two model configurations.

**Hosted Model - Qwen 3.8 27B through Groq**

Uses the Groq API to access the hosted Qwen model for conversational responses and tool calling.

**Local Model - Qwen 3.5 4B**

Runs in a Google Colab GPU environment for model evaluation.

The model comparison evaluates whether both configurations can:

- Select appropriate tools
- Extract valid tool arguments
- Execute the available tools
- Generate responses grounded in returned data
- Record tool executions in SQLite
- Detect edge / failure scenario

---

## Current Limitations

- Breed information depends on the availability and completeness of external API data.
- Recommendations are limited by the attributes and filters supported by the available breed data.
- Model responses can vary between runs.
- AI-generated responses may occasionally include claims beyond the returned tool data and should be evaluated against retrieved results.
- Trusted resource search depends on the availability of the search provider and approved external sources.
- Local model performance depends on available hardware and GPU resources.
- The current implementation focuses on dogs and cats.

---

## Future Improvements

Potential future improvements include:

- More personalised care plans
- Dietary guidance and food recommendations
- Multi-Agent system
- Grounded responses using RAG
- Expanded automated testing
- Further model evaluation and optimization

---

## Project Team

Developed by:

- Dinal Maha Vidanelage
- Olga Chitembo
- Sandip Ranjit
- Twe He Gam Aung

As part of the **Neural Networks course** at **Metropolia University of Applied Sciences**.