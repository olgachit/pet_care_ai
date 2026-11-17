from src.providers.tavily_resource_provider import TavilyResourceProvider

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
