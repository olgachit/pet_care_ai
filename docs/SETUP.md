# PetCare AI — Setup Guide

This guide explains how to configure, install, and run PetCare AI, including its Sprint 2 MCP integration.

---

## 1. Prerequisites

Before starting, make sure you have:

- Python installed.
- Git installed.
- Access to the PetCare AI GitHub repository.
- A Groq API key for the hosted model.
- A Tavily API key for trusted pet-care resource search.
- A Cat API key if required by the configured Cat API integration.

**For local Qwen inference:**
- A supported NVIDIA GPU is recommended.
- Sufficient GPU memory for the configured model and quantization.
- The evaluation setup uses `Qwen/Qwen3.5-4B` with 4-bit NF4 quantization.

---

## 2. Clone the repository

Clone the project and enter its root directory:

```bash
git clone https://github.com/olgachit/pet_care_ai.git
cd PetCare_AI
```

---

## 3. Install dependencies

Install the dependencies listed in the project's `requirements.txt`:

```bash
pip install -r requirements.txt
```

In Google Colab, use:

```python
%pip install -q -r requirements.txt
```

Run the installation from the repository root.

The **MCP** integration uses the following packages:
```text
- mcp==2.3.0 — official Python MCP SDK.
- langchain[mcp]>=1.4.0,<2 — LangChain integration, including MCPAdapter.
```

These dependencies are included in the project's requirements.

---

## 4. Configure API access

PetCare AI uses external services and hosted model access. Configure API keys securely.

### Required environment variables

| Variable | Purpose |
|---|---|
| `GROQ_API_KEY` | Authenticates requests to the Groq-hosted model |
| `CAT_API_KEY` | Authenticates requests to The Cat API, where required |
| `TAVILY_API_KEY` | Authenticates trusted pet-care resource searches |

The Dog API integration does not require a key in the current configuration.

> Do not commit API keys to GitHub or place real keys in notebooks or documentation.

### Local environment configuration

If the project uses a local .env file, create it in the repository root and configure the required credentials:
```text
GROQ_API_KEY=your_groq_api_key
CAT_API_KEY=your_cat_api_key
TAVILY_API_KEY=your_tavily_api_key
```

> Make sure `.env` is excluded through `.gitignore`.

### Google Colab Secrets

For Colab:

1. Open the notebook's Secrets panel.
2. Add `GROQ_API_KEY` and its value.
3. Add `CAT_API_KEY` and its value if required.
4. Add `TAVILY_API_KEY` if the resource-search functionality is being used.
5. Grant the notebook permission to access each secret.

The application should retrieve these values from the configured environment or secret mechanism.

---

## 5. AI model configuration

PetCare AI supports two model execution options.

### Groq-hosted model

The hosted model used in the Sprint 1 evaluation was:

```text
qwen/qwen3.8-27b
```

The model runs through Groq's API. A valid `GROQ_API_KEY` is required.

The Groq agent uses tool calling to decide when to retrieve breed information, search trusted resources, or execute the local care-plan workflow.

### Local Qwen model

The local evaluation used:

```text
Qwen/Qwen3.5-4B
```

The model was loaded using `4-bit NF4 quantization`.

Local inference requires a compatible runtime and sufficient GPU resources. In Google Colab, select a supported NVIDIA GPU under:

`Runtime → Change runtime type`

A `T4 GPU` was used during the evaluation.

The local model downloads its weights from Hugging Face when first loaded. The initial download and model loading may take some time.

---

## 6. Initialize the database

From the repository root, initialize the database schema using:
```bash
python -m src.database.schema
```

This initializes the SQLite database and creates the required tables.

> Important: SQLite is not the primary source of dog and cat breed information. Breed data is retrieved through external APIs and processed by the application's API, provider, mapper, and service layers.

See [Database Documentation](DATABASE_DOCUMENTATION.md) for additional details.

---

## 7. MCP integration

**Sprint 2** introduced the **PetCare AI MCP server** and its application-side **MCP client**.

### MCP server

The server is implemented in:
```text
src/mcp_server/petcare_mcp_server.py
```

It uses the official **Python MCP SDK** and runs with the standard `stdio` transport.

### MCP client

The application-side client is implemented in:
```text
src/mcp_client/petcare_mcp_client.py
```

### How the MCP server starts

The MCP server is started automatically by the application when the Groq agent opens an MCP session.

> **You do not need to start the MCP server manually.**

The client launches the local server script through the `stdio` transport. The server process runs while the MCP session is active and closes when the session ends.

No separate network endpoint or MCP server URL is required for the current local integration.

See [MCP Integration Documentation](MCP_INTEGRATION.md) for the complete architecture, implementation details, and testing.

---

## 8. Run the application

PetCare AI provides a Streamlit interface. From the repository root, start the application using:

```bash
streamlit run app/Home.py
```

The application will open in your browser.

> **MCP note:** The local PetCare AI MCP server starts automatically when the Groq agent establishes an MCP session. You do not need to start it separately.

---

## 9. Run tests

- Run the complete test suite:
```bash
python -m pytest tests -q
```

- To run an individual test file:
```bash
python -m pytest tests/tools/test_breed_search.py -q
```

- To run an individual MCP test:
```bash
python -m pytest tests/mcp/test_mcp_connection.py -v
```

> Some tests may require external API access or configured credentials.

## 10. Troubleshooting

| Problem | What to check |
|---|---|
| **Missing API key** | Confirm that the required environment variable or Colab Secret is configured |
| **Missing dependencies** | Activate the virtual environment and run pip install -r requirements.txt again |
| **MCP server not found** | Check that `src/mcp_server/petcare_mcp_server.py` exists and that the project dependencies are installed. |
| **Database error** | Check the database path, directory permissions, and initialization procedure |
| **Streamlit command fails** | Confirm that dependencies are installed and the correct entry-point file is used |
