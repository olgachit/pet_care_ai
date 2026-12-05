"""Travel & Regulations A2A specialist server."""

import logging
import uvicorn

from src.a2a.shared.config import HOST, AGENT_PORTS
from src.a2a.shared.server import create_agent_app
from src.a2a.shared.executor import SharedAgentExecutor

from src.a2a.specialist_agents.travel_regulations.agent_card import TRAVEL_REGULATIONS_AGENT_CARD
from src.a2a.specialist_agents.travel_regulations.logic import travel_regulations_logic


def main():
    """Start the Travel & Regulations specialist server."""

    executor = SharedAgentExecutor(
        logic=travel_regulations_logic,
        artifact_name="travel_regulations_result",
        error_message="Travel and regulations request failed.",
    )

    app = create_agent_app(
        agent_card=TRAVEL_REGULATIONS_AGENT_CARD,
        agent_executor=executor,
    )

    logging.basicConfig(level=logging.INFO)

    uvicorn.run(
        app,
        host=HOST,
        port=AGENT_PORTS["travel_regulations"],
        proxy_headers=False,
    )


if __name__ == "__main__":
    main()