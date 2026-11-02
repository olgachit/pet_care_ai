"""Central configuration for the Groq agent."""

import os
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq

# Find project root
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Load environment variables
load_dotenv(PROJECT_ROOT / ".env")

# Get API key from environment first
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# If not found, try Google Colab Secrets
if not GROQ_API_KEY:
    try:
        from google.colab import userdata

        GROQ_API_KEY = userdata.get("GROQ_API_KEY")
    except (ImportError, ModuleNotFoundError):
        # Not running in Google Colab
        pass
    except Exception as exc:
        print(f"Could not read GROQ_API_KEY from Colab Secrets: {exc}")

# Validate API key
if not GROQ_API_KEY:
    raise ValueError(
        "GROQ_API_KEY missing. Add it to your .env file, "
        "environment variables, or Google Colab Secrets."
    )

# Groq configuration
MODEL_ID = "qwen/qwen3.8-27b"
GROQ_CLIENT = Groq(api_key=GROQ_API_KEY)

print(f"Groq client ready. Model: {MODEL_ID}")