# PetCare AI

**An AI-powered pet companion for prospective and existing pet owners.**

PetCare AI helps users explore dog and cat breeds, understand breed characteristics, manage pet profiles, and receive practical pet-care guidance through a conversational AI assistant.

The project combines Large Language Models (LLMs), Retrieval-Augmented Generation (RAG), tool calling, the Model Context Protocol (MCP), Agent2Agent (A2A) communication, Deep Agents orchestration, computer vision, external APIs, and SQLite persistence.

Developed across three sprints, the project evolved from an AI-powered pet-care assistant into a more comprehensive application with knowledge-grounded responses, a multi-agent architecture, and image-based pet detection and breed classification.

- **Sprint 1:** Established the conversational AI assistant, tool-calling workflows, external API integrations, database persistence, and model evaluation.

- **Sprint 2:** Introduced a reusable Model Context Protocol (MCP) server and integrated MCP-based tool execution into the application.

- **Sprint 3:** Added Retrieval-Augmented Generation (RAG), an A2A and Deep Agents multi-agent system, and computer vision capabilities using YOLO11n for pet detection and a fine-tuned ResNet18 model for breed classification. The sprint also included comparative evaluation of the new AI capabilities.

---

## 1. Project Links

- **GitHub Repository:** [View the source code](https://github.com/olgachit/pet_care_ai.git)
- **Trello Board:** [View the project board](https://trello.com/b/Mn31IIVd)
- **Documentation:** See the [`docs/`](docs/) folder for project setup, architecture, database design, MCP integration, RAG, A2A and Deep Agents implementation, computer vision, sprint evaluations, and [evaluation records](evaluation/results/).

---

## 2. Features

### 2.1 Currently implemented

**AI Assistant and Pet Information**
- **Conversational AI assistant:** Provides pet-related information and responds to user requests using tool calling.
- **Model selection:** Supports a Groq-hosted Qwen model and a locally running Qwen model.
- **Breed discovery:** Search and explore dog and cat breeds using external breed APIs.
- **Breed recommendations:** Find suitable breeds based on user preferences and requirements.
- **Breed information:** Retrieve available details such as size, energy level, shedding, temperament, and suitability for different living environments.
- **Care guidance:** Generate practical care plans and adoption-preparation checklists.

**Retrieval-Augmented Generation (RAG)**
- **Knowledge-grounded responses:** Retrieve relevant information from a curated pet-care knowledge base and provide it as context to the AI assistants.
- **Vector search:** Use Sentence Transformers embeddings and ChromaDB to index and retrieve relevant pet-care document chunks.
- **Source references:** Display retrieved sources to help users identify the information supporting an answer.

**Multi-Agent System – A2A and Deep Agents**
- **Deep Agents Concierge:** Coordinate complex pet-care requests by delegating tasks to specialist agents.
- **A2A communication:** Enable agents to discover and communicate with other agents through the Agent2Agent protocol.
- **Specialist agents:** Provide separate responsibilities and capabilities through reusable agent infrastructure.
- **Reviewer subagent:** Review delegated work and support the quality of the final response.
- **MCP integration:** Allow agents to access selected PetCare AI tools through the reusable MCP server and client.

**Computer Vision – Pet Detection and Breed Classification**
- **Pet detection:** Use YOLO11n to detect cats and dogs in uploaded images.
- **Breed classification:** Use a fine-tuned ResNet18 model to classify detected pets into 37 dog and cat breed classes.
- **Image validation:** Handle cases such as no detected pet, multiple detected pets, and uncertain breed predictions.

**Application and Data Management**
- **User authentication:** Support user accounts and persistent login sessions.
- **Pet profiles:** Store and manage pet-related information.
- **Database:** Use SQLite to persist users, conversations, messages, pet and recommendation profiles, and tool-execution records.
- **External integrations:** Retrieve breed information from Dog API and The Cat API.
- **Trusted resource search:** Search approved veterinary and pet-care sources using Tavily.

**Example Interaction**

A user might ask:
```text
I live in an apartment and am looking for a calm, low-shedding dog suitable for a first-time owner. Can you recommend some breeds?
```

PetCare AI processes the request using the selected AI assistant and can invoke breed-search tools to retrieve relevant information from external breed APIs. The assistant uses the retrieved results to generate a response with suitable breed recommendations.

Users can also ask pet-care knowledge questions, interact with the multi-agent Concierge for more complex requests, or upload a pet image for detection and breed classification.

---

## Sprint 3 – Advanced AI Capabilities

Sprint 3 expanded PetCare AI with three major capabilities: Retrieval-Augmented Generation (RAG), a multi-agent system using A2A and Deep Agents, and computer vision for pet detection and breed classification.

### 3.1 Retrieval-Augmented Generation (RAG)

PetCare AI uses a shared local RAG pipeline to retrieve relevant information from a curated pet-care knowledge base. Retrieved document chunks are supplied to the direct Groq and Local Qwen assistants to support more relevant, knowledge-grounded responses.

**Technical documentation:** [RAG Implementation](docs/RAG_DOCUMENTATION.md)

### 3.2 Multi-Agent System – A2A and Deep Agents

The multi-agent architecture introduces a Deep Agents Concierge that coordinates tasks and delegates work to specialist agents. A2A enables communication and task delegation between independently discoverable agents, while MCP provides access to selected tools. An internal Reviewer subagent reviews delegated results and supports the quality of the final response.

**Technical documentation:** [A2A and Deep Agents Architecture](docs/A2A_AND_DEEP_AGENTS.md)

### 3.3 Computer Vision – Pet Detection and Breed Classification

PetCare AI includes an image-processing workflow that uses YOLO11n to detect cats and dogs and a fine-tuned ResNet18 model to classify detected pets into 37 breed classes. The ResNet18 model was trained using transfer learning with the Oxford-IIIT Pet dataset.

**Technical documentation:** [Computer Vision and ResNet18 Training](docs/image_classification.md)

### 3.4 Sprint 3 Evaluation

The new capabilities were evaluated through implementation tests and [comparative experiments](notebooks/Sprint_3_Evaluation.ipynb). The evaluation covers the RAG workflow, single-agent and multi-agent behavior, computer-vision performance, and relevant end-to-end and unit tests.

**Comparison documentation:** [Sprint 3 COMPARISON](docs/sprint_03/SPRINT_3_COMPARISON.md)

**Evaluation documentation:** [Sprint 3 Evaluation](docs/sprint_03/SPRINT_3_EVALUATION.md)

---

## 4. Final System Architecture

```mermaid
flowchart TD
    USER[User] <--> APP[Streamlit Application]
    APP -->|uploaded images| VISION[Computer Vision:<br/>YOLO11n and Fine-tuned ResNet18]

    subgraph AGENTS["Agents and Concierge"]
        DIRECT[Direct AI Assistants:<br/>Groq Qwen and Local Qwen]
        MULTI[Deep Agents Concierge:<br/>A2A Multi-Agent System]
        SPECIALISTS[A2A Specialist Agents]
        REVIEWER[Internal Reviewer Subagent]
        MULTI <--> SPECIALISTS
        MULTI <--> REVIEWER
    end

    APP <-->|user messages| DIRECT
    APP <-->|user messages| MULTI
    VISION -->|textual vision results| DIRECT
    VISION -->|textual vision results| MULTI

    DIRECT <--> RAG[Shared RAG Pipeline]
    DIRECT -->|tool results| LOCAL[Local Tool:<br/>create_care_plan_tool]
    LOCAL --> DIRECT

    DIRECT --> MCPCLIENT[MCP Client]
    SPECIALISTS --> MCPCLIENT
    MCPCLIENT -->|MCP requests| MCPSERVER[MCP Server]
    MCPSERVER -->|MCP tool results| MCPCLIENT
    MCPCLIENT -->|tool results| DIRECT
    MCPCLIENT -->|tool results| MULTI

    RAG <-->|embeddings and retrieval| KNOWLEDGE[(Curated Pet-Care Knowledge Base<br/>ChromaDB)]

    APP <--> DB[(SQLite Database)]
    DIRECT <--> DB
    MULTI <--> DB

    classDef app fill:#EAF3FF,stroke:#8BB8E8,color:#24476B
    classDef ai fill:#F0EAFE,stroke:#B29AE8,color:#49366F
    classDef data fill:#E5F5ED,stroke:#83C5A1,color:#24583B
    classDef vision fill:#FFF5D9,stroke:#E6C36F,color:#69521C
    classDef storage fill:#FCEAF1,stroke:#D99AB5,color:#713B53
    classDef agents fill:#d0f0f5,stroke:#0a47c2,color:#080e1a
    classDef tool fill:#e3e8d5,stroke:#0a47c2,color:#080e1a

    style AGENTS fill:#f5f0e4,stroke:#83C5A1,stroke-width:2px,color:#24583B

    class USER,APP app
    class MCPCLIENT,MCPSERVER ai
    class RAG,KNOWLEDGE data
    class VISION vision
    class DIRECT,MULTI,SPECIALISTS,REVIEWER agents
    class DB storage
    class TOOL,LOCAL tool
```

---

## 5. Technology Stack

| Area | Technologies |
| :--- | :--- |
| User interface | Streamlit |
| Programming language | Python |
| LLM integration and orchestration | LangChain, Deep Agents |
| Hosted language model | Qwen 3.8 27B through Groq |
| Local language model | Qwen 3.5 4B |
| Retrieval-Augmented Generation | ChromaDB, Sentence Transformers, all-MiniLM-L6-v2 |
| Agent communication | A2A Python SDK |
| Tool integration | Model Context Protocol (MCP), Python MCP SDK, LangChain MCPAdapter |
| Computer vision – object detection | Ultralytics YOLO11n |
| Computer vision – breed classification | PyTorch, Torchvision, ResNet18 |
| Training dataset | Oxford-IIIT Pet |
| External breed APIs | Dog API, The Cat API |
| Pet-care resource search | Tavily |
| Database and persistence | SQLite |
| Model training and evaluation | Google Colab, PyTorch |
| Development environment | Visual Studio Code, Google Colab |
| Testing | pytest |

---

## 6. Project Structure

```text
pet_care_ai/
    ├── app/                # Streamlit application and user interface
    ├── data/               # Local SQLite database files (created at runtime)
    ├── docs/               # Project documentation
    ├── evaluation/         # Evaluation runners, reports and screenshots
    ├── notebooks/          # Experiments and model evaluation
    ├── resources/          # Knowledge base and model artifacts
    ├── src/                # Application logic
    │    ├── a2a/           # Concierge and specialist agents
    │    ├── apis/          # External API clients
    │    ├── auth/          # User authentication
    │    ├── database/      # SQLite connection and persistence
    │    ├── direct_agents/ # LLM agents and model setup
    │    ├── mappers/       # External API data mapping and normalization
    │    ├── mcp_client/    # Application MCP client connection
    |    ├── mcp_server/    # PetCare AI MCP server
    │    ├── models/        # Application  data models
    │    ├── providers/     # Data-source and external-service providers
    │    ├── rag/           # Embeddings and document retrieval
    │    ├── services/      # Application services and business logic
    │    ├── tools/         # LangChain tools
    │    └── vision/        # Pet detection and breed classification
    ├── tests/              # Tests
    ├── .gitignore
    ├── README.md
    └── requirements.txt
```

---

## 7. Getting Started

To set up and run PetCare AI locally or in Google Colab, follow the [Setup Guide](docs/SETUP.md).

The guide covers:
- Prerequisites and environment setup
- Repository installation and dependency configuration
- API credentials and environment variables
- SQLite database initialization
- AI model configuration
- MCP integration
- Application startup and testing

To launch the application locally after completing the setup:

```bash
streamlit run app/Home.py
```

---

## 8. Documentation

Additional project documentation is available in the docs/ folder:

- [API Documentation](docs/API_DOCUMENTATION.md)
- [System Architecture](docs/ARCHITECTURE.md)
- [Data Pipeline and Design Patterns](docs/DATA_PIPELINE_AND_DESIGN_PATTERNS.md)
- [Database Documentation](docs/DATABASE_DOCUMENTATION.md)

---

## Sprint 1 – AI Assistant and Model Evaluation

Sprint 1 established the conversational AI assistant, its tool-calling workflow, and the initial evaluation of the integrated system from the user's perspective.

The evaluation examines the following workflow:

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

The evaluation compares the Groq-hosted and locally running Qwen configurations across representative user scenarios.

The evaluation focuses on:

- Tool selection
- Argument extraction
- Tool execution
- External API retrieval
- Database persistence and retrieval
- Grounding of final answers in tool results
- Edge cases  and failure handling
- Execution time

Rather than evaluating responses based only on how plausible they sound, the evaluation also checks whether the generated answers accurately reflect the actual tool results.

See the [Sprint 1 Model Evaluation Report](docs/sprint_01/MODEL_EVALUATION.md)

---

## Sprint 2 - MCP Integration

Sprint 2 introduced the **Model Context Protocol (MCP)** to make selected PetCare AI capabilities available through a reusable MCP server.

The application connects its Groq AI agent to the local MCP server through LangChain's MCPAdapter. The server is implemented using the official **Python MCP SDK** and communicates through the standard `stdio` transport.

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
flowchart TD
    A[User] <--> B[Streamlit Application]
    B --> C[Groq AI Agent]
    B <--> Q[(SQLite Database)]

    C --> D{Tool Needed?}

    D -->|No| E[Generate Direct Response]
    D -->|Yes| F[Tool Selection and Execution]

    F -->|MCP Tool Request| G[MCPAdapter Client]
    G -->|MCP Request| H[PetCare AI MCP Server]

    subgraph MCP_TOOLS["MCP Tools"]
        direction TB
        I[Breed Search]
        J[Breed Information]
        K[Pet-Care Resource Search]
    end

    H --> I
    H --> J
    H --> K

    F --> L[Local Care Plan Tool]

    I --> M[Dog API / The Cat API]
    J --> M
    K --> N[Approved Sources via Tavily]

    M --> Z[Tool Results]
    N --> Z

    Z --> G
    G -->|Results Returned| F
    L --> F

    F --> C

    E --> P[Final Response]
    P --> B
    P --> Q

    classDef user fill:#FFF0E6,stroke:#E8A77D,stroke-width:2px,color:#593B2B
    classDef app fill:#EAF3FF,stroke:#8BB8E8,stroke-width:2px,color:#24476B
    classDef agent fill:#F0EAFE,stroke:#B29AE8,stroke-width:2px,color:#49366F
    classDef decision fill:#FFF5D9,stroke:#E6C36F,stroke-width:2px,color:#69521C
    classDef mcp fill:#E5F5ED,stroke:#83C5A1,stroke-width:2px,color:#24583B
    classDef local fill:#FCEAF1,stroke:#D99AB5,stroke-width:2px,color:#713B53
    classDef external fill:#E8F7F8,stroke:#83C5CA,stroke-width:2px,color:#28575B
    classDef result fill:#F1F3F5,stroke:#ADB5BD,stroke-width:2px,color:#343A40
    classDef database fill:#FFF0F5,stroke:#D99BB4,stroke-width:2px,color:#713B53

    style MCP_TOOLS fill:#F0FAF4,stroke:#83C5A1,stroke-width:2px,color:#24583B

    class A user
    class B app
    class C,E,F agent
    class D decision
    class G,H,I,J,K mcp
    class L local
    class M,N external
    class P result
    class Q database

    linkStyle default stroke:#9AA5B1,stroke-width:1.5px
```

See [MCP Integration](docs/MCP_INTEGRATION.md) for the architecture, implementation, and testing details.

---

## 11. Current Limitations

### 11.1 AI Models and API Usage

- Groq API usage is subject to provider rate limits, including input tokens per minute (ITPM) limits. Large requests can exceed these limits and cause HTTP 413 errors.

- Multi-agent workflows can produce large combined contexts when specialist results are passed to the Concierge, potentially exceeding the model's token limits.

- Model responses may vary between runs and may occasionally include information that is not fully supported by retrieved data.

### 11.2 Retrieval-Augmented Generation (RAG)

- RAG responses depend on the coverage, quality, and relevance of the curated pet-care knowledge base.

- Retrieved documents may not always contain sufficient information to answer a question accurately or completely.

- Retrieval and source availability do not guarantee that every generated response is fully grounded in the retrieved information.

### 11.3 A2A and Deep Agents

- Specialist-agent communication depends on the availability and accessibility of the individual agent servers.

- Unavailable or unreachable specialist agents can interrupt delegated workflows.

- Multi-agent orchestration adds context and communication overhead, which can affect execution time and API usage.

### 11.4 Computer Vision

- Pet detection and breed classification depend on image quality, model confidence, and the 37 supported breed classes.

- Predictions outside the supported classes may be uncertain or unavailable.

### 11.5 External Services and Application Scope

- Breed information depends on the availability, accuracy, and completeness of external API data.

- Trusted pet-care resource search depends on Tavily and the availability of accessible external sources.

- Local Qwen inference requires compatible hardware, GPU availability, and sufficient memory.

- The current implementation focuses on dogs and cats.

---

## 12. Future Improvements

Potential future improvements include:

 **Expanded RAG knowledge base:** Add more authoritative veterinary resources and improve document coverage and retrieval quality.

 **Improved multi-agent reliability:** Strengthen specialist-agent availability, error handling, and recovery during delegated workflows.

 **API and token optimization:** Reduce unnecessary context, improve summarization, and handle provider rate limits more effectively.

 **Enhanced pet-care recommendations:** Introduce more personalized care plans, dietary guidance, and food recommendations.

 **Improved computer vision:** Expand supported breed classes and improve detection and classification performance.

 **Expanded automated testing:** Increase end-to-end testing coverage across the direct AI assistants, RAG pipeline, MCP integration, and A2A workflows.

 **Further model evaluation:** Compare model performance, response quality, reliability, and resource requirements.

---

## Project Team

Developed by:

- Dinal Maha Vidanelage
- Olga Chitembo
- Sandip Ranjit
- Twe He Gam Aung

As part of the **Neural Networks course** at **Metropolia University of Applied Sciences**.