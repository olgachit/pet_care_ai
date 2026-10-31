import requests

BASE_URL = "https://dogapi.dog/api/v2"

# Dog API supports pagination, so we can limit the number of breeds returned.
# There are total 283 breeds in the Dog API.

def get_dog_breeds(limit: int = 5, page: int = 1) -> dict:
    """
    Fetch a page of dog breeds from the Dog API.

    Args:
        limit (int): Maximum breeds per page.
        page (int): Page number, starting from 1.

    Returns:
        dict: API response containing breed records and pagination metadata.
    """
    if isinstance(limit, bool) or not isinstance(limit, int) or limit < 1:
        raise ValueError("limit must be a positive integer")

    if isinstance(page, bool) or not isinstance(page, int) or page < 1:
        raise ValueError("page must be a positive integer")

    response = requests.get(
        f"{BASE_URL}/breeds",
        params={
            "page[size]": limit,
            "page[number]": page
        },
        timeout=20
    )

    response.raise_for_status()
    data = response.json()

    if not isinstance(data, dict) or "data" not in data:
        raise ValueError("Invalid Dog API response: expected a 'data' field")

    if not isinstance(data["data"], list):
        raise ValueError("Invalid Dog API response: 'data' must be a list")

    return data
