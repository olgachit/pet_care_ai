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
    return response.json()
