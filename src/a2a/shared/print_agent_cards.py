
import json
from urllib.request import urlopen
from urllib.error import URLError, HTTPError

AGENT_PORTS = {
    "breed_adoption": 8001,
    "health_care": 8002,
    "pet_budget": 8003,
    "travel_regulations": 8004,
}

AGENT_CARD_PATH = "/.well-known/agent-card.json"


def print_agent_cards():
    print("=" * 70)
    print("PETCARE AI - A2A AGENT DISCOVERY")
    print("=" * 70)

    for agent_name, port in AGENT_PORTS.items():
        url = f"http://127.0.0.1:{port}{AGENT_CARD_PATH}"

        try:
            with urlopen(url, timeout=5) as response:
                card = json.loads(response.read().decode("utf-8"))

            # Extract the endpoint and protocol binding
            interfaces = card.get("supportedInterfaces", [])

            if interfaces:
                endpoint = interfaces[0].get("url", "Not available")
                protocol_binding = interfaces[0].get(
                    "protocolBinding", "Not available"
                )
            else:
                endpoint = card.get("url", "Not available")
                protocol_binding = card.get(
                    "preferredTransport", "Not available"
                )

            print(f"\nAgent: {card.get('name', agent_name)}")
            print(f"Description: {card.get('description', 'Not available')}")
            print(f"Endpoint: {endpoint}")
            print(f"Protocol Binding: {protocol_binding}")

            print("-" * 70)

        except (URLError, HTTPError, TimeoutError) as error:
            print(f"\nAgent: {agent_name}")
            print(f"Could not retrieve Agent Card: {error}")
            print("-" * 70)

        except json.JSONDecodeError:
            print(f"\nAgent: {agent_name}")
            print("The response was not valid JSON.")
            print("-" * 70)


if __name__ == "__main__":
    print_agent_cards()
