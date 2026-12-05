"""Agent Card for the Travel & Regulations specialist."""

from a2a.types import AgentCard, AgentInterface, AgentSkill, AgentCapabilities

from src.a2a.shared.config import (
    HOST,
    AGENT_PORTS,
    A2A_PROTOCOL_VERSION,
)

TRAVEL_REGULATIONS_SKILL = AgentSkill(
    id="travel_regulations",
    name="Pet Travel and Regulations",
    description=(
        "Searches trusted pet travel requirements and "
        "animal regulations for dogs and cats."
    ),
    tags=[
        "pet travel",
        "travel requirements",
        "pet passport",
        "animal identification",
        "vaccination requirements",
        "pet regulations",
        "cross-border travel",
    ],
    examples=[
        "Find dog travel requirements from Finland.",
        "What regulations apply when travelling with a cat?",
        "Find pet passport and identification requirements in Finland.",
    ],
    input_modes=["text/plain"],
    output_modes=["text/plain"],
)

TRAVEL_REGULATIONS_AGENT_CARD = AgentCard(
    name="PetCare Travel & Regulations Agent",
    description=(
        "A specialist that searches trusted pet travel requirements "
        "and animal regulations for dogs and cats."
    ),
    supported_interfaces=[
        AgentInterface(
            url=f"http://{HOST}:{AGENT_PORTS['travel_regulations']}/",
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
    skills=[TRAVEL_REGULATIONS_SKILL],
)