import os
import requests
from dotenv import load_dotenv

load_dotenv()

BASE_URL = "https://api.thecatapi.com/v1"

def validate_cat_response(data: list) -> list:
    """Validate the structure of a Cat API breed response."""

    if not isinstance(data, list):
        raise ValueError("Invalid Cat API response: expected a list")

    for index, breed in enumerate(data):
        if not isinstance(breed, dict):
            raise ValueError(
                f"Invalid Cat API response: breed at index {index} must be a dictionary"
            )

        missing_keys = [
            key for key in ["id", "name"]
            if key not in breed
        ]

        if missing_keys:
            raise ValueError(
                f"Invalid Cat API response: breed at index {index} "
                f"is missing keys: {missing_keys}"
            )

    return data

# Cat API return a list of breed records, so we can return the entire list. There are total 107 breeds in The Cat API.
def get_cat_breeds() -> list:
    """
    Fetch cat breed information from The Cat API.

    Input: None
    Output: List of cat breed dictionaries.
    """
    api_key = os.getenv("CAT_API_KEY")

    if not api_key:
        try:
            from google.colab import userdata
            api_key = userdata.get("CAT_API_KEY")
        except (ImportError, ModuleNotFoundError):
            pass
        except Exception as exc:
            print(f"Could not read CAT_API_KEY from Colab Secrets: {exc}")

        if not api_key:
            raise ValueError("CAT_API_KEY is missing")

    response = requests.get(
        f"{BASE_URL}/breeds",
        headers={"x-api-key": api_key},
        timeout=20
    )

    response.raise_for_status()

    return validate_cat_response(response.json())


def search_cat_breeds(name: str) -> list:
    """
    Search cat breeds by name.

    Args:
        name (str): Breed name to search.

    Returns:
        list: Matching cat breed records.
    """
    if not isinstance(name, str) or not name.strip():
        raise ValueError("Breed name cannot be empty")

    api_key = os.getenv("CAT_API_KEY")

    if not api_key:
        try:
            from google.colab import userdata
            api_key = userdata.get("CAT_API_KEY")
        except (ImportError, ModuleNotFoundError):
            pass
        except Exception as exc:
            print(f"Could not read CAT_API_KEY from Colab Secrets: {exc}")

        if not api_key:
            raise ValueError("CAT_API_KEY is missing")

    response = requests.get(
        f"{BASE_URL}/breeds/search",
        headers={"x-api-key": api_key},
        params={"q": name.strip()},
        timeout=20
    )

    response.raise_for_status()
    return validate_cat_response(response.json())
