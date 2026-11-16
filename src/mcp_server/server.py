import logging
import sys
from pathlib import Path
from mcp.server import MCPServer

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from src.tools.breed_tools import get_breed_info_tool, search_pets_tool, create_care_plan_tool


# Logging configuration
LOG_FILE = PROJECT_ROOT / "src" / "mcp_logs" / "mcp_server.log"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    handlers=[
        logging.StreamHandler(sys.stderr),
        logging.FileHandler(LOG_FILE, encoding="utf-8")
    ]
)

logger = logging.getLogger("petcare.mcp_server")


# Initialize MCP server
mcp = MCPServer(
    "PetCare AI MCP Server",
    log_level="INFO"
)


@mcp.tool()
def search_pets(
    species: str = "both",
    hypoallergenic: bool = False,
    apartment_friendly: int | None = None,
    max_weight_kg: float | None = None,
    max_shedding: int | None = None,
    energy_level: int | None = None,
    temperament: str | None = None
) -> dict:
     """Search available pet breeds using lifestyle and breed preferences."""

     logger.info("Searching pets: species=%s", species)

     return search_pets_tool.invoke({
        "species": species,
        "hypoallergenic": hypoallergenic,
        "apartment_friendly": apartment_friendly,
        "max_weight_kg": max_weight_kg,
        "max_shedding": max_shedding,
        "energy_level": energy_level,
        "temperament": temperament
    })


@mcp.tool()
def get_breed_info(species: str, name: str) -> dict:
    """Get detailed information about a dog or cat breed."""

    logger.info("Getting breed information: species=%s, name=%s", species, name)

    return get_breed_info_tool.invoke({
        "species": species,
        "name": name
    })


@mcp.tool()
def create_care_plan(species: str, breed_name:str = "") -> dict:
    """Create an adoption preparation checklist for a cat or dog."""

    logger.info("Creating care plan: species=%s, breed_name=%s", species, breed_name)

    return create_care_plan_tool.invoke({
        "species": species,
        "breed_name": breed_name
    })


if __name__ == "__main__":
    logger.info("Starting PetCare AI MCP server...")
    mcp.run(transport="stdio")
    