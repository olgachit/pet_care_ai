"""Agent Card for the PetCare Breed & Adoption specialist."""

from a2a.types import AgentCard, AgentInterface, AgentSkill, AgentCapabilities

from src.a2a.shared.config import (
    HOST,
    AGENT_PORTS,
    A2A_PROTOCOL_VERSION,
)


BREED_ADOPTION_SKILL = AgentSkill(
    id="breed_adoption",
    name="Breed Information and Adoption",
    description=(
        "Provides dog and cat breed information, helps users "
        "identify suitable breeds, and searches for available pets."
    ),
    tags=[
        "dog breeds",
        "cat breeds",
        "breed matching",
        "pet adoption",
        "pet search",
    ],
    examples=[
        "Which dog breeds are suitable for apartment living?",
        "Find cats available for adoption.",
        "Tell me about Golden Retrievers.",
    ],
    input_modes=["text/plain"],
    output_modes=["text/plain"],
)


BREED_ADOPTION_AGENT_CARD = AgentCard(
    name="PetCare Breed & Adoption Agent",
    description=(
        "A specialist agent providing dog and cat breed "
        "information, breed matching, and pet adoption assistance."
    ),
    supported_interfaces=[
        AgentInterface(
            url=f"http://{HOST}:{AGENT_PORTS['breed_adoption']}/",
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
    skills=[BREED_ADOPTION_SKILL],
)