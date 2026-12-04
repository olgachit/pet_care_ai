from langchain.tools import tool
from src.tools.vector_store import get_vector_store


@tool(parse_docstring=True)
def search_pet_docs(query: str, multi_document: bool = False) -> dict:
    """Search the local Pet Care AI knowledge base.

    Retrieve pet-care guidance and Finnish animal welfare legislation
    from the Chroma vector database.

    Args:
        query: Natural language question about pet care, animal welfare,
            feeding, nutrition, housing, identification, registration,
            health, behaviour, or responsible ownership.
        multi_document: Set True when the question requires information
            from multiple distinct topics.

    Returns:
        A dictionary containing retrieved context and source metadata.
    """

    k = 5 if multi_document else 3

    vector_store = get_vector_store()
    
    retrieved_results = vector_store.similarity_search_with_score(
        query,
        k=k,
    )

    if not retrieved_results:
        return {"context": "", "sources": []}

    context_chunks = []
    sources = []

    for index, (doc, distance) in enumerate(retrieved_results, start=1):
        metadata = doc.metadata
        source_id = f"rag_source_{index}"

        context_chunks.append(
            f"## Retrieved Chunk {index}\n"
            f"Source ID: {source_id}\n"
            f"Source: {metadata.get('title', 'Unknown')}\n\n"
            f"{doc.page_content}"
        )

        sources.append({
            "source_id": source_id,
            "title": metadata.get("title"),
            "publisher": metadata.get("publisher"),
            "topic": metadata.get("topic"),
            "url": metadata.get("source"),
            "type": metadata.get("type"),
            "language": metadata.get("language"),
            "original_language": metadata.get("original_language"),
            "translation": metadata.get("translation"),
            "section": metadata.get("section"),
            "section_title": metadata.get("section_title"),
            "page": metadata.get("page"),
            "distance": float(distance),
        })

    return {
        "context": "\n\n".join(context_chunks),
        "sources": sources,
    }
