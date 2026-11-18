from src.providers.tavily_resource_provider import TavilyResourceProvider
from unittest.mock import Mock
import pytest

def main():
    provider = TavilyResourceProvider()

    response = provider.search(
        query="Dog registration requirements in Finland",
        approved_domains=["ruokavirasto.fi"],
        max_results=3
    )

    for result in response.get("results", []):
        print("\nTitle:", result.get("title"))
        print("URL:", result.get("url"))


if __name__ == "__main__":
    main()


def test_tavily_search_returns_mocked_response_and_uses_restricted_domains():
    client = Mock()
    client.search.return_value = {
        "results": [
            {"title": "Puppy vaccines", "url": "https://ruokavirasto.fi/vaccines"}
        ]
    }
    provider = TavilyResourceProvider(client=client)

    response = provider.search(
        query="  Puppy vaccine schedule  ",
        approved_domains=["ruokavirasto.fi"],
        max_results=3,
    )

    assert response["results"][0]["title"] == "Puppy vaccines"
    client.search.assert_called_once_with(
        query="Puppy vaccine schedule",
        include_domains=["ruokavirasto.fi"],
        include_domains_mode="restrict",
        search_depth="basic",
        max_results=3,
    )


@pytest.mark.parametrize(
    ("query", "domains"),
    [
        ("", ["ruokavirasto.fi"]),
        ("   ", ["ruokavirasto.fi"]),
        (None, ["ruokavirasto.fi"]),
        ("valid query", []),
        ("valid query", None),
        ("valid query", [""]),
        ("valid query", ["ruokavirasto.fi", ""]),
    ],
)
def test_tavily_search_rejects_invalid_query_or_domains(query, domains):
    provider = TavilyResourceProvider(client=Mock())

    with pytest.raises(ValueError):
        provider.search(query=query, approved_domains=domains)


@pytest.mark.parametrize("max_results", [True, False, 0, 6, 1.5, "3", None])
def test_tavily_search_rejects_invalid_result_limits(max_results):
    provider = TavilyResourceProvider(client=Mock())

    with pytest.raises(
        ValueError,
        match="max_results must be an integer between 1 and 5",
    ):
        provider.search(
            query="dog care",
            approved_domains=["ruokavirasto.fi"],
            max_results=max_results,
        )


def test_tavily_search_propagates_api_errors():
    client = Mock()
    client.search.side_effect = RuntimeError("Tavily unavailable")
    provider = TavilyResourceProvider(client=client)

    with pytest.raises(RuntimeError, match="Tavily unavailable"):
        provider.search(
            query="dog care",
            approved_domains=["ruokavirasto.fi"],
        )


def test_tavily_provider_requires_api_key(monkeypatch):
    monkeypatch.delenv("TAVILY_API_KEY", raising=False)

    with pytest.raises(ValueError, match="TAVILY_API_KEY not found"):
        TavilyResourceProvider()
