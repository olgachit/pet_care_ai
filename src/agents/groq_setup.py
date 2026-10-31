"""Central configuration for the Groq agent."""

import os
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq

# Find project root
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Load environment variables
load_dotenv(PROJECT_ROOT / ".env")

# Groq configuration
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
MODEL_ID = "qwen/qwen3.8-27b"

if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY missing. Check your .env file.")

GROQ_CLIENT = Groq(api_key=GROQ_API_KEY)

print(f"Groq client ready. Model: {MODEL_ID}")