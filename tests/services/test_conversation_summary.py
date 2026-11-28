from src.database.database_service import create_conversation, save_message, get_conversation_summary_state,
from src.services.conversation_summary_service import update_conversation_summary


def fake_summarize(existing_summary, transcript):
    """Simulate an LLM summary without making an API call."""
    return (
        existing_summary + "\n" + transcript
        if existing_summary
        else transcript
    )


def test_conversation_summary():
    conversation_id = create_conversation(
        session_id="summary-test",
        title="Summary service test",
    )

    # Create five complete exchanges.
    for i in range(1, 6):
        save_message(
            conversation_id, "user", f"User question {i}"
        )
        save_message(
            conversation_id, "assistant", f"Assistant answer {i}"
        )

    result = update_conversation_summary(
        conversation_id,
        summarize_fn=fake_summarize,
        keep_recent=3,
    )

    summary, through_id = get_conversation_summary_state(conversation_id)

    print("Updated:", result["updated"])
    print("Summarised exchanges:", result.get("summarised_exchanges"))
    print("Summary:\n", summary)
    print("Last summarised message ID:", through_id)

    assert result["updated"] is True
    assert result["summarised_exchanges"] == 2
    assert "User question 1" in summary
    assert "User question 2" in summary
    assert "User question 3" not in summary
    assert through_id > 0


if __name__ == "__main__":
    test_conversation_summary()
    print("\nTest passed!")