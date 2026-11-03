import unittest
import tempfile
from pathlib import Path
from unittest.mock import patch

from src.database.schema import create_tables
from src.database.database_service import create_conversation
from src.database.connection import get_connection
from src.database.database_service import save_tool_execution

class TestDatabase(unittest.TestCase):

    def setUp(self):
        # Create a temporary folder for the test database
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp_dir.name) / "test_petcare.db"

        # Redirect database connections to the temporary database
        self.db_patcher = patch(
            "src.database.connection.DATABASE_PATH",
            self.db_path
        )
        self.db_patcher.start()

        # Create the database tables
        create_tables()

    def tearDown(self):
        # Restore the original database path
        self.db_patcher.stop()

        # Delete the temporary database
        self.temp_dir.cleanup()

    def test_create_conversation(self):
        # Create a new conversation
        conversation_id = create_conversation(
            session_id="test-session-001",
            title="Test conversation"
        )

        # Check that an ID was returned
        self.assertIsNotNone(conversation_id)

        # Check that the conversation exists in the database
        connection = get_connection()

        try:
            result = connection.execute(
                "SELECT session_id, title FROM conversations WHERE id = ?",
                (conversation_id,)
            ).fetchone()
        finally:
            connection.close()

        self.assertEqual(
            result,
            ("test-session-001", "Test conversation")
        )

    def test_save_user_message(self):
        # Create a conversation first
        conversation_id = create_conversation(
            session_id="test-session-002",
            title="Message persistence test"
        )

        # Save a user message
        from src.database.database_service import save_message

        message_id = save_message(
            conversation_id=conversation_id,
            role="user",
            content="What food is suitable for my dog?"
        )

        # Check that a message ID was returned
        self.assertIsNotNone(message_id)

        # Retrieve the saved message
        connection = get_connection()

        try:
            result = connection.execute(
                "SELECT role, content FROM messages WHERE id = ?",
                (message_id,)
            ).fetchone()
        finally:
            connection.close()

        # Verify the saved message
        self.assertEqual(
            result,
            ("user", "What food is suitable for my dog?")
        )

    def test_save_assistant_message(self):
        # Create a conversation first
        conversation_id = create_conversation(
            session_id="test-session-003",
            title="Assistant message test"
        )

        # Save an assistant message
        from src.database.database_service import save_message

        message_id = save_message(
            conversation_id=conversation_id,
            role="assistant",
            content="Here are some suitable food options for your dog."
        )

        # Check that a message ID was returned
        self.assertIsNotNone(message_id)

        # Retrieve the saved message
        connection = get_connection()

        try:
            result = connection.execute(
                "SELECT role, content FROM messages WHERE id = ?",
                (message_id,)
            ).fetchone()
        finally:
            connection.close()

        # Verify the saved message
        self.assertEqual(
            result,
            (
                "assistant",
                "Here are some suitable food options for your dog."
            )
        )

    def test_save_successful_tool_execution(self):
        # Create a conversation first
        conversation_id = create_conversation(
            session_id="test-session-004",
            title="Tool logging test"
        )

        # Example tool arguments and result
        arguments = {"species": "dog", "name": "Labrador Retriever"}
        result_data = {"breed": "Labrador Retriever", "temperament": "Friendly"}

        # Save the successful tool execution
        log_id = save_tool_execution(
            conversation_id=conversation_id,
            tool_name="get_breed_info_tool",
            arguments=arguments,
            result=result_data,
            status="success",
            execution_time_ms=250
        )

        # Check that a log ID was returned
        self.assertIsNotNone(log_id)

        # Retrieve the saved log
        from src.database.database_service import get_tool_execution_logs

        logs = get_tool_execution_logs(conversation_id)

        # Check the saved values
        self.assertEqual(len(logs), 1)
        self.assertEqual(logs[0][1], "get_breed_info_tool")
        self.assertEqual(logs[0][2], arguments)
        self.assertEqual(logs[0][3], result_data)
        self.assertEqual(logs[0][4], "success")
        self.assertEqual(logs[0][6], 250)

if __name__ == "__main__":
    unittest.main()