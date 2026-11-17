import unittest
import tempfile
from pathlib import Path
from unittest.mock import patch

from src.auth.registration_service import (is_valid_email, is_valid_password, passwords_match, validate_registration, register_user)
from src.auth.password_utils import verify_password
from src.database.connection import get_connection
from src.database.schema import create_tables, migrate_conversations
from src.database.user_service import get_user_by_email

class TestRegistrationValidation(unittest.TestCase):

    def test_valid_email(self):
        self.assertTrue(is_valid_email("test@example.com"))

    def test_invalid_email(self):
        self.assertFalse(is_valid_email("invalid-email"))

    def test_valid_password_with_number(self):
        self.assertTrue(is_valid_password("petcare123"))

    def test_valid_password_with_special_character(self):
        self.assertTrue(is_valid_password("petcare!!"))

    def test_invalid_password_too_short(self):
        self.assertFalse(is_valid_password("pet1"))

    def test_invalid_password_without_number_or_special_character(self):
        self.assertFalse(is_valid_password("petcareai"))

    def test_matching_passwords(self):
        self.assertTrue(passwords_match("PetCare123!", "PetCare123!"))

    def test_non_matching_passwords(self):
        self.assertFalse(passwords_match("PetCare123!", "PetCare456!"))

    def test_valid_registration(self):
        validate_registration(
            "test@example.com",
            "testuser",
            "PetCare123!",
            "PetCare123!",
            True
        )

    def test_registration_without_username(self):
        validate_registration(
            "test@example.com",
            None,
            "PetCare123!",
            "PetCare123!",
            True
        )

    def test_registration_rejects_invalid_email(self):
        with self.assertRaisesRegex(ValueError, "valid email"):
            validate_registration(
                "invalid-email",
                None,
                "PetCare123!",
                "PetCare123!",
                True
            )

    def test_registration_rejects_unconfirmed_age(self):
        with self.assertRaisesRegex(ValueError, "18 or older"):
            validate_registration(
                "test@example.com",
                None,
                "PetCare123!",
                "PetCare123!",
                False
            )


class TestUserRegistration(unittest.TestCase):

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

    def register_test_user(
        self,
        email="test@example.com",
        username="testuser",
        password="PetCare123!",
        confirm_password="PetCare123!",
        age_confirmed=True
    ):
        return register_user(
            email,
            username,
            password,
            confirm_password,
            age_confirmed
        )

    def test_successful_registration(self):
        user_id = self.register_test_user()

        self.assertIsInstance(user_id, int)

        user = get_user_by_email("test@example.com")

        self.assertIsNotNone(user)
        self.assertEqual(user[1], "test@example.com")
        self.assertEqual(user[2], "testuser")

    def test_password_is_stored_as_hash(self):
        self.register_test_user()

        user = get_user_by_email("test@example.com")
        stored_hash = user[3]

        self.assertNotEqual(stored_hash, "PetCare123!")
        self.assertTrue(
            verify_password("PetCare123!", stored_hash)
        )

    def test_duplicate_email_is_rejected(self):
        self.register_test_user()

        with self.assertRaisesRegex(ValueError, "email"):
            self.register_test_user(
                username="anotheruser"
            )

    def test_duplicate_username_is_rejected(self):
        self.register_test_user()

        with self.assertRaisesRegex(ValueError, "username"):
            self.register_test_user(
                email="another@example.com"
            )

    def test_invalid_email_is_rejected(self):
        with self.assertRaises(ValueError):
            self.register_test_user(email="invalid-email")

    def test_weak_password_is_rejected(self):
        with self.assertRaises(ValueError):
            self.register_test_user(
                password="petcare",
                confirm_password="petcare"
            )

    def test_password_mismatch_is_rejected(self):
        with self.assertRaises(ValueError):
            self.register_test_user(
                confirm_password="Different123!"
            )

    def test_age_confirmation_is_required(self):
        with self.assertRaises(ValueError):
            self.register_test_user(age_confirmed=False)

    def test_registration_without_username(self):
        user_id = self.register_test_user(username="")

        user = get_user_by_email("test@example.com")

        self.assertIsInstance(user_id, int)
        self.assertIsNone(user[2])

    def test_email_is_normalized(self):
        self.register_test_user(email="  TEST@example.com  ")

        user = get_user_by_email("test@example.com")

        self.assertIsNotNone(user)
        self.assertEqual(user[1], "TEST@example.com")


if __name__ == "__main__":
    unittest.main()
