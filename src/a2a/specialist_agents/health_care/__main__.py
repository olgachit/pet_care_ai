"""Health & Care A2A specialist server."""

import logging
import uvicorn

from src.a2a.shared.config import HOST, AGENT_PORTS
from src.a2a.shared.server import create_agent_app
from src.a2a.shared.executor import SharedAgentExecutor

from src.a2a.specialist_agents.health_care.agent_card import HEALTH_CARE_AGENT_CARD
from src.a2a.specialist_agents.health_care.logic import health_care_logic


def main():
    """Start the Health & Care specialist server."""

    executor = SharedAgentExecutor(
        logic=health_care_logic,
        artifact_name="health_care_result",
        error_message="Health and care request failed.",
    )

    app = create_agent_app(
        agent_card=HEALTH_CARE_AGENT_CARD,
        agent_executor=executor,
    )

    logging.basicConfig(level=logging.INFO)

    uvicorn.run(
        app,
        host=HOST,
        port=AGENT_PORTS["health_care"],
        proxy_headers=False,
    )


if __name__ == "__main__":
    main()