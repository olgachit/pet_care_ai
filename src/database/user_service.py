from src.database.connection import get_connection

def create_user(email: str, username: str | None, password_hash: str) -> int:
    """Create a new user and return the generated user ID."""

    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            INSERT INTO users (email, username, password_hash)
            VALUES (?, ?, ?)
            """,
            (email, username, password_hash)
        )

        connection.commit()

        return cursor.lastrowid

    finally:
        connection.close()

def get_user_by_email(email: str):
    """Find a user by email address."""

    connection = get_connection()

    try:
        user = connection.execute(
            " SELECT * FROM users WHERE email = ?",
            (email,)
        ).fetchone()

        return user
    finally:
        connection.close()

def get_user_by_username(username: str):
    """Find a user by username."""

    connection = get_connection()

    try:
        user = connection.execute(
            "SELECT * FROM users WHERE username = ?",
            (username,)
        ).fetchone()

        return user

    finally:
        connection.close()
        