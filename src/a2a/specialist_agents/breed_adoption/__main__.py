"""Breed & Adoption A2A specialist server."""

import logging
import uvicorn

from src.a2a.shared.config import HOST, AGENT_PORTS
from src.a2a.shared.server import create_agent_app
from src.a2a.shared.executor import SharedAgentExecutor

from src.a2a.specialist_agents.breed_adoption.agent_card import BREED_ADOPTION_AGENT_CARD
from src.a2a.specialist_agents.breed_adoption.logic import breed_adoption_logic


def main():
    """Start the Breed & Adoption specialist server."""

    executor = SharedAgentExecutor(
        logic=breed_adoption_logic,
        artifact_name="breed_adoption_result",
        error_message="Breed and adoption request failed.",
    )

    app = create_agent_app(
        agent_card=BREED_ADOPTION_AGENT_CARD,
        agent_executor=executor,
    )

    logging.basicConfig(level=logging.INFO)

    uvicorn.run(
        app,
        host=HOST,
        port=AGENT_PORTS["breed_adoption"],
        proxy_headers=False,
    )


if __name__ == "__main__":
    main()
