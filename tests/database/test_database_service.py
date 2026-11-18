from src.database.database_service import (
    create_conversation,
    delete_conversation,
    delete_guest_conversation,
    get_messages,
    get_tool_execution_logs,
    get_user_conversation,
    get_user_conversations,
    rename_conversation,
    save_message,
    save_tool_execution,
    transfer_guest_conversation,
)
from src.database.user_service import create_user


def test_registered_conversation_messages_and_logs(temp_database):
    user_id = create_user("database1@example.com", "database1", "hash")
    conversation_id = create_conversation("s1", "Advice", user_id=user_id)

    save_message(conversation_id, "user", "What should I feed a puppy?")
    save_message(conversation_id, "assistant", "Use a complete puppy diet.")
    log_id = save_tool_execution(
        conversation_id,
        "search_pets_tool",
        arguments={"species": "dog"},
        result={"status": "ok"},
        status="success",
        execution_time_ms=25,
    )

    messages = get_messages(conversation_id)
    assert messages[0][1] == "user"
    assert messages[0][2] == "What should I feed a puppy?"
    assert get_user_conversation(conversation_id, user_id)[0] == conversation_id
    assert get_user_conversations(user_id)
    logs = get_tool_execution_logs(conversation_id)
    assert log_id > 0
    assert logs[0][1] == "search_pets_tool"
    assert logs[0][2] == {"species": "dog"}
    assert logs[0][3] == {"status": "ok"}


def test_rename_delete_and_owner_access(temp_database):
    user_id = create_user("database2@example.com", "database2", "hash")
    conversation_id = create_conversation("s2", "Original", user_id=user_id)

    assert rename_conversation(conversation_id, user_id, "Renamed")
    assert get_user_conversation(conversation_id, user_id)[1] == "Renamed"
    assert not rename_conversation(conversation_id, 999, "Wrong owner")
    assert not get_user_conversation(conversation_id, 999)
    assert delete_conversation(conversation_id, user_id)
    assert not get_user_conversation(conversation_id, user_id)


def test_guest_transfer_and_guest_delete(temp_database):
    conversation_id = create_conversation("guest-session", "Guest chat")
    user_id = create_user("database3@example.com", "database3", "hash")

    assert not delete_guest_conversation(conversation_id, "wrong-session")
    assert transfer_guest_conversation(conversation_id, "guest-session", user_id)
    assert get_user_conversation(conversation_id, user_id)
    assert delete_conversation(conversation_id, user_id)
