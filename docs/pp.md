```mermaid
%%{init: {"theme": "base", "themeVariables": {"fontSize": "18px", "fontFamily": "Arial"}, "flowchart": {"nodeSpacing": 30, "rankSpacing": 35, "curve": "basis"}}}%%
flowchart LR
    UI["User · Streamlit<br/>Ask a question / view answer"]
    AGENT["AI Agent<br/>Qwen via Groq"]
    TOOLS["PetCare Tools<br/>Search · Details · Care plan"]
    SERVICE["Services<br/>Breed filters + checklists"]
    APIS["Cat / Dog APIs"]
    DATA["Data Pipeline<br/>Providers · API clients<br/>Mappers → Breed model"]
    DB[("SQLite<br/>Conversations · Messages<br/>Tool logs")]

    UI <-->|Chat| AGENT
    AGENT <-->|Tools when needed| TOOLS
    TOOLS <-->|Results| SERVICE
    APIS --> DATA
    DATA -->|Breed data| SERVICE

    UI -.->|Save chat| DB
    AGENT -.->|Log tools| DB

    classDef app fill:#E0F2FE,stroke:#0284C7,color:#0F172A;
    classDef ai fill:#EDE9FE,stroke:#7C3AED,color:#0F172A;
    classDef data fill:#DCFCE7,stroke:#16A34A,color:#0F172A;
    classDef storage fill:#FEF3C7,stroke:#D97706,color:#0F172A;
    class UI app;
    class AGENT,TOOLS ai;
    class SERVICE,APIS,DATA data;
    class DB storage;
```
