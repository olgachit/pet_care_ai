import pytest

from unittest.mock import Mock
from src.services.pet_care_resource_service import PetCareResourceService

def test_finnish_legal_search_uses_only_ruokavirasto():
    result = PetCareResourceService.select_approved_domains(
        species="dog",
        topic="legal",
        jurisdiction="Finland",
    )

    assert result == ["ruokavirasto.fi"]


def test_finnish_welfare_search_uses_only_ruokavirasto():
    result = PetCareResourceService.select_approved_domains(
        topic="welfare",
        jurisdiction="Finland",
    )

    assert result == ["ruokavirasto.fi"]


def test_finnish_general_dog_search():
    result = PetCareResourceService.select_approved_domains(
        species="dog",
        topic="general",
        jurisdiction="Finland",
    )

    assert result[0] == "ruokavirasto.fi"
    assert "pdsa.org.uk" in result
    assert "avma.org" in result
    assert "merckvetmanual.com" in result
    assert "icatcare.org" not in result


def test_finnish_general_cat_search_includes_cat_specialist():
    result = PetCareResourceService.select_approved_domains(
        species="cat",
        topic="general",
        jurisdiction="Finland",
    )

    assert "ruokavirasto.fi" in result
    assert "icatcare.org" in result


def test_cat_behaviour_search_includes_icatcare():
    result = PetCareResourceService.select_approved_domains(
        species="cat",
        topic="behaviour",
    )

    assert "icatcare.org" in result
    assert "pdsa.org.uk" in result


def test_dog_behaviour_search_excludes_icatcare():
    result = PetCareResourceService.select_approved_domains(
        species="dog",
        topic="behaviour",
    )

    assert "icatcare.org" not in result
    assert "pdsa.org.uk" in result


def test_health_search_includes_veterinary_sources():
    result = PetCareResourceService.select_approved_domains(
        species="dog",
        topic="health",
    )

    assert "merckvetmanual.com" in result
    assert "avma.org" in result


def test_non_finnish_general_search_excludes_ruokavirasto():
    result = PetCareResourceService.select_approved_domains(
        species="dog",
        topic="general",
        jurisdiction="United States",
    )

    assert "ruokavirasto.fi" not in result


def test_unsupported_legal_jurisdiction_raises_error():
    with pytest.raises(ValueError):
        PetCareResourceService.select_approved_domains(
            topic="legal",
            jurisdiction="United States",
        )


@pytest.mark.parametrize("species", ["bird", "", "rabbit", None])
def test_invalid_species_raises_error(species):
    with pytest.raises(ValueError):
        PetCareResourceService.select_approved_domains(species=species)


@pytest.mark.parametrize("topic", ["vaccination", "training", "", None])
def test_invalid_topic_raises_error(topic):
    with pytest.raises(ValueError):
        PetCareResourceService.select_approved_domains(topic=topic)


@pytest.mark.parametrize("jurisdiction", ["", None])
def test_invalid_jurisdiction_raises_error(jurisdiction):
    with pytest.raises(ValueError):
        PetCareResourceService.select_approved_domains(
            jurisdiction=jurisdiction
        )


def create_mock_provider(results):
    """Create a mock provider with predefined Tavily results."""

    provider = Mock()
    provider.search.return_value = {"results": results}
    return provider


def test_search_resources_returns_normalized_results():
    provider = create_mock_provider([
        {
            "title": "Dog registration",
            "url": "https://www.ruokavirasto.fi/dogs/registration/",
            "content": "Information about dog registration.",
        }
    ])

    service = PetCareResourceService(provider=provider)

    result = service.search_resources(
        query="dog registration",
        topic="legal",
    )

    assert result["status"] == "success"
    assert result["result_count"] == 1
    assert result["results"][0]["source"] == "ruokavirasto.fi"
    assert result["results"][0]["url"] == (
        "https://ruokavirasto.fi/dogs/registration"
    )


def test_search_resources_removes_duplicate_urls():
    provider = create_mock_provider([
        {
            "title": "Dog registration",
            "url": "https://www.ruokavirasto.fi/dogs/registration/",
            "content": "First result.",
        },
        {
            "title": "Dog registration",
            "url": "https://ruokavirasto.fi/dogs/registration",
            "content": "Duplicate result.",
        },
    ])

    service = PetCareResourceService(provider=provider)

    result = service.search_resources(
        query="dog registration",
        topic="legal",
    )

    assert result["result_count"] == 1


def test_search_resources_rejects_unapproved_domains():
    provider = create_mock_provider([
        {
            "title": "Untrusted result",
            "url": "https://example.com/dog-care",
            "content": "Untrusted content.",
        }
    ])

    service = PetCareResourceService(provider=provider)

    result = service.search_resources(
        query="dog care",
        topic="legal",
    )

    assert result["result_count"] == 0
    provider.search.assert_called_once()


def test_search_resources_rejects_invalid_url_scheme():
    provider = create_mock_provider([
        {
            "title": "Invalid URL",
            "url": "javascript:alert(1)",
            "content": "Invalid content.",
        }
    ])

    service = PetCareResourceService(provider=provider)

    result = service.search_resources(
        query="dog registration",
        topic="legal",
    )

    assert result["result_count"] == 0


@pytest.mark.parametrize(
    ("query", "species", "expected_query"),
    [
        ("dog registration", "dog", "dog registration"),
        ("Registration for Dogs", "dog", "Registration for Dogs"),
        ("registration", "dog", "dog registration"),
        ("dog registration", "both", "cat dog registration"),
    ],
)
def test_search_resources_passes_selected_domains_to_provider(query, species, expected_query):
    provider = create_mock_provider([])
    service = PetCareResourceService(provider=provider)

    service.search_resources(
        query=query,
        species=species,
        topic="legal",
        jurisdiction="Finland",
        max_results=3,
    )

    provider.search.assert_called_once_with(
        query=expected_query,
        approved_domains=["ruokavirasto.fi"],
        max_results=3,
    )


@pytest.mark.parametrize(
    "query",
    ["", "   ", None, 123],
)
def test_search_resources_rejects_invalid_query(query):
    service = PetCareResourceService(provider=Mock())

    with pytest.raises(ValueError):
        service.search_resources(query=query)


@pytest.mark.parametrize(
    "max_results",
    [0, 6, -1, 2.5, True],
)
def test_search_resources_rejects_invalid_max_results(max_results):
    service = PetCareResourceService(provider=Mock())

    with pytest.raises(ValueError):
        service.search_resources(
            query="dog care",
            max_results=max_results,
        )
