import unittest

from src.auth.password_utils import hash_password, verify_password

class TestPasswordUtils(unittest.TestCase):

    def test_password_is_hashed(self):
        password = "PetCare123!"

        password_hash = hash_password(password)

        self.assertNotEqual(password, password_hash)

    def test_correct_password_is_verified(self):
        password = "PetCare123!"

        password_hash = hash_password(password)

        self.assertTrue(verify_password(password, password_hash))

    def test_incorrect_password_is_rejected(self):
        password = "PetCare123!"

        password_hash = hash_password(password)

        self.assertFalse(verify_password("WrongPassword123!", password_hash))


if __name__ == "__main__":
    unittest.main()