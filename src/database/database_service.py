import json
from src.database.connection import get_connection

def create_conversation(session_id, title=None, user_id=None):
    """Create a conversation and return its ID."""
    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            INSERT INTO conversations (session_id, title, user_id)
            VALUES (?, ?, ?)
            """,
            (session_id, title, user_id)
        )

        connection.commit()

        return cursor.lastrowid

    finally:
        connection.close()

def save_message(conversation_id, role, content):
    """Save a message in a conversation."""
    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            INSERT INTO messages (conversation_id, role, content)
            VALUES (?, ?, ?)
            """,
            (conversation_id, role, content)
        )

        # Update the conversation's last activity time
        connection.execute(
            """
            UPDATE conversations
            SET updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
            """,
            (conversation_id,)
        )

        connection.commit()

        return cursor.lastrowid

    finally:
        connection.close()

def get_messages(conversation_id):
    """Retrieve all messages from a conversation."""
    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            SELECT id, role, content, created_at
            FROM messages
            WHERE conversation_id = ?
            ORDER BY created_at ASC, id ASC
            """,
            (conversation_id,)
        )

        return cursor.fetchall()

    finally:
        connection.close()

def save_tool_execution(
        conversation_id,
        tool_name,
        arguments=None,
        result=None,
        status="success",
        error_message=None,
        execution_time_ms=None
):
    """Save a tool execution record."""
    connection = get_connection()

    try:
        # Convert Python dictionaries/lists into JSON strings
        arguments_json = (
            json.dumps(arguments) if arguments is not None else None
        )

        result_json = (
            json.dumps(result) if result is not None else None
        )

        cursor = connection.execute(
            """
            INSERT INTO tool_execution_logs (
            conversation_id,
            tool_name,
            arguments,
            result,
            status,
            error_message,
            execution_time_ms
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (conversation_id,
                tool_name,
                arguments_json,
                result_json,
                status,
                error_message,
                execution_time_ms
            )
        )

        # Update the conversation's last activity time
        connection.execute(
            """
            UPDATE conversations
            SET updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
            """,
            (conversation_id,)
        )

        connection.commit()

        return cursor.lastrowid

    finally:
        connection.close()

def get_tool_execution_logs(conversation_id):
    """Retrieve tool execution logs for a conversation."""
    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            SELECT id, tool_name, arguments, result, status, error_message, execution_time_ms, created_at
            FROM tool_execution_logs
            WHERE conversation_id = ?
            ORDER BY created_at ASC, id ASC
            """,
            (conversation_id,)
        )

        logs = cursor.fetchall()

        # Convert stored JSON strings back into Python objects
        formatted_logs = []

        for log in logs:
            log = list(log)

            log[2] = json.loads(log[2]) if log[2] else None
            log[3] = json.loads(log[3]) if log[3] else None

            formatted_logs.append(tuple(log))

        return formatted_logs

    finally:
        connection.close()