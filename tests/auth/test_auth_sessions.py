import unittest
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

from src.auth.session_service import (
    create_auth_session,
    get_auth_session_user,
    revoke_auth_session,
)
from src.database.connection import managed_connection
from src.database.schema import create_tables


class TestAuthSessions(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

        database_patch = patch(
            "src.database.connection.DATABASE_PATH",
            Path(self.temp_dir.name) / "auth_sessions_test.db",
        )
        database_patch.start()
        self.addCleanup(database_patch.stop)

        create_tables()
        with managed_connection() as connection:
            cursor = connection.execute(
                "INSERT INTO users (email, password_hash) VALUES (?, ?)",
                ("session-test@example.com", "test-hash"),
            )
            self.user_id = cursor.lastrowid
            connection.commit()

    def test_auth_session_survives_lookup_without_storing_raw_token(self):
        token, expires_at = create_auth_session(self.user_id)

        self.assertGreater(expires_at, datetime.now(timezone.utc))
        self.assertEqual(get_auth_session_user(token), self.user_id)

        with managed_connection() as connection:
            stored_hash = connection.execute(
                "SELECT token_hash FROM auth_sessions"
            ).fetchone()[0]

        self.assertNotEqual(stored_hash, token)

    def test_revoked_auth_session_is_rejected(self):
        token, _ = create_auth_session(self.user_id)

        revoke_auth_session(token)

        self.assertIsNone(get_auth_session_user(token))

    def test_expired_auth_session_is_rejected(self):
        token, _ = create_auth_session(self.user_id)

        with managed_connection() as connection:
            connection.execute(
                "UPDATE auth_sessions SET expires_at = ?",
                ((datetime.now(timezone.utc) - timedelta(seconds=1)).isoformat(),),
            )
            connection.commit()

        self.assertIsNone(get_auth_session_user(token))


if __name__ == "__main__":
    unittest.main()
