import sqlite3
from src.database.connection import get_connection

def save_pet(user_id, pet_data):
    query = """
        INSERT INTO pets (
            user_id,
            name,
            species,
            sex,
            breed,
            date_of_birth,
            age_estimated,
            weight_kg,
            notes
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """

    connection = get_connection()

    try:
        cursor = connection.execute(
            query,
            (
                user_id,
                pet_data["name"],
                pet_data["species"],
                pet_data["sex"],
                pet_data["breed"],
                pet_data["date_of_birth"],
                pet_data["age_estimated"],
                pet_data["weight_kg"],
                pet_data["notes"]
            )
        )

        connection.commit()

        return cursor.lastrowid
    
    finally:
        connection.close()

        
def delete_pet(user_id, pet_id):
    query = """
        DELETE FROM pets
        WHERE id = ? AND user_id = ?
    """

    connection = get_connection()

    try:
        cursor = connection.execute(query, (pet_id, user_id))
        connection.commit()

        return cursor.rowcount > 0

    finally:
        connection.close()


def update_pet(user_id, pet_id, pet_data):
    query = """
        UPDATE pets
        SET name = ?,
            species = ?,
            sex = ?,
            breed = ?,
            date_of_birth = ?,
            age_estimated = ?,
            weight_kg = ?,
            notes = ?
        WHERE id = ? AND user_id = ?
    """

    connection = get_connection()

    try:
        cursor = connection.execute(
            query,
            (
                pet_data["name"],
                pet_data["species"],
                pet_data["sex"],
                pet_data["breed"],
                pet_data["date_of_birth"],
                pet_data["age_estimated"],
                pet_data["weight_kg"],
                pet_data["notes"],
                pet_id,
                user_id
            )
        )

        connection.commit()

        return cursor.rowcount > 0

    finally:
        connection.close()


def get_user_pets(user_id):
    query = """
        SELECT * FROM pets
        WHERE user_id = ?
        ORDER BY created_at DESC
    """

    connection = get_connection()

    try:
        connection.row_factory = sqlite3.Row

        results = connection.execute(query, (user_id,)).fetchall()

        return [dict(row) for row in results]

    finally:
        connection.close()
