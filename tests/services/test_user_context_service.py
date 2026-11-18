from src.database.pets_service import save_pet
from src.database.recommendation_service import save_recommendation_profile
from src.database.user_service import create_user
from src.services.user_context_service import format_user_context, get_user_context


def test_empty_context_has_safe_default(temp_database):
    context = get_user_context(55)

    assert context == {"preferences": None, "pets": []}
    assert "no saved pet profiles" in format_user_context(context)


def test_context_combines_preferences_and_pets(temp_database):
    user_id = create_user("context@example.com", "context", "hash")
    save_recommendation_profile(user_id, {
        "species": "both",
        "home": "large_house",
        "time": "over_60",
        "children": True,
        "other_pets": True,
        "experience": "experienced",
    })
    save_pet(user_id, {
        "name": "Milo",
        "species": "dog",
        "sex": "male",
        "breed": "Beagle",
        "date_of_birth": "2021-04-02",
        "age_estimated": False,
        "weight_kg": 10.0,
        "notes": "Good with children",
    })

    context = get_user_context(user_id)
    text = format_user_context(context)

    assert context["preferences"]["preferred_species"] == "both"
    assert context["pets"][0]["name"] == "Milo"
    assert "Preferred species: both" in text
    assert "Name: Milo" in text
    assert "Weight: 10.0 kg" in text
