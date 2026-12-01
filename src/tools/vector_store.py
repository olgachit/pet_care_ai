from pathlib import Path
from langchain_chroma import Chroma
from src.providers.embedding_provider import get_embeddings

embeddings = get_embeddings()

PERSIST_DIR = (Path(__file__).parent.parent.parent / "resources" / "chroma_pet_care_db")
COLLECTION_NAME = "pet_care_information"

vector_store = Chroma(
    embedding_function=embeddings,
    collection_name=COLLECTION_NAME,
    persist_directory=PERSIST_DIR,
)