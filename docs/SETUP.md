# PetCare AI — Setup Guide

This guide explains how to configure and run the PetCare AI project.

## 1. Prerequisites

Before starting, make sure you have:

- Python installed.
- Git installed.
- Access to the PetCare AI GitHub repository.
- A Groq API key for the hosted model.
- A Cat API key if required by the configured Cat API integration.

**For local Qwen inference:**
- A supported NVIDIA GPU is recommended.
- Sufficient GPU memory for the configured model and quantization.
- The project uses `Qwen/Qwen3.5-4B` with 4-bit NF4 quantization in the evaluation setup.

## 2. Clone the repository

Clone the project and enter its root directory:

```bash
git clone https://github.com/olgachit/pet_care_ai.git
cd PetCare_AI
```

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

## 4. Configure API access

PetCare AI uses external services and hosted model access. Configure API keys securely.

### Required environment variables

| Variable | Purpose |
|---|---|
| `GROQ_API_KEY` | Authenticates requests to the Groq-hosted model |
| `CAT_API_KEY` | Authenticates requests to The Cat API, where required |

Do not commit API keys to GitHub or place real keys in notebooks or documentation.

### Google Colab Secrets

For Colab:

1. Open the notebook's Secrets panel.
2. Add `GROQ_API_KEY` and its value.
3. Add `CAT_API_KEY` and its value if required.
4. Grant the notebook permission to access each secret.

The application should retrieve these values from the environment or the configured secret mechanism.

## 5. AI model configuration

PetCare AI supports two model execution options.

### Groq-hosted model

The hosted model used in the Sprint 1 evaluation was:

```text
qwen/qwen3.8-27b
```

The model runs through Groq's API. A valid `GROQ_API_KEY` is required.

### Local Qwen model

The local evaluation used:

```text
Qwen/Qwen3.5-4B
```

The model was loaded using 4-bit NF4 quantization.

Local inference requires a compatible runtime and sufficient GPU resources. In Google Colab, select a supported NVIDIA GPU under:

`Runtime → Change runtime type`

A T4 GPU was used during the evaluation.

The local model downloads its weights from Hugging Face when first loaded. The initial download and model loading may take some time.

## 6. Database

PetCare AI uses SQLite for application history and execution records.

The database stores:

- Conversation records.
- Message records.
- Tool execution logs.

The database is used to record and retrieve conversation and tool-execution history. It is not the source of breed information; breed data is retrieved through the external Dog and Cat APIs.

SQLite is included with Python through the `sqlite3` module.

**Database initialization:** Follow the initialization procedure implemented in the project's database connection/setup module. Confirm the configured database path before running the application.
From the repository root, initialize the schema with:

```bash
python -m src.database.schema
```

This also creates the table used to persist browser login sessions.

## 7. Run the application

PetCare AI provides a Streamlit interface.

From the repository root, start the application using the project's Streamlit entry-point file:

```bash
streamlit run app/Home.py
```

After starting the application, open the local URL printed by Streamlit.

## 8. Main application workflow

A typical workflow is:

1. Open the PetCare AI interface.
2. Groq AI model is chosen for Sprint 1.
3. Enter a pet-related request.
4. The selected agent determines whether a LangChain tool is needed.
5. The application executes the selected tool and returns its result to the agent.
6. The agent generates a response for the user.

The available tools are:

| Tool | Responsibility |
|---|---|
| `search_pets_tool` | Searches dog or cat breeds using available criteria |
| `get_breed_info_tool` | Retrieves information about a specific breed |
| `create_care_plan_tool` | Generates a basic care checklist |

## 9. Troubleshooting

| Problem | What to check |
|---|---|
| Missing API key | Confirm that the required environment variable or Colab Secret is configured |
| Groq authentication error | Check `GROQ_API_KEY` and the account's API access |
| Cat API request error | Check `CAT_API_KEY` and API availability |
| CUDA or GPU error | Confirm that a supported NVIDIA GPU is available |
| Local model loading takes a long time | Allow time for the initial model download and loading |
| Database error | Check the database path, directory permissions, and initialization procedure |
| Streamlit command fails | Confirm that dependencies are installed and the correct entry-point file is used |

## 10. Current limitations

- Breed information depends on the data returned by external APIs.
- Some breed attributes may be missing or unavailable, especially for cat breeds.
- The assistant may provide additional details that are not fully supported by tool results; responses should be checked against retrieved data.
- Local Qwen inference depends on available hardware and memory.
- Groq inference requires network access and valid API credentials.

For the model evaluation methodology and observed results, see the [Sprint 1 model evaluation documentation](MODEL_EVALUATION.md).
