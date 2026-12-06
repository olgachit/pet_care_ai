from pathlib import Path
from langchain_chroma import Chroma
from src.rag.embeddings.embedding_provider import get_embeddings

PERSIST_DIR = (Path(__file__).parent.parent.parent / "resources" / "chroma_pet_care_db")
COLLECTION_NAME = "pet_care_information"


def get_vector_store():
    embeddings = get_embeddings()

    return Chroma(
        embedding_function=embeddings,
        collection_name=COLLECTION_NAME,
        persist_directory=PERSIST_DIR,
    )