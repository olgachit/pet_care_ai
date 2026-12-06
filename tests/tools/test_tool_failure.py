import unittest
import tempfile
from pathlib import Path
from unittest.mock import patch
import asyncio
from langchain_core.tools import StructuredTool

from src.direct_agents.groq_agent import execute_api_calls
from src.database.schema import create_tables
from src.database.database_service import (
    create_conversation,
    get_tool_execution_logs
)


class TestToolFailure(unittest.TestCase):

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

    def test_missing_arguments_are_rejected_and_logged(self):
        # Create a conversation for this test
        conversation_id = create_conversation(
            session_id="test-tool-failure",
            title="Missing arguments test"
        )

        # Create a test tool with two required arguments
        def get_breed_info(species: str, name: str):
            return "Test breed information"

        test_tool = StructuredTool.from_function(
            func=get_breed_info,
            name="get_breed_info_mcp",
            description="Test breed information tool"
        )

        # Execute the registered tool without required arguments
        results = asyncio.run(
            execute_api_calls(
                parsed_calls=[
                    {
                        "name": "get_breed_info_mcp",
                        "arguments": {}
                    }
                ],
                tool_registry={
                    "get_breed_info_mcp": test_tool
                },
                conversation_id=conversation_id
            )
        )

        # Verify that the tool execution failed
        self.assertEqual(results[0]["status"], "tool_error")

        # Verify that the failure was saved
        logs = get_tool_execution_logs(conversation_id)

        self.assertEqual(len(logs), 1)
        self.assertEqual(logs[0][1], "get_breed_info_mcp")
        self.assertEqual(logs[0][4], "tool_error")

        # Verify that the validation error was recorded
        self.assertIsNotNone(logs[0][5])
        self.assertIn("species", logs[0][5])
        self.assertIn("name", logs[0][5])


if __name__ == "__main__":
    unittest.main()