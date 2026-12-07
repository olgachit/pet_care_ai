import re
from urllib.parse import urlparse, urlunparse

from src.providers.tavily_resource_provider import TavilyResourceProvider

class PetCareResourceService:

    def __init__(self, provider=None):
        """Initialize the resource service with a Tavily provider."""
        self.provider = provider if provider is not None else TavilyResourceProvider()

    """Apply PetCare AI rules when selecting trusted resource sources."""

    APPROVED_DOMAINS = {
        "ruokavirasto": "ruokavirasto.fi",
        "avma": "avma.org",
        "pdsa": "pdsa.org.uk",
        "icatcare": "icatcare.org",
        "merck": "merckvetmanual.com",
        "jordbruksverket": "jordbruksverket.se",
    }

    VALID_SPECIES = {"dog", "cat", "both"}

    VALID_TOPICS = {
        "general",
        "health",
        "nutrition",
        "behaviour",
        "welfare",
        "legal",
    }

    @classmethod
    def select_approved_domains(
        cls,
        species: str = "both",
        topic: str = "general",
        jurisdiction: str = "Finland",
    ) -> list[str]:
        """Select trusted domains based on the request."""

        # Validate inputs
        if not isinstance(species, str) or species.lower() not in cls.VALID_SPECIES:
            raise ValueError("species must be dog, cat, or both.")

        if not isinstance(topic, str) or topic.lower() not in cls.VALID_TOPICS:
            raise ValueError(
                "topic must be general, health, nutrition, behaviour, welfare, or legal."
            )

        if not isinstance(jurisdiction, str) or not jurisdiction.strip():
            raise ValueError("jurisdiction cannot be empty.")

        species = species.lower()
        topic = topic.lower()
        jurisdiction = jurisdiction.strip().lower()

        is_finland = jurisdiction == "finland"

        # Finnish legal and animal welfare questions
        if topic in {"legal", "welfare"}:
            if is_finland:
                return [cls.APPROVED_DOMAINS["ruokavirasto"]]

            if jurisdiction == "sweden":
                return [cls.APPROVED_DOMAINS["jordbruksverket"]]

            raise ValueError(
                "No approved jurisdiction-specific legal source is configured "
                "for this jurisdiction."
            )

        domains = []

        # Include Ruokavirasto for general Finnish pet-care searches
        if is_finland and topic == "general":
            domains.append(cls.APPROVED_DOMAINS["ruokavirasto"])

        # Select international sources based on topic
        if topic == "health":
            domains.extend([
                cls.APPROVED_DOMAINS["merck"],
                cls.APPROVED_DOMAINS["avma"],
            ])

        elif topic == "nutrition":
            domains.extend([
                cls.APPROVED_DOMAINS["pdsa"],
                cls.APPROVED_DOMAINS["avma"],
            ])

        elif topic == "behaviour":
            domains.append(cls.APPROVED_DOMAINS["pdsa"])

        else:  # general
            domains.extend([
                cls.APPROVED_DOMAINS["pdsa"],
                cls.APPROVED_DOMAINS["avma"],
                cls.APPROVED_DOMAINS["merck"],
            ])

        # Add the cat specialist source when relevant
        if species in {"cat", "both"} and topic in {"general", "health", "behaviour"}:
            domains.append(cls.APPROVED_DOMAINS["icatcare"])

        # Remove duplicates while preserving order
        return list(dict.fromkeys(domains))

    
    def search_resources(
        self,
        query: str,
        species: str = "both",
        topic: str = "general",
        jurisdiction: str = "Finland",
        max_results: int = 5,
    ) -> dict:
        """Search approved pet-care sources and return normalized results."""

        # Validate query
        if not isinstance(query, str) or not query.strip():
            raise ValueError("query cannot be empty.")

        # Validate max_results
        if (
            isinstance(max_results, bool)
            or not isinstance(max_results, int)
            or not 1 <= max_results <= 5
        ):
            raise ValueError("max_results must be an integer between 1 and 5.")

        query = query.strip()

        # Select approved sources
        approved_domains = self.select_approved_domains(
            species=species,
            topic=topic,
            jurisdiction=jurisdiction,
        )

        # Add species and jurisdiction context to improve search relevance.
        species = species.lower()
        species_terms = ("dog", "cat") if species == "both" else (species,)
        query_words = set(re.findall(r"\w+", query.casefold()))
        missing_terms = [
            term for term in species_terms
            if term not in query_words and f"{term}s" not in query_words
        ]
        search_query = " ".join([*missing_terms, query])

        if jurisdiction.strip().lower() != "finland":
            search_query = f"{search_query} {jurisdiction}"

        # Call Tavily once.
        response = self.provider.search(
            query=search_query,
            approved_domains=approved_domains,
            max_results=max_results,
        )

        # Normalize and deduplicate results
        normalized_results = []
        seen_urls = set()

        for item in response.get("results", []):
            url = item.get("url", "").strip()

            if not url:
                continue

            parsed = urlparse(url)

            # Only allow HTTP/HTTPS URLs from approved domains.
            hostname = (parsed.hostname or "").lower()

            if parsed.scheme not in {"http", "https"}:
                continue

            if not any(
                hostname == domain or hostname.endswith("." + domain)
                for domain in approved_domains
            ):
                continue

            # Normalize www and non-www URLs.
            normalized_url = urlunparse((
                parsed.scheme.lower(),
                hostname.removeprefix("www."),
                parsed.path.rstrip("/"),
                "",
                parsed.query,
                "",
            ))

            if normalized_url in seen_urls:
                continue

            seen_urls.add(normalized_url)

            normalized_results.append({
                "title": item.get("title", "").strip(),
                "source": hostname.removeprefix("www."),
                "url": normalized_url,
                "summary": item.get("content", "").strip(),
                "language": None,
                "last_updated": None,
            })

            if len(normalized_results) >= max_results:
                break

        return {
            "status": "success",
            "query": query,
            "results": normalized_results,
            "result_count": len(normalized_results),
            "limitations": [],
        }
