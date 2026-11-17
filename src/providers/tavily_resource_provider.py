import os

from tavily import TavilyClient
from dotenv import load_dotenv
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env")


class TavilyResourceProvider:
    """Retrieve pet-care resources using the Tavily Search API."""

    def __init__(self, client=None):
        """Initialize the Tavily provider."""
        if client is not None:
            self.client = client
            return

        api_key = os.getenv("TAVILY_API_KEY")

        if not api_key:
            raise ValueError("TAVILY_API_KEY not found!")

        self.client = TavilyClient(api_key=api_key)


    def search(self, query: str, approved_domains: list[str], max_results: int = 5) -> dict:
        """
        Search approved websites for relevant pet-care resources.

        Input:
            query: Search question or keywords.
            approved_domains: Websites allowed in the search.
            max_results: Maximum number of results (1-5).

        Output:
            Raw Tavily search response.
        """

        # Validate query
        if not isinstance(query, str) or not query.strip():
            raise ValueError("Search query cannot be empty.")

        # Validate approved domains
        if (
            not isinstance(approved_domains, list)
            or not approved_domains
            or not all(
                isinstance(domain, str) and domain.strip()
                for domain in approved_domains
            )
        ):
            raise ValueError("approved_domains must be a non-empty list of domains.")

        # Validate result limit
        if (
            isinstance(max_results, bool)
            or not isinstance(max_results, int)
            or not 1 <= max_results <= 5
        ):
            raise ValueError("max_results must be an integer between 1 and 5.")

        response = self.client.search(
            query=query.strip(),
            include_domains=approved_domains,
            include_domains_mode="restrict",
            search_depth="basic",
            max_results=max_results
        )

        return response
