import unittest
import tempfile
from pathlib import Path
from unittest.mock import patch

from src.database.schema import create_tables, migrate_conversations
from src.database.user_service import (create_user, get_user_by_email, get_user_by_username)
from src.database.connection import get_connection

class TestUserService(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp_dir.name) / "test.db"

        self.patcher = patch(
            "src.database.connection.DATABASE_PATH",
            self.db_path
        )
        self.patcher.start()

        create_tables()
        migrate_conversations()

    def tearDown(self):
        self.patcher.stop()
        self.temp_dir.cleanup()

    def test_create_user(self):
        user_id = create_user(
            email="test@example.com",
            username="testuser",
            password_hash="sample_hash"
        )

        self.assertIsInstance(user_id, int)

        connection = get_connection()
        try:
            user = connection.execute(
                "SELECT email, username, password_hash FROM users WHERE id = ?",
                (user_id,)
            ).fetchone()
        finally:
            connection.close()

        self.assertEqual(
            user,
            ("test@example.com", "testuser", "sample_hash")
        )

    def test_create_user_without_username(self):
        user_id = create_user(
            email="test2@example.com",
            username=None,
            password_hash="sample_hash"
        )

        self.assertIsInstance(user_id, int)

    def test_get_user_by_email(self):
        user_id = create_user(
            email="email@example.com",
            username="emailuser",
            password_hash="sample_hash"
        )

        user = get_user_by_email("email@example.com")

        self.assertIsNotNone(user)
        self.assertEqual(user[0], user_id)
        self.assertEqual(user[1], "email@example.com")


    def test_get_user_by_username(self):
        user_id = create_user(
            email="username@example.com",
            username="usernameuser",
            password_hash="sample_hash"
        )

        user = get_user_by_username("usernameuser")

        self.assertIsNotNone(user)
        self.assertEqual(user[0], user_id)
        self.assertEqual(user[2], "usernameuser")

    def test_get_user_by_nonexistent_email(self):
        user = get_user_by_email("unknown@example.com")

        self.assertIsNone(user)

    def test_get_user_by_nonexistent_username(self):
        user = get_user_by_username("unknownuser")

        self.assertIsNone(user)

if __name__ == "__main__":
    unittest.main()