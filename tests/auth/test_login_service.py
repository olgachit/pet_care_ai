import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from src.auth.login_service import authenticate_user
from src.auth.registration_service import register_user
from src.database.schema import create_tables


class TestLoginService(unittest.TestCase):
    def setUp(self):
        temp_dir = TemporaryDirectory()
        self.addCleanup(temp_dir.cleanup)

        database_patch = patch(
            "src.database.connection.DATABASE_PATH",
            Path(temp_dir.name) / "login_test.db",
        )
        database_patch.start()
        self.addCleanup(database_patch.stop)

        create_tables()
        self.email = "login-test@example.com"
        self.password = "TestPass123!"
        self.user_id = register_user(
            email=self.email,
            username=None,
            password=self.password,
            confirm_password=self.password,
            age_confirmed=True,
        )

    def test_correct_credentials_return_user_id(self):
        self.assertEqual(
            authenticate_user(self.email, self.password),
            self.user_id,
        )

    def test_wrong_password_returns_none(self):
        self.assertIsNone(authenticate_user(self.email, "WrongPass123!"))

    def test_unknown_email_returns_none(self):
        self.assertIsNone(
            authenticate_user("unknown@example.com", self.password)
        )