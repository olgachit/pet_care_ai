from langchain_groq import ChatGroq
from src.agents.groq_setup import GROQ_API_KEY

def create_deep_agent_model():
    """Create the GPT-OSS 120B model for Deep Agents."""

    return ChatGroq(
        model="openai/gpt-oss-120b",
        api_key=GROQ_API_KEY,
        reasoning_effort="medium",
        timeout=30.0,
        max_retries=0,
        temperature=0.2,
    )
