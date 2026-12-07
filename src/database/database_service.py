import json
from src.database.connection import managed_connection

def create_conversation(session_id, title=None, user_id=None):
    """Create a conversation and return its ID."""
    with managed_connection() as connection:
        cursor = connection.execute(
            """
            INSERT INTO conversations (session_id, title, user_id)
            VALUES (?, ?, ?)
            """,
            (session_id, title, user_id)
        )

        connection.commit()

        return cursor.lastrowid
    

def save_message(conversation_id, role, content):
    """Save a message in a conversation."""
    with managed_connection() as connection:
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


def get_messages(conversation_id):
    """Retrieve all messages from a conversation."""
    with managed_connection() as connection:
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
    with managed_connection() as connection:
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
            (
                conversation_id,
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


def get_tool_execution_logs(conversation_id):
    """Retrieve tool execution logs for a conversation."""
    with managed_connection() as connection:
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


def get_user_conversations(user_id):
    """Retrieve a user's conversations, newest activity first."""
    with managed_connection() as connection:
        cursor = connection.execute(
            """
            SELECT id, title, created_at, updated_at
            FROM conversations
            WHERE user_id = ?
            ORDER BY updated_at DESC, id DESC
            """,
            (user_id,)
        )

        return cursor.fetchall()


def get_user_conversation(conversation_id, user_id):
    """Retrieve a conversation only if it belongs to the user."""
    with managed_connection() as connection:
        cursor = connection.execute(
            """
            SELECT id, title, created_at, updated_at
            FROM conversations
            WHERE id = ? AND user_id = ?
            """,
            (conversation_id, user_id)
        )

        return cursor.fetchone()


def rename_conversation(conversation_id, user_id, new_title):
    """Rename a conversation belonging to the user."""
    with managed_connection() as connection:
        cursor = connection.execute(
            """
            UPDATE conversations
            SET title = ?
            WHERE id = ? AND user_id = ?
            """,
            (new_title, conversation_id, user_id)
        )

        connection.commit()

        return cursor.rowcount > 0


def delete_conversation(conversation_id, user_id):
    """Delete a conversation belonging to the user"""
    with managed_connection() as connection:
        cursor = connection.execute(
            """
            DELETE FROM conversations 
            WHERE id = ? AND user_id = ?
            """,
            (conversation_id, user_id)
        )

        connection.commit()

        return cursor.rowcount > 0


def delete_guest_conversation(conversation_id, session_id):
    """Delete a guest conversation belonging to the current session."""
    with managed_connection() as connection:
        cursor = connection.execute(
            """
            DELETE FROM conversations
            WHERE id = ? 
                AND session_id = ? 
                AND user_id IS NULL
            """,
            (conversation_id, session_id)
        )

        connection.commit()

        return cursor.rowcount > 0


def transfer_guest_conversation(conversation_id, session_id, user_id):
    """Transfer a guest conversation to a registered user."""
    with managed_connection() as connection:
        cursor = connection.execute(
            """
            UPDATE conversations
            SET user_id = ?
            WHERE id = ?
                AND session_id = ?
                AND user_id IS NULL
            """,
            (user_id, conversation_id, session_id)
        )

        connection.commit()

        return cursor.rowcount > 0


def get_conversation_summary(conversation_id):
    """Retrieve the persistent summary of a conversation."""
    with managed_connection() as connection:
        cursor = connection.execute(
            """
            SELECT summary
            FROM conversations
            WHERE id = ?
            """,
            (conversation_id,)
        )

        row = cursor.fetchone()
        return row[0] if row else None


def save_conversation_summary(conversation_id, summary, through_message_id=None):
    """Save the summary and record how far the summary covers."""
    with managed_connection() as connection:
        cursor = connection.execute(
            """
            UPDATE conversations
            SET summary = ?,
                summary_updated_at = CURRENT_TIMESTAMP,
                summary_through_message_id = COALESCE(?, summary_through_message_id)
            WHERE id = ?
            """,
            (summary, through_message_id, conversation_id)
        )

        connection.commit()
        return cursor.rowcount > 0

def get_conversation_summary_state(conversation_id):
    """Retrieve the summary and the last message included in it."""
    with managed_connection() as connection:
        row = connection.execute(
            """
            SELECT summary, summary_through_message_id
            FROM conversations
            WHERE id = ?
            """,
            (conversation_id,)
        ).fetchone()

        if row is None:
            return None, 0

        return row[0], row[1] or 0
    