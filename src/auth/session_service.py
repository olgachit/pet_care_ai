import hashlib
import secrets
from datetime import datetime, timedelta, timezone

from src.database.connection import managed_connection

AUTH_COOKIE_NAME = "petcare_auth_session"
AUTH_SESSION_LIFETIME = timedelta(days=30)


def _token_hash(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def create_auth_session(user_id: int) -> tuple[str, datetime]:
    """Create a revocable browser session and return its token and expiry."""
    token = secrets.token_urlsafe(32)
    expires_at = datetime.now(timezone.utc) + AUTH_SESSION_LIFETIME

    with managed_connection() as connection:
        connection.execute(
            """
            INSERT INTO auth_sessions (user_id, token_hash, expires_at)
            VALUES (?, ?, ?)
            """,
            (user_id, _token_hash(token), expires_at.isoformat()),
        )
        connection.commit()

    return token, expires_at


def get_auth_session_user(token: str | None) -> int | None:
    """Return the user ID for a valid, unexpired browser session."""
    if not token:
        return None

    with managed_connection() as connection:
        session = connection.execute(
            """
            SELECT user_id
            FROM auth_sessions
            WHERE token_hash = ? AND expires_at > ?
            """,
            (_token_hash(token), datetime.now(timezone.utc).isoformat()),
        ).fetchone()

    return session[0] if session else None


def revoke_auth_session(token: str) -> None:
    """Invalidate a browser session token."""
    with managed_connection() as connection:
        connection.execute(
            "DELETE FROM auth_sessions WHERE token_hash = ?",
            (_token_hash(token),),
        )
        connection.commit()
