"""Agent Card for the Pet Budget specialist."""

from a2a.types import AgentCard, AgentInterface, AgentSkill, AgentCapabilities

from src.a2a.shared.config import (
    HOST,
    AGENT_PORTS,
    A2A_PROTOCOL_VERSION,
)

PET_BUDGET_SKILL = AgentSkill(
    id="pet_budget",
    name="Pet Budget Calculation",
    description=(
        "Calculates monthly and annual pet costs from amounts "
        "provided by the user, supporting a specified currency."
    ),
    tags=[
        "pet budget",
        "pet costs",
        "monthly costs",
        "annual costs",
        "currency",
    ],
    examples=[
        "Calculate my pet's monthly and annual costs.",
        "Add up these pet expenses in USD.",
    ],
    input_modes=["text/plain"],
    output_modes=["text/plain"],
)

PET_BUDGET_AGENT_CARD = AgentCard(
    name="PetCare Budget Agent",
    description=(
        "A deterministic specialist that calculates pet expenses "
        "from user-provided amounts."
    ),
    supported_interfaces=[
        AgentInterface(
            url=f"http://{HOST}:{AGENT_PORTS['pet_budget']}/",
            protocol_binding="JSONRPC",
            protocol_version=A2A_PROTOCOL_VERSION,
        )
    ],
    version="1.0.0",
    capabilities=AgentCapabilities(
        streaming=False,
        push_notifications=False,
    ),
    default_input_modes=["text/plain"],
    default_output_modes=["text/plain"],
    skills=[PET_BUDGET_SKILL],
)