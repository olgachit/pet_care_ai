# PetCare AI

**An AI-powered pet companion for prospective and existing pet owners.**

PetCare AI helps users explore dog and cat breeds, understand breed characteristics, and receive practical pet-care guidance through a conversational AI assistant.

The current Sprint 1 implementation combines language models, tool calling, external breed APIs, and SQLite persistence to support breed discovery, breed information retrieval, and basic pet-care guidance.

---

## Project Links

- **GitHub Repository:** [View the source code](https://github.com/olgachit/pet_care_ai.git)
- **Trello Board:** [View the project board](https://trello.com/b/Mn31IIVd)
- **Documentation:** See the [`docs/`](docs/) folder for project setup, architecture, database design, Sprint 1 backlogs and evaluation records.

---

## Features

### Currently implemented

- **Breed discovery:** Search and explore dog and cat breeds using available breed data.
- **Breed recommendations:** Find breeds based on user preferences and requirements.
- **Breed information:** Retrieve available information such as size, energy level, shedding, temperament, and suitability for different living environments.
- **Care guidance:** Generate basic care and adoption-preparation checklists.
- **AI assistant:** Use tool calling to retrieve pet information and respond conversationally to user requests.
- **Model selection:** Compare a Groq-hosted Qwen model with a locally running Qwen model.
- **Execution history:** Store conversations, messages, and tool-execution records in SQLite.

### Example interaction

A user might ask:

```text
I live in an apartment and am looking for a calm, low-shedding dog suitable for a first-time owner. Can you recommend some breeds?
```

The assistant processes the request and can use the breed-search tool to retrieve matching information from the available data sources before generating a response.

**Demonstrated workflow**

```mermaid
graph LR
    classDef request fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#0d47a1;
    classDef processing fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1b5e20;
    classDef execution fill:#fff8e1,stroke:#f57f17,stroke-width:2px,color:#e65100;
    classDef output fill:#fce4ec,stroke:#c2185b,stroke-width:2px,color:#880e4f;

    A[User Input] -->|Streamlit Chat UI| B[AI Assistant / LLM]
    B --> C{Tool Needed?}
    
    C -->|No| D[Direct Response]
    C -->|Yes| E[Tool Execution Layer]
    
    E --> F[External Dog/Cat API]
    E --> G[SQLite History / State]
    
    F -->|Tool Output| B
    G -->|Context Sync| B
    
    D --> H[Render in Streamlit UI]
    B --> H

    class A request;
    class B,C,H processing;
    class E,F,G execution;
    class D output;
```
---

## Technology Stack

| Area | Technologies |
|---|---|
| User interface | Streamlit |
| Programming language | Python |
| LLM integration | LangChain |
| Hosted model | Qwen 3.8 27B through Groq|
| Local model | Qwen 3.5 4B |
| External data | Dog API and The Cat API |
| Database | SQLite |
| Model evaluation | Groq and local Qwen comparison |
|Development environment | Google Colab and Visual Studio Code |

---

## Project Structure

```text
pet_care_ai/
    ├── app/            # Streamlit application and user interface
    ├── data/           # Local SQLite database files
    ├── docs/           # Project documentation
    ├── notebooks/      # Experiments and model evaluation
    ├── src/            # Application logic
    │    ├── agents/    # LLM agents and model setup
    │    ├── apis/      # External API clients
    │    ├── database/  # SQLite connection and persistence operations
    │    ├── mappers/   # Convert and normalize external API data into application models
    │    ├── models/    # Application  data models
    │    ├── providers/ # Access configured data sources and external services
    │    ├── services/  # Application services and business logic
    │    └── tools/     # Tools available to the AI agents
    ├── tests/          # Tests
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
GROQ_API_KEY
CAT_API_KEY
```

> Never commit real API keys or .env files to the repository.

### 3. Set Up the Database

PetCare AI uses SQLite for conversation and tool-execution persistence.

The database stores:

- Conversations
- Messages
- Tool execution logs

Breed information is retrieved from external APIs rather than maintained as a local breed database.

See the [database documentation](docs/DATABASE_DOCUMENTATION.md) for database creation and setup instructions.

### 4. Run the Application

Follow the setup guide for complete instructions for:

- Local installation
- Google Colab setup
- Groq configuration
- Environment variables
- Database initialization
- Starting the Streamlit application

See: [Setup Guide](docs/SETUP.md)

---

## Documentation

Additional project documentation is available in the docs/ folder:

- [API Documentation](docs/API_DOCUMENTATION.md)
- [System Architecture](docs/ARCHITECTURE.md)
- [Data Pipeline and Design Patterns](docs/DATA_PIPELINE_AND_DESIGN_PATTERNS.md)

---

## Sprint 1 Evaluation

Sprint 1 includes an assistant-level evaluation of the integrated system.

The evaluation tests the complete workflow from the perspective of a user's task:

```text
User Request
→ AI Model
→ Tool Selection
→ Tool Execution
→ External API / SQLite
→ Final Answer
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

See: [Sprint 1 Model Evaluation Report](docs/MODEL_EVALUATION.md)

---

## Model Configurations

The project currently compares two model configurations.

Hosted Model

Qwen through Groq

Used through the Groq API with tool calling.

Local Model

Qwen 3.5 4B

Runs locally in a Google Colab GPU environment and uses the same shared PetCare tools as the hosted model.

The model comparison evaluates whether both configurations can:

Select appropriate tools

Extract valid tool arguments

Execute the available tools

Generate responses grounded in returned data

Record tool executions in SQLite

---

## Database

SQLite is used for application persistence.

**Stored data**

The database stores:

- Conversation records
- User and assistant messages
- Tool execution logs
- Tool arguments
- Tool results
- Execution status
- Error information
- Tool execution time

**Important distinction**

The SQLite database is **not the primary source of dog and cat breed information**.

Breed data is retrieved from external APIs through the application's API, provider, mapper, and service layers.

SQLite is used primarily for **conversation history and tool-execution persistence and retrieval**.

---

## Current Limitations

- Breed information depends on the availability and completeness of external API data.
- Recommendations are limited by the attributes and filters supported by the available breed data.
- Model responses can vary between runs.
- AI-generated responses may occasionally include claims that go beyond the returned tool data and should therefore be evaluated against the retrieved results.
- Local model performance depends on available hardware and GPU resources.
- The current implementation focuses on dogs and cats.
- Personal pet profiles and persistent user-specific recommendations are not yet implemented.

---

## Future Improvements

Potential future improvements include:

- More personalised care plans
- Dietary guidance and food recommendations
- Additional pet-related tools
- Support for additional animal species
- Persistent pet profiles
- Expanded automated testing
- Improved response grounding and validation
- Further model evaluation and optimization

---

## Project Team

Developed by:

- Dinal Maha Vidanelage
- Olga Chitembo
- Sandip Ranjit
- Twe He Gam Aung

As part of the **Neural Networks course** at **Metropolia University of Applied Sciences**.