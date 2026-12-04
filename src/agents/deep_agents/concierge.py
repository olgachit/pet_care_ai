"""Deep Agents Concierge for PetCare AI."""

from deepagents import create_deep_agent
from src.agents.deep_agents.deep_agent_setup import create_deep_agent_model
from src.agents.deep_agents.reviewer import REVIEWER_PROMPT

CONCIERGE_PROMPT = """
You are the central PetCare AI Concierge and orchestrator.

Your responsibilities are to:

1. Understand the user's pet-related request.
2. Break complex requests into smaller tasks.
3. Delegate suitable tasks to available specialist agents.
4. Use the results returned by specialists to prepare a coherent answer.
5. Consult the Reviewer subagent before delivering important recommendations.
6. Ensure the final response is safe, relevant, and consistent.

Important rules:
- Do not invent information or claim that a task was completed when it was not.
- Do not diagnose animal health conditions.
- For potentially serious health concerns, recommend contacting a qualified veterinarian.
- Respect the user's stated preferences and pet information.
- Clearly communicate uncertainty and missing information.
- Do not delegate tasks unnecessarily.
"""

REVIEWER_SUBAGENT = {
    "name": "reviewer",
    "description": (
        "Reviews PetCare AI responses for animal welfare, "
        "factual accuracy, source quality, and completeness. "
        "Use this agent to check recommendations before "
        "delivering important answers to the user."
    ),
    "system_prompt": REVIEWER_PROMPT,
}

def create_petcare_concierge():
    model = create_deep_agent_model()

    concierge = create_deep_agent(
        model=model,
        system_prompt=CONCIERGE_PROMPT,
        subagents=[REVIEWER_SUBAGENT],
        name="PetCare Concierge",
    )

    return concierge