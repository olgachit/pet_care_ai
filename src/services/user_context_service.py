
from src.database.connection import managed_connection


def get_user_context(user_id):
    """Retrieve the user's recommendation profile and saved pets."""

    with managed_connection() as connection:
        connection.row_factory = __import__("sqlite3").Row

        profile = connection.execute(
            """
            SELECT *
            FROM recommendation_profiles
            WHERE user_id = ?
            """,
            (user_id,)
        ).fetchone()

        pets = connection.execute(
            """
            SELECT *
            FROM pets
            WHERE user_id = ?
            ORDER BY created_at DESC
            """,
            (user_id,)
        ).fetchall()

    return {
        "preferences": dict(profile) if profile else None,
        "pets": [dict(pet) for pet in pets]
    }


def format_user_context(context):

    preferences = context.get("preferences")
    pets = context.get("pets", [])

    sections = []

    if preferences:
        sections.append(
            f"""
            USER'S PET PREFERENCES:
            Preferred species: {preferences['preferred_species']}
            Home: {preferences['home_type']}
            Daily available care time: {preferences['daily_care_time']}
            Children at home: {bool(preferences['has_children'])}
            Other pets at home: {bool(preferences['has_other_pets'])}
            Experience level: {preferences['experience_level']}
            """
        )

    if pets:
        pet_details = []

        for pet in pets:
            details = [
                f"Name: {pet['name']}",
                f"Species: {pet['species']}",
                f"Breed: {pet.get('breed') or 'Unknown'}",
                f"Sex: {pet.get('sex') or 'Not specified'}"
            ]

            if pet.get("date_of_birth") is not None:
                details.append(
                    f"Date of birth: {pet['date_of_birth']}"
                )

            if pet.get("weight_kg") is not None:
                details.append(
                    f"Weight: {pet['weight_kg']} kg"
                )

            if pet.get("notes"):
                details.append(
                    f"Notes: {pet['notes']}"
                )

            pet_details.append("\n".join(details))

        sections.append(
            "SAVED PETS:\n" + "\n\n".join(pet_details)
        )

    if not sections:
        return "The user has no saved pet profiles or preferences."

    return "\n\n".join(sections)
