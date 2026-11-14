from src.database.connection import managed_connection

def create_user(email: str, username: str | None, password_hash: str) -> int:
    """Create a new user and return the generated user ID."""

    with managed_connection() as connection:
        cursor = connection.execute(
            """
            INSERT INTO users (email, username, password_hash)
            VALUES (?, ?, ?)
            """,
            (email, username, password_hash)
        )

        connection.commit()

        return cursor.lastrowid


def get_user_by_email(email: str):
    """Find a user by email address."""

    with managed_connection() as connection:
        user = connection.execute(
            "SELECT * FROM users WHERE email = ?",
            (email,)
        ).fetchone()

        return user


def get_user_by_username(username: str):
    """Find a user by username."""

    with managed_connection() as connection:
        user = connection.execute(
            "SELECT * FROM users WHERE username = ?",
            (username,)
        ).fetchone()

        return user
        