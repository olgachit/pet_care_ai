
import sqlite3
import os
import json
from pathlib import Path
from src.database.connection import get_connection

BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data" / "recommendation_profiles"

# Create the data directory if it doesn't exist
DATA_DIR.mkdir(parents=True, exist_ok=True)

def save_local_answers(user_id, answers):

    file_path = DATA_DIR / f"user_{user_id}.json"
    with open(file_path, "w", encoding="utf-8") as file:
        json.dump(
            {
                "user_id": user_id,
                "preferences": answers
            },
            file,
            indent=4
        )

    return file_path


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

    with get_connection() as connection:

        connection.execute("PRAGMA foreign_keys = ON")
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


def get_recommendation_profile(user_id):

    query = """
        SELECT *
        FROM recommendation_profiles
        WHERE user_id = ?
    """

    with get_connection() as connection:
        connection.row_factory = sqlite3.Row
        result = connection.execute(
            query, (user_id,)
        ).fetchone()

    return dict(result) if result else None
