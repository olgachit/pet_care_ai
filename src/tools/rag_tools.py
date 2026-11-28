import json

from langchain.tools import tool
from src.tools.vector_store import vector_store

@tool(parse_docstring=True)
def search_pet_docs(query: str, multi_document: bool = False) -> str:
    """Search pet care guidance and Finnish animal welfare legislation,
    then save matching document chunks to the agent filesystem.

    The returned chunks are the complete evidence set for answering.
    After receiving results, write the final answer.
    Do not perform additional searches or refine the query.

     IMPORTANT:
    - Call this tool at most once per user question.
    - The returned chunks are the complete evidence source for the answer.
    - Do not repeat searches with different queries.
    - Do not use this tool to explore or refine queries.

    Args:
        query: Natural language search query about pet care, animal welfare,
            feeding, nutrition, housing, identification, registration,
            health, behaviour, or responsible pet ownership.
        multi_document: Set True only when one retrieval query cannot reasonably
            cover the question. Multiple topics in the user's question do not require
            multiple searches. Use the returned chunks together.

    Returns:
        File paths where retrieved document chunks were saved under /retrieved/.
    """

    k = 3 if multi_document else 2
    retrieved_docs = vector_store.similarity_search(query, k=k)

    if not retrieved_docs:
        return json.dumps({
            "context": "",
            "sources": []
        })

    context_chunks = []
    sources = []

    for index, doc in enumerate(retrieved_docs, start=1):
        metadata = doc.metadata

        context_chunks.append(
            f"## Retrieved Chunk {index}\n"
            f"Source: {metadata.get('title', 'Unknown')}\n\n"
            f"{doc.page_content}"
        )

        sources.append({
            "title": doc.metadata.get("title"),
            "publisher": doc.metadata.get("publisher"),
            "topic": doc.metadata.get("topic"),
            "url": doc.metadata.get("source"),
            "type": doc.metadata.get("type"),
            "language": doc.metadata.get("language"),
            "original_language": doc.metadata.get("original_language"),
            "translation": doc.metadata.get("translation"),
            "section": doc.metadata.get("section"),
            "section_title": doc.metadata.get("section_title"),
            "page": doc.metadata.get("page"),
        })

    print("\n--- RAG SOURCES ---")
    print(json.dumps(sources, indent=2, ensure_ascii=False))
    return json.dumps(
        {
            "context": "\n\n".join(context_chunks),
            "sources": sources,
        },
        ensure_ascii=False
    )
