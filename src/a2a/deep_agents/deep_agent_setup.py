from langchain_groq import ChatGroq
from src.direct_agents.groq_setup import GROQ_API_KEY
from deepagents import HarnessProfile, register_harness_profile

TASK_TOOL_DESCRIPTION = """
Delegate work to the appropriate subagent.
Give it a clear, self-contained task with only the necessary context.
Use the Reviewer to check important recommendations.
Return and incorporate the subagent's findings.

Available agents:
{available_agents}
"""

CONCIERGE_MODELS = {
    "Qwen 3.8 27B": "qwen/qwen3.8-27b",
    "GPT-OSS 120B": "openai/gpt-oss-120b",
}

def register_concierge_profiles():
    """Register the task tool description for all Concierge models."""

    for model_name in CONCIERGE_MODELS.values():
        register_harness_profile(
            f"groq:{model_name}",
            HarnessProfile(
                tool_description_overrides={
                    "task": TASK_TOOL_DESCRIPTION,
                }
            ),
        )
    
def create_deep_agent_model(model_name="qwen/qwen3.8-27b"):
    """Create the selected Groq-hosted model for Deep Agents."""

    reasoning_effort = (
        "low"
        if model_name == "openai/gpt-oss-120b"
        else "medium"
    )

    return ChatGroq(
        model=model_name,
        api_key=GROQ_API_KEY,
        reasoning_effort=reasoning_effort,
        timeout=30.0,
        max_retries=2,
        model_kwargs={"max_completion_tokens": 512},
        temperature=0.2,
    )
