"""Agent Card for the Health & Care specialist."""

from a2a.types import AgentCard, AgentInterface, AgentSkill, AgentCapabilities

from src.a2a.shared.config import (
    HOST,
    AGENT_PORTS,
    A2A_PROTOCOL_VERSION,
)

HEALTH_CARE_SKILL = AgentSkill(
    id="health_care",
    name="Pet Health and Care Resources",
    description=(
        "Searches trusted pet health and care resources "
        "for dogs and cats, with jurisdiction-specific information."
    ),
    tags=[
        "pet health",
        "pet care",
        "vaccination",
        "nutrition",
        "grooming",
        "veterinary resources",
    ],
    examples=[
        "Find vaccination recommendations for cats in Finland.",
        "Search for trusted dog nutrition resources.",
        "Find information about dental care for dogs.",
    ],
    input_modes=["text/plain"],
    output_modes=["text/plain"],
)

HEALTH_CARE_AGENT_CARD = AgentCard(
    name="PetCare Health & Care Agent",
    description=(
        "A specialist that searches trusted pet health and care "
        "resources for dogs and cats."
    ),
    supported_interfaces=[
        AgentInterface(
            url=f"http://{HOST}:{AGENT_PORTS['health_care']}/",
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
    skills=[HEALTH_CARE_SKILL],
)