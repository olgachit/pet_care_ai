import sqlite3
from src.database.connection import get_connection


def save_recommendation_profile(user_id, answers):
    query = """
        INSERT INTO recommendation_profiles (
            user_id,
            preferred_species,
            home_type,
            daily_care_time,
            has_children,
            has_other_pets,
            experience_level
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)

        ON CONFLICT(user_id)
        DO UPDATE SET
            preferred_species = excluded.preferred_species,
            home_type = excluded.home_type,
            daily_care_time = excluded.daily_care_time,
            has_children = excluded.has_children,
            has_other_pets = excluded.has_other_pets,
            experience_level = excluded.experience_level,
            updated_at = CURRENT_TIMESTAMP
    """

    connection = get_connection()

    try:
        connection.execute(
            query,
            (
                user_id,
                answers["species"],
                answers["home"],
                answers["time"],
                int(answers["children"]),
                int(answers["other_pets"]),
                answers["experience"]
            )
        )

        connection.commit()

    finally:
        connection.close()


def get_recommendation_profile(user_id):

    query = "SELECT * FROM recommendation_profiles WHERE user_id = ?"

    connection = get_connection()

    try:
        connection.row_factory = sqlite3.Row

        result = connection.execute(query, (user_id,)).fetchone()

        return dict(result) if result else None

    finally:
        connection.close()
