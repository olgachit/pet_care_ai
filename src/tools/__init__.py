from src.tools.breed_tools import search_pets_tool, get_breed_info_tool, create_care_plan_tool

from src.tools.resource_tools import search_pet_care_resources
from src.rag.retrieval.rag_tools import search_pet_docs

PET_TOOLS = [
    search_pets_tool,
    get_breed_info_tool,
    create_care_plan_tool,
    search_pet_care_resources,
    search_pet_docs,
]
