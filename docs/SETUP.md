# PetCare AI — Setup Guide

This guide explains how to configure, install, and run PetCare AI, including its Sprint 2 MCP integration.

---

## 1. Prerequisites

Before starting, make sure you have:

- **Python:** Installed on your system.
- **Git:** Installed for cloning the project repository.
- **GitHub access:** Access to the PetCare AI repository.
- **Groq API key:** Required for the hosted Qwen model.
- **Tavily API key:** Required for trusted pet-care resource search.
- **Cat API key:** Required where authentication is needed for The Cat API integration.

**For local Qwen inference:**
- A compatible NVIDIA GPU is recommended.
- Sufficient GPU memory for the configured model and 4-bit NF4 quantization.
- Access to Hugging Face for downloading the model weights.
- Google Colab with a supported GPU runtime can be used if local GPU resources are unavailable.

The hosted Groq model does not require a local GPU.

---

## 2. Clone the repository

Clone the project repository and navigate to its root directory:

```bash
git clone https://github.com/olgachit/pet_care_ai.git
cd pet_care_ai
```

---

## 3. Create and Activate a Virtual Environment

From the project root, create a virtual environment:

```bash
python -m venv .venv
```

Activate the virtual environment using the command for your operating system:

**Windows PowerShell:**

```powershell
.\.venv\Scripts\Activate.ps1
```

**Git Bash (Windows):**

```bash
source .venv/Scripts/activate
```

**Linux / macOS:**

```bash
source .venv/bin/activate
```

When activated, the environment name (`.venv`) should appear in your terminal prompt.

> Activate the virtual environment before installing dependencies or running the application.

---

## 4. Install dependencies

Make sure your virtual environment is activated before installing the required Python packages.

Install dependencies from the repository root:

**Local environment:**
```bash
pip install -r requirements.txt
```

**Google Colab:**

```python
%pip install -q -r requirements.txt
```

The project dependencies include the libraries required for the AI assistants, RAG pipeline, MCP integration, A2A communication, Deep Agents orchestration, and computer vision.

The MCP integration uses the official Python MCP SDK and LangChain MCP integration, which are included in the project's dependency configuration.

If dependencies are updated, reinstall them using the updated `requirements.txt`.

---

## 5. Configure API access

PetCare AI uses API keys to access external AI and search services.

### 5.1 Required environment variables
Create a .env file in the project root directory and add the required credentials:
```
GROQ_API_KEY=your_groq_api_key
TAVILY_API_KEY=your_tavily_api_key
CAT_API_KEY=your_cat_api_key
HF_TOKEN=your_huggingface_token
```

Replace the placeholder values with your own credentials.

| Variable | Purpose |
|---|---|
| `GROQ_API_KEY` | Authenticates requests to the Groq-hosted models |
| `CAT_API_KEY` | Authenticates requests to The Cat API |
| `TAVILY_API_KEY` | Authenticates trusted pet-care resource searches |
| `HF_TOKEN` | Authenticates requests to Hugging Face to access model resources |

The Dog API integration does not require a key in the current configuration.

### 5.2 Google Colab Configuration

When running the project in Google Colab, store your credentials in Colab Secrets instead of placing them directly in notebook cells.

Enable notebook access to the required secrets and retrieve them through the environment configuration used by the project.

> Security: Never commit your .env file or expose API keys in source code, notebooks, screenshots, or public repositories. Ensure .env is included in .gitignore.

---

## 6. AI model configuration

PetCare AI provides three AI pathways: a hosted Groq assistant, a locally running Qwen assistant, and a separate A2A and Deep Agents Concierge.

### 6.1 Hosted AI Assistant — Groq

The hosted conversational assistant uses Qwen through the Groq API.

- **Model:** `qwen/qwen3.8-27b`
- **Provider:** Groq
- **Requirements:** A valid GROQ_API_KEY.
- **Hardware:** No local GPU is required.

### 6.2 Local AI Assistant — Qwen

The local conversational assistant runs Qwen directly on the machine using the Hugging Face model.

- Model: `Qwen/Qwen3.5-4B`
- Quantization: 4-bit NF4
- Requirements: Compatible NVIDIA GPU, CUDA support, and sufficient GPU memory.
- Model access: Hugging Face access may be required to download the model weights.

Google Colab with a supported GPU runtime can be used when local hardware does not meet the requirements.

### 6.3 Deep Agents Concierge — Hosted Models

The A2A and Deep Agents Concierge uses a separate hosted model configuration through Groq.

The available model options are:

| Model | Model Identifier |
|----|----|
| **Qwen 3.8 27B** | `qwen/qwen3.8-27b` |
| **GPT-OSS 120B** | `openai/gpt-oss-120b` |

The Concierge model can be selected independently of the direct conversational assistant's model configuration.

### 6.4 Model Selection and RAG

Users can select the direct AI assistant or the Deep Agents Concierge through the application interface. The Concierge also has its own model selection.

The direct Groq and Local Qwen assistants share the local Retrieval-Augmented Generation (RAG) pipeline, which retrieves relevant information from the curated pet-care knowledge base.

The A2A and Deep Agents Concierge is a separate multi-agent workflow and does not use that same shared local RAG pipeline.

> The local Qwen model is not fine-tuned as part of this project. The computer-vision breed classifier uses a separately fine-tuned ResNet18 model.

---

## 6. Initialize the Database

From the repository root, initialize the database schema using:
```bash
python -m src.database.schema
```

This creates the required SQLite tables and applies the conversation migration.

> Important: SQLite is not the primary source of dog and cat breed information. Breed data is retrieved through external APIs and processed by the application's API, provider, mapper, and service layers.

See [Database Documentation](DATABASE_DOCUMENTATION.md) for additional details.

---

## 7. MCP integration

**Sprint 2** introduced the **PetCare AI MCP server** and its application-side **MCP client**. MCP provides selected PetCare AI tools to the direct Groq assistant and the A2A and Deep Agents Concierge.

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

The local MCP server is launched by the application when an MCP session is established. The Groq assistant and the Deep Agents Concierge can use MCP tools through their respective integrations.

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
| **Missing dependencies** | Activate the virtual environment and run `pip install -r requirements.txt` again |
| **MCP server not found** | Check that `src/mcp_server/petcare_mcp_server.py` exists and that the project dependencies are installed. |
| **Database error** | Check the database path, directory permissions, and initialization procedure |
| **Streamlit command fails** | Confirm that dependencies are installed and the correct entry-point file is used |
| **Groq rate limit or HTTP 413 error** | The request may exceed the provider's token or rate limits, especially during multi-agent workflows. Try again later, reduce the amount of context or request size, or use a shorter request. |