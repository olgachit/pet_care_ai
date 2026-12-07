import unittest
import tempfile
from pathlib import Path
from unittest.mock import patch
import asyncio

from src.direct_agents.groq_agent import execute_api_calls
from src.database.schema import create_tables
from src.database.database_service import (
    create_conversation,
    get_tool_execution_logs
)


class TestUnknownTool(unittest.TestCase):

    def setUp(self):
        # Create a temporary database
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp_dir.name) / "test_petcare.db"

        # Redirect database connections to the temporary database
        self.db_patcher = patch(
            "src.database.connection.DATABASE_PATH",
            self.db_path
        )
        self.db_patcher.start()

        # Create the required tables
        create_tables()

    def tearDown(self):
        # Restore the original database path
        self.db_patcher.stop()

        # Delete the temporary database
        self.temp_dir.cleanup()

    def test_unknown_tool_is_rejected_and_logged(self):
        # Create a conversation for this test
        conversation_id = create_conversation(
            session_id="test-unknown-tool",
            title="Unknown tool test"
        )

        # Attempt to execute a tool that does not exist
        results = asyncio.run(
            execute_api_calls(
                parsed_calls=[
                    {
                        "name": "nonexistent_test_tool",
                        "arguments": {}
                    }
                ],
                tool_registry={},
                conversation_id=conversation_id
            )
        )

        # Verify that the agent rejects the tool
        self.assertEqual(results[0]["status"], "unknown_tool")

        # Verify that the failure is saved in the temporary database
        logs = get_tool_execution_logs(conversation_id)

        self.assertEqual(len(logs), 1)
        self.assertEqual(logs[0][1], "nonexistent_test_tool")
        self.assertEqual(logs[0][4], "unknown_tool")


if __name__ == "__main__":
    unittest.main()