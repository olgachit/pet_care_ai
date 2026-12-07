import logging
import sys
from pathlib import Path
from mcp.server import MCPServer

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from src.tools.breed_tools import get_breed_info_tool, search_pets_tool
from src.tools.resource_tools import search_pet_care_resources


# Logging configuration
LOG_FILE = PROJECT_ROOT / "src" / "mcp_logs" / "mcp_server.log"
LOG_FILE.parent.mkdir(parents=True, exist_ok=True)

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
    name="petcare-ai-mcp-server",
    title="PetCare AI MCP Server",
    description=(
        "Reusable MCP tools for pet breed discovery, breed information, "
        "and trusted pet-care resource search."
    ),
    instructions=(
        "This server provides three pet-care tools: search_pets_mcp, "
        "get_breed_info_mcp, and search_pet_care_resources_mcp. "
        "Use search_breeds to find suitable breeds, get_breed_info "
        "to retrieve breed details, and search_pet_care_resources "
        "to find information from approved pet-care sources."
    ),
    version="1.0.0",
    log_level="INFO"
)

@mcp.tool()
def search_pets_mcp(
    species: str = "both",
    hypoallergenic: bool = False,
    apartment_friendly: int | None = None,
    max_weight_kg: float | None = None,
    max_shedding: int | None = None,
    energy_level: int | None = None,
    temperament: str | None = None
) -> dict:
    """Search dog and cat breeds using lifestyle and breed preferences."""

    logger.info("Searching breeds: species=%s", species)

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
def get_breed_info_mcp(species: str, name: str) -> dict:
    """Get detailed information about a dog or cat breed."""

    logger.info("Getting breed information: species=%s, name=%s", species, name)

    return get_breed_info_tool.invoke({
        "species": species,
        "name": name
    })


@mcp.tool()
def search_pet_care_resources_mcp(
    query: str,
    species: str = "both",
    topic: str = "general",
    jurisdiction: str = "Finland"
) -> dict:
    """Search trusted pet-care resources from approved sources."""

    logger.info("Searching pet-care resources: species=%s, topic=%s", species, topic)

    return search_pet_care_resources.invoke({
        "query": query,
        "species": species,
        "topic": topic,
        "jurisdiction": jurisdiction
    })


if __name__ == "__main__":
    logger.info("Starting PetCare AI MCP server...")
    mcp.run(transport="stdio")