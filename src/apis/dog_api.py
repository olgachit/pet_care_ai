import requests

BASE_URL = "https://dogapi.dog/api/v2"


def get_dog_breeds(limit: int = 5) -> dict:
    """
    Fetch dog breeds from the Dog API.

    Args:
        limit (int): Number of breeds to request.

    Returns:
        dict: API response containing breed records.

    Raises:
        ValueError: If limit is invalid.
        requests.RequestException: If the API request fails.
    """
    if isinstance(limit, bool) or not isinstance(limit, int) or limit < 1:
        raise ValueError("limit must be a positive integer")

    response = requests.get(
        f"{BASE_URL}/breeds",
        params={"page[size]": limit},
        timeout=20
    )

    response.raise_for_status()
    data = response.json()

    if not isinstance(data, dict) or "data" not in data:
        raise ValueError("Invalid Dog API response: expected a 'data' field")

    if not isinstance(data["data"], list):
        raise ValueError("Invalid Dog API response: 'data' must be a list")

    return data

def search_dog_breed(breed_name: str) -> dict | None:
    """Search all Dog API pages for an exact breed name."""

    if not isinstance(breed_name, str) or not breed_name.strip():
        raise ValueError("Breed name cannot be empty")

    target = breed_name.strip().casefold()

    url = f"{BASE_URL}/breeds"
    params = {"page[size]": 100}

    while url:

        response = requests.get(
            url,
            params=params,
            timeout=20
        )

        response.raise_for_status()
        data = response.json()

        for dog in data.get("data", []):

            name = dog.get("attributes", {}).get("name", "")

            if name.strip().casefold() == target:
                return dog

        # Follow the next pagination link.
        url = data.get("links", {}).get("next")
        params = None

    return None