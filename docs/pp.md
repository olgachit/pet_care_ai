```mermaid
flowchart LR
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
