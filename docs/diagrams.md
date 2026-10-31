# Pet Care — System Architecture

## 1. High-Level Architecture

This diagram illustrates the initial architecture of Pet Care, an AI-powered pet compatibility advisor using Qwen, LangChain tools, external pet APIs, and SQLite.

```mermaid
flowchart LR
    request["User pet requirements"]:::input --> model["Groq-hosted Qwen"]:::model

    model --> schemas["LangChain tool schemas"]:::intermediate

    schemas --> dbtool["search_pets_tool"]:::intermediate
    schemas --> compatibility["evaluate_compatibility_tool"]:::intermediate

    dbtool --> database[("SQLite Pet Database")]:::data
    compatibility --> rules["Compatibility & Welfare Rules"]:::data
    database --> compatibility

    database --> dbtool
    rules --> compatibility

    dbtool --> model
    compatibility --> model

    dogapi["Dog API"]:::external --> pipeline["Python Data Import & Normalization"]:::intermediate
    catapi["Cat API"]:::external --> pipeline
    pipeline --> database

    model --> answer["Pet Recommendations & Explanations"]:::output
    model --> trace["Execution Trace & Evaluation"]:::output

    classDef input fill:#e1f5fe,stroke:#0288d1,color:#15324a;
    classDef model fill:#fff3e0,stroke:#ef6c00,color:#4b2b0a;
    classDef intermediate fill:#fff3e0,stroke:#f57c00,color:#4b2b0a;
    classDef data fill:#e8f5e9,stroke:#388e3c,color:#17391e;
    classDef external fill:#f3e5f5,stroke:#8e24aa,color:#4a235a;
    classDef output fill:#e8f5e9,stroke:#388e3c,color:#17391e;
```

## 2. Main Components

| Component | Responsibility |
|---|---|
| Groq-hosted Qwen | Interprets user requirements, requests tools, and explains recommendations |
| LangChain tool schemas | Defines functions available for model tool calling |
| `search_pets_tool` | Retrieves pet breed profiles from SQLite |
| `evaluate_compatibility_tool` | Evaluates lifestyle compatibility and welfare restrictions |
| SQLite | Stores normalized breed profiles, characteristics, and welfare requirements |
| Dog API / Cat API | External breed data providers |
| Python import pipeline | Fetches, normalizes, and imports API records |
| Execution trace | Records tool requests, results, and evaluation information |

## 3. Planned Extensions

- **Streamlit:** User interface for submitting requirements and viewing recommendations.
- **RAG:** Retrieval of trusted animal-care and welfare documentation.
- **MCP:** Standardized access to database and external-service tools.
- **Multi-agent architecture:** Optional separation of recommendation, research, and evaluation responsibilities.

These extensions are not required for the initial Sprint 1 architecture.
