from types import SimpleNamespace
from unittest.mock import Mock
from src.rag.retrieval import rag_tools

def test_search_pet_docs_calls_similarity_search(monkeypatch):

    docs = [
        SimpleNamespace(
            page_content="Dogs must be registered.",
            metadata={
                "title": "Animal Welfare Act",
                "publisher": "Finlex",
                "topic": "legal",
                "source": "https://finlex.fi",
                "type": "law",
                "language": "english",
                "original_language": "finnish",
                "translation": "ai-translation",
                "section": "2",
                "section_title": "Identification",
                "page": 5,
            },
        )
    ]

    mock_vector_store = Mock()
    mock_vector_store.similarity_search_with_score.return_value = [(docs[0], 0.1)]

    monkeypatch.setattr(
        rag_tools,
        "get_vector_store",
        lambda: mock_vector_store,
    )

    result = rag_tools.search_pet_docs.invoke({
        "query": "dog registration Finland",
        "multi_document": False,
    })

    mock_vector_store.similarity_search_with_score.assert_called_once_with(
        "dog registration Finland",
        k=3,
    )

    assert len(result["sources"]) == 1
    assert "Dogs must be registered." in result["context"]
    assert result["sources"][0]["title"] == "Animal Welfare Act"
    assert result["sources"][0]["publisher"] == "Finlex"

def test_search_pet_docs_uses_three_documents_when_multi_document(monkeypatch):
    mock_vector_store = Mock()
    mock_vector_store.similarity_search_with_score.return_value = []

    monkeypatch.setattr(
        rag_tools,
        "get_vector_store",
        lambda: mock_vector_store,
    )

    rag_tools.search_pet_docs.invoke({
        "query": "dog nutrition and registration",
        "multi_document": True,
    })

    mock_vector_store.similarity_search_with_score.assert_called_once_with(
        "dog nutrition and registration",
        k=5,
    )

def test_search_pet_docs_returns_empty_when_no_documents(monkeypatch):
    mock_vector_store = Mock()
    mock_vector_store.similarity_search_with_score.return_value = []

    monkeypatch.setattr(
        rag_tools,
        "get_vector_store",
        lambda: mock_vector_store,
    )

    result = rag_tools.search_pet_docs.invoke({
        "query": "unknown topic",
    })

    assert result == {
        "context": "",
        "sources": [],
    }