from unittest.mock import Mock

import pytest
import requests

from src.apis.cat_api import get_cat_breeds, search_cat_breeds
from src.apis.dog_api import get_dog_breeds, search_dog_breed


def test_dog_api_returns_valid_page(monkeypatch):
    response = Mock()
    response.json.return_value = {"data": [{"id": "1", "attributes": {"name": "Dog"}}]}
    monkeypatch.setattr("src.apis.dog_api.requests.get", Mock(return_value=response))

    result = get_dog_breeds(limit=10, page=2)

    assert result["data"][0]["id"] == "1"
    response.raise_for_status.assert_called_once()


@pytest.mark.parametrize("limit,page", [(True, 1), (0, 1), (5, True), (5, 0)])
def test_dog_api_rejects_invalid_pagination(limit, page):
    with pytest.raises(ValueError):
        get_dog_breeds(limit=limit, page=page)


def test_dog_api_search_follows_next_page(monkeypatch):
    first = Mock()
    first.json.return_value = {
        "data": [{"attributes": {"name": "Beagle"}}],
        "links": {"next": "https://example.test/page-2"},
    }
    second = Mock()
    second.json.return_value = {
        "data": [{"id": "target", "attributes": {"name": "Labrador"}}],
        "links": {"next": None},
    }
    get = Mock(side_effect=[first, second])
    monkeypatch.setattr("src.apis.dog_api.requests.get", get)

    assert search_dog_breed(" Labrador ")["id"] == "target"
    assert get.call_count == 2


def test_dog_api_network_failure_is_propagated(monkeypatch):
    response = Mock()
    response.raise_for_status.side_effect = requests.HTTPError("offline")
    monkeypatch.setattr("src.apis.dog_api.requests.get", Mock(return_value=response))

    with pytest.raises(requests.HTTPError):
        get_dog_breeds()


def test_cat_api_validates_key_and_response(monkeypatch):
    monkeypatch.setenv("CAT_API_KEY", "test-key")
    response = Mock()
    response.json.return_value = [{"id": "bengal", "name": "Bengal"}]
    monkeypatch.setattr("src.apis.cat_api.requests.get", Mock(return_value=response))

    assert get_cat_breeds()[0]["name"] == "Bengal"


def test_cat_api_rejects_missing_key(monkeypatch):
    monkeypatch.delenv("CAT_API_KEY", raising=False)
    monkeypatch.setattr("src.apis.cat_api.get_cat_api_key", lambda: (_ for _ in ()).throw(ValueError("missing")))

    with pytest.raises(ValueError):
        search_cat_breeds("Bengal")


def test_cat_api_validates_list_and_required_fields(monkeypatch):
    monkeypatch.setenv("CAT_API_KEY", "test-key")
    response = Mock()
    response.json.return_value = [{"id": "bengal"}]
    monkeypatch.setattr("src.apis.cat_api.requests.get", Mock(return_value=response))

    with pytest.raises(ValueError):
        get_cat_breeds()
