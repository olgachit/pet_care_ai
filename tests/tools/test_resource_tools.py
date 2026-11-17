from unittest.mock import Mock
from src.tools import resource_tools


def test_search_pet_care_resources_calls_service(monkeypatch):
    mock_service = Mock()

    expected_result = {
        "status": "success",
        "query": "dog registration Finland",
        "results": [],
        "result_count": 0,
        "limitations": [],
    }

    mock_service.search_resources.return_value = expected_result

    monkeypatch.setattr(
        resource_tools,
        "resource_service",
        mock_service,
    )

    result = resource_tools.search_pet_care_resources.invoke({
        "query": "dog registration Finland",
        "species": "dog",
        "topic": "legal",
        "jurisdiction": "Finland",
    })

    assert result == expected_result

    mock_service.search_resources.assert_called_once_with(
        query="dog registration Finland",
        species="dog",
        topic="legal",
        jurisdiction="Finland",
    )


def test_search_pet_care_resources_uses_default_arguments(monkeypatch):
    mock_service = Mock()

    mock_service.search_resources.return_value = {
        "status": "success",
        "query": "cat nutrition",
        "results": [],
        "result_count": 0,
        "limitations": [],
    }

    monkeypatch.setattr(
        resource_tools,
        "resource_service",
        mock_service,
    )

    resource_tools.search_pet_care_resources.invoke({
        "query": "cat nutrition",
    })

    mock_service.search_resources.assert_called_once_with(
        query="cat nutrition",
        species="both",
        topic="general",
        jurisdiction="Finland",
    )
