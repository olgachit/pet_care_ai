import sqlite3
import unittest
import tempfile
from pathlib import Path
from unittest.mock import patch

from src.database.schema import create_tables, migrate_conversations
from src.database.connection import get_connection

class TestDatabaseSchema(unittest.TestCase):

    def setUp(self):
        # Create a temporary database for each test
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp_dir.name) / "test_petcare.db"

        # Redirect database connections to the temporary database
        self.db_patcher = patch(
            "src.database.connection.DATABASE_PATH",
            self.db_path
        )
        self.db_patcher.start()

        # Create all database tables
        create_tables()
        migrate_conversations()

    def tearDown(self):
        self.db_patcher.stop()
        self.temp_dir.cleanup()

    def test_all_tables_exist(self):
        connection = get_connection()

        try:
            tables = connection.execute("""
                SELECT name
                FROM sqlite_master
                WHERE type = 'table'
                AND name NOT LIKE 'sqlite_%'
            """).fetchall()
        finally:
            connection.close()

        table_names = {row[0] for row in tables}

        expected_tables = {
            "users",
            "auth_sessions",
            "pets",
            "recommendation_profiles",
            "conversations",
            "messages",
            "tool_execution_logs"
        }

        self.assertTrue(expected_tables.issubset(table_names))

    
    def test_foreign_key_relationships(self):
        connection = get_connection()

        expected_relationships = {
            "auth_sessions": ("users", "user_id", "id"),
            "pets": ("users", "user_id", "id"),
            "recommendation_profiles": ("users", "user_id", "id"),
            "conversations": ("users", "user_id", "id"),
            "messages": ("conversations", "conversation_id", "id"),
            "tool_execution_logs": ("conversations", "conversation_id", "id")
        }

        try:
            for table, expected in expected_relationships.items():
                foreign_keys = connection.execute(
                    f"PRAGMA foreign_key_list({table})"
                ).fetchall()

                actual_relationships = {
                    (row[2], row[3], row[4])
                    for row in foreign_keys
                }

                self.assertIn(
                    expected,
                    actual_relationships,
                    f"Missing foreign key relationship in {table}"
                )

        finally:
            connection.close()

    def test_user_delete_cascades(self):
        connection = get_connection()

        try:
            # Create a test user
            cursor = connection.execute("""
                INSERT INTO users (email, password_hash)
                VALUES (?, ?)
            """, ("test@example.com", "fake-test-hash"))

            user_id = cursor.lastrowid

            # Create a pet
            connection.execute("""
                INSERT INTO pets (user_id, name, species)
                VALUES (?, ?, ?)
            """, (user_id, "Buddy", "dog"))

            # Create a recommendation profile
            connection.execute("""
                INSERT INTO recommendation_profiles (
                    user_id,
                    preferred_species,
                    home_type,
                    daily_care_time,
                    has_children,
                    has_other_pets,
                    experience_level
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                user_id, "dog", "small_house", "30_60",
                0, 0, "first_time"
            ))

            # Create a conversation
            cursor = connection.execute("""
                INSERT INTO conversations (user_id, session_id, title)
                VALUES (?, ?, ?)
            """, (user_id, "test-session", "Test chat"))

            conversation_id = cursor.lastrowid

            # Add a message
            connection.execute("""
                INSERT INTO messages (conversation_id, role, content)
                VALUES (?, ?, ?)
            """, (conversation_id, "user", "Hello"))

            # Add a tool execution log
            connection.execute("""
                INSERT INTO tool_execution_logs (
                    conversation_id, tool_name, status
                )
                VALUES (?, ?, ?)
            """, (conversation_id, "test_tool", "success"))

            connection.commit()

            # Delete the user
            connection.execute(
                "DELETE FROM users WHERE id = ?",
                (user_id,)
            )
            connection.commit()

            # Verify that all associated records were deleted
            for table in (
                "pets",
                "recommendation_profiles",
                "conversations",
                "messages",
                "tool_execution_logs"
            ):
                count = connection.execute(
                    f"SELECT COUNT(*) FROM {table}"
                ).fetchone()[0]

                self.assertEqual(
                    count, 0,
                    f"Records remain in {table} after deleting the user"
                )

        finally:
            connection.close()

    
    def test_duplicate_email_is_rejected(self):
        connection = get_connection()

        try:
            connection.execute("""
                INSERT INTO users (email, password_hash)
                VALUES (?, ?)
            """, ("test@example.com", "fake-hash-1"))

            # Attempt to insert the same email again
            with self.assertRaises(sqlite3.IntegrityError):
                connection.execute("""
                    INSERT INTO users (email, password_hash)
                    VALUES (?, ?)
                """, ("TEST@example.com", "fake-hash-2"))

        finally:
            connection.close()
    
    def test_duplicate_username_is_rejected(self):
        connection = get_connection()

        try:
            connection.execute("""
                INSERT INTO users (email, username, password_hash)
                VALUES (?, ?, ?)
            """, ("first@example.com", "sandip", "fake-hash"))

            with self.assertRaises(sqlite3.IntegrityError):
                connection.execute("""
                    INSERT INTO users (email, username, password_hash)
                    VALUES (?, ?, ?)
                """, ("second@example.com", "SANDIP", "another-hash"))

        finally:
            connection.close()

    
    def test_invalid_pet_species_is_rejected(self):
        connection = get_connection()

        try:
            # Create a valid user first
            cursor = connection.execute("""
                INSERT INTO users (email, password_hash)
                VALUES (?, ?)
            """, ("petowner@example.com", "fake-hash"))

            user_id = cursor.lastrowid

            # Attempt to create a pet with an invalid species
            with self.assertRaises(sqlite3.IntegrityError):
                connection.execute("""
                    INSERT INTO pets (user_id, name, species)
                    VALUES (?, ?, ?)
                """, (user_id, "Buddy", "rabbit"))

        finally:
            connection.close()

    
    def test_user_can_have_only_one_recommendation_profile(self):
        connection = get_connection()

        try:
            cursor = connection.execute("""
                INSERT INTO users (email, password_hash)
                VALUES (?, ?)
            """, ("profile@example.com", "fake-hash"))

            user_id = cursor.lastrowid

            profile_data = (
                user_id,
                "dog",
                "apartment",
                "30_60",
                0,
                0,
                "first_time"
            )

            # Insert the first profile
            connection.execute("""
                INSERT INTO recommendation_profiles (
                    user_id,
                    preferred_species,
                    home_type,
                    daily_care_time,
                    has_children,
                    has_other_pets,
                    experience_level
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, profile_data)

            # Attempt to insert another profile for the same user
            with self.assertRaises(sqlite3.IntegrityError):
                connection.execute("""
                    INSERT INTO recommendation_profiles (
                        user_id,
                        preferred_species,
                        home_type,
                        daily_care_time,
                        has_children,
                        has_other_pets,
                        experience_level
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, profile_data)

        finally:
            connection.close()

    
    def test_invalid_recommendation_values_are_rejected(self):
        connection = get_connection()

        try:
            cursor = connection.execute("""
                INSERT INTO users (email, password_hash)
                VALUES (?, ?)
            """, ("invalid-profile@example.com", "fake-hash"))

            user_id = cursor.lastrowid

            invalid_profiles = [
                ("bird", "house", "30_60", 0, 0, "first_time"),
                ("dog", "villa", "30_60", 0, 0, "first_time"),
                ("dog", "house", "two_hours", 0, 0, "first_time"),
                ("dog", "house", "30_60", 2, 0, "first_time"),
                ("dog", "house", "30_60", 0, 0, "beginner")
            ]

            for profile in invalid_profiles:
                with self.assertRaises(sqlite3.IntegrityError):
                    connection.execute("""
                        INSERT INTO recommendation_profiles (
                            user_id,
                            preferred_species,
                            home_type,
                            daily_care_time,
                            has_children,
                            has_other_pets,
                            experience_level
                        )
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                    """, (user_id, *profile))

        finally:
            connection.close()

    
    def test_foreign_key_integrity(self):
        connection = get_connection()

        try:
            violations = connection.execute(
                "PRAGMA foreign_key_check"
            ).fetchall()

            self.assertEqual(violations, [])

        finally:
            connection.close()

    
    def test_database_integrity(self):
        connection = get_connection()

        try:
            result = connection.execute(
                "PRAGMA integrity_check"
            ).fetchone()

            self.assertEqual(result[0], "ok")

        finally:
            connection.close()
