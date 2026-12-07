"""Pet Budget A2A specialist server."""

import logging
import uvicorn

from src.a2a.shared.config import HOST, AGENT_PORTS
from src.a2a.shared.server import create_agent_app
from src.a2a.shared.executor import SharedAgentExecutor

from src.a2a.specialist_agents.pet_budget.agent_card import PET_BUDGET_AGENT_CARD
from src.a2a.specialist_agents.pet_budget.logic import pet_budget_logic


def main():
    """Start the Pet Budget specialist server."""

    executor = SharedAgentExecutor(
        logic=pet_budget_logic,
        artifact_name="pet_budget_result",
        error_message="Pet budget request failed.",
    )

    app = create_agent_app(
        agent_card=PET_BUDGET_AGENT_CARD,
        agent_executor=executor,
    )

    logging.basicConfig(level=logging.INFO)

    uvicorn.run(
        app,
        host=HOST,
        port=AGENT_PORTS["pet_budget"],
        proxy_headers=False,
    )


if __name__ == "__main__":
    main()