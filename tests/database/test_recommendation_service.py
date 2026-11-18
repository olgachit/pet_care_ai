from src.database.recommendation_service import (
    get_recommendation_profile,
    save_recommendation_profile,
)
from src.database.user_service import create_user


answers = {
    "species": "dog",
    "home": "apartment",
    "time": "30_60",
    "children": True,
    "other_pets": False,
    "experience": "some_experience",
}


def test_save_and_get_recommendation_profile(temp_database):
    user_id = create_user("recommendation1@example.com", "recommendation1", "hash")
    save_recommendation_profile(user_id, answers)

    profile = get_recommendation_profile(user_id)

    assert profile["preferred_species"] == "dog"
    assert profile["has_children"] == 1
    assert profile["has_other_pets"] == 0


def test_profile_is_updated_not_duplicated(temp_database):
    user_id = create_user("recommendation2@example.com", "recommendation2", "hash")
    save_recommendation_profile(user_id, answers)
    updated = dict(answers, species="cat", home="small_house", time="over_60")

    save_recommendation_profile(user_id, updated)

    profile = get_recommendation_profile(user_id)
    assert profile["preferred_species"] == "cat"
    assert profile["home_type"] == "small_house"
    assert profile["daily_care_time"] == "over_60"
