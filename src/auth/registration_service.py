import re
import sqlite3

from src.auth.password_utils import hash_password
from src.database.user_service import (create_user, get_user_by_email, get_user_by_username)

def is_valid_email(email: str) -> bool:
    """Check whether an email as a valid basic format."""

    pattern = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"

    return re.match(pattern, email) is not None

def is_valid_password(password: str) -> bool:
    """Check the minimum password requirements."""

    has_minimum_length = len(password) >= 8
    has_number = any(char.isdigit() for char in password)
    has_special_character = any(not char.isalnum() and not char.isspace() for char in password)

    return(has_minimum_length and (has_number or has_special_character))

def passwords_match(password: str, confirm_password: str) -> bool:
    """Check whether both password fields match."""

    return(password == confirm_password)

def validate_registration(
        email: str,
        username: str | None,
        password: str,
        confirm_password: str,
        age_confirmed: bool
) -> None:
    """Validate all registration fields."""

    if not email or not email.strip():
        raise ValueError("Email is required.")

    if not is_valid_email(email):
        raise ValueError("Enter a valid email address.")

    if username is not None and not username.strip():
        username = None

    if not is_valid_password(password):
        raise ValueError("Password must be at least 8 characters and include a number or symbol.")

    if not passwords_match(password, confirm_password):
        raise ValueError("Passwords do not match.")

    if not age_confirmed:
        raise ValueError("You must be 18 or older to register.")

def register_user(
        email: str,
        username: str | None,
        password: str,
        confirm_password: str,
        age_confirmed: bool
) -> int:
    """Validate and register a new user."""

    # Normalize email and username
    email = email.strip()
    username = username.strip() if username else None

    if username == "":
        username = None

    # Validate registration fields
    validate_registration(email, username, password, confirm_password, age_confirmed)

    # Check for existing accounts
    if get_user_by_email(email):
        raise ValueError("This email is already registered.")

    if username and get_user_by_username(username):
        raise ValueError("This username is taken.")

    # Hash password before storing it
    password_hash = hash_password(password)

    # Create user in database
    try:
        return create_user(email, username, password_hash)

    except sqlite3.IntegrityError as error:
        # Handle duplicate entries if another registration
        # creates the same email or username simultaneously.
        message = str(error)

        if "users.email" in message:
            raise ValueError("An account with this email already exists.") from error

        if "users.username" in message:
            raise ValueError("This username is already taken.") from error

        raise
