from src.auth.login_service import authenticate_user
from src.auth.registration_service import register_user
from src.database.database_service import create_conversation, save_message
from src.database.pets_service import get_user_pets, save_pet
from src.database.recommendation_service import save_recommendation_profile
from src.services.user_context_service import get_user_context


def test_registration_login_pet_profile_and_context_workflow(temp_database):
    user_id = register_user(
        "workflow@example.com",
        "workflowuser",
        "PetCare123!",
        "PetCare123!",
        True,
    )

    assert authenticate_user(" workflow@example.com ", "PetCare123!") == user_id
    assert authenticate_user("workflow@example.com", "wrong-password") is None

    conversation_id = create_conversation("workflow-session", "My pet", user_id)
    save_message(conversation_id, "user", "Help me choose a dog.")

    save_pet(user_id, {
        "name": "Nova",
        "species": "dog",
        "sex": "female",
        "breed": "Beagle",
        "date_of_birth": "2020-05-10",
        "age_estimated": False,
        "weight_kg": 11.0,
        "notes": "Calm",
    })
    save_recommendation_profile(user_id, {
        "species": "dog",
        "home": "apartment",
        "time": "30_60",
        "children": True,
        "other_pets": False,
        "experience": "some_experience",
    })

    context = get_user_context(user_id)
    assert context["preferences"]["preferred_species"] == "dog"
    assert context["pets"][0]["name"] == "Nova"
    assert get_user_pets(user_id)[0]["breed"] == "Beagle"
