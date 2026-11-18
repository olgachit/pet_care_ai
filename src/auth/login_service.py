from src.auth.password_utils import verify_password
from src.database.user_service import get_user_by_email


def authenticate_user(email: str, password: str) -> int | None:
    """Return the user's ID when the credentials are valid."""
    email = email.strip()
    if not email or not password:
        return None

    user = get_user_by_email(email)
    if user is None:
        return None

    try:
        password_matches = verify_password(password, user[3])
    except ValueError:
        return None

    if not password_matches:
        return None

    return user[0]