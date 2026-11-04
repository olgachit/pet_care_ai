```mermaid
flowchart LR
    USER1["User<br/>Ask a question · Read the answer"]
    UI["Streamlit User Interface"]
    AGENT["Groq Qwen AI Agent"]
    DECISION{"Tool required?"}

    TOOLS["LangChain PetCare Tools"]
    SERVICE["Service Layer"]
    DATA["Breed Data Pipeline: Providers, API Clients, Cat/Dog APIs, Mappers"]
    RESULT["Tool result returned to agent"]

    DB["Database Service"]
    SQLITE[("SQLite: Conversations, Messages, Tool Executions")]

    USER1 <--> UI
    UI --> AGENT
    AGENT --> DECISION

    DECISION -->|No: agent answers directly| UI
    DECISION -->|Yes| TOOLS

    TOOLS --> SERVICE
    SERVICE -->|Retrieve data when needed| DATA
    DATA --> RESULT
    SERVICE -->|Result without external retrieval| RESULT
    RESULT -->|Agent summarizes and returns response| UI

    UI -.->|Conversation and messages| DB
    AGENT -.->|Tool execution logging| DB
    DB --> SQLITE
```
