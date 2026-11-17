from src.database.pets_service import (
    delete_pet,
    get_user_pets,
    save_pet,
    update_pet,
)
from src.database.user_service import create_user


def pet_data(name="Milo", species="dog"):
    return {
        "name": name,
        "species": species,
        "sex": "male",
        "breed": "Mixed",
        "date_of_birth": "2022-01-01",
        "age_estimated": False,
        "weight_kg": 12.5,
        "notes": "Friendly",
    }


def test_save_and_list_pet(temp_database):
    user_id = create_user("pets1@example.com", "pets1", "hash")
    pet_id = save_pet(user_id, pet_data())

    pets = get_user_pets(user_id)

    assert pet_id > 0
    assert pets[0]["name"] == "Milo"
    assert pets[0]["species"] == "dog"
    assert get_user_pets(999) == []


def test_update_pet_owned_by_user(temp_database):
    user_id = create_user("pets2@example.com", "pets2", "hash")
    pet_id = save_pet(user_id, pet_data())

    assert update_pet(user_id, pet_id, pet_data(name="Otis", species="cat"))
    assert get_user_pets(user_id)[0]["name"] == "Otis"
    assert get_user_pets(user_id)[0]["species"] == "cat"
    assert not update_pet(999, pet_id, pet_data())


def test_delete_pet_requires_matching_owner(temp_database):
    user_id = create_user("pets3@example.com", "pets3", "hash")
    pet_id = save_pet(user_id, pet_data())

    assert not delete_pet(999, pet_id)
    assert get_user_pets(user_id)
    assert delete_pet(user_id, pet_id)
    assert get_user_pets(user_id) == []
