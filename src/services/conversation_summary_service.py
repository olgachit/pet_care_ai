"""Persistent conversation summarisation for PetCare AI."""

from src.database.database_service import (
    get_messages,
    get_conversation_summary_state,
    save_conversation_summary,
)

# Keep the three newest complete exchanges in full.
KEEP_RECENT_EXCHANGES = 3


def _normalise_messages(rows):
    """Convert database rows into consistent message dictionaries."""
    messages = []

    for row in rows:
        messages.append({
            "id": row[0],
            "role": row[1],
            "content": row[2],
        })

    return messages


def _group_exchanges(messages):
    """Group complete user-assistant exchanges."""
    exchanges = []
    current_exchange = None

    for message in messages:
        role = message["role"]

        if role == "user":
            current_exchange = [message]

        elif role == "assistant" and current_exchange is not None:
            current_exchange.append(message)
            exchanges.append(current_exchange)
            current_exchange = None

    return exchanges


def _format_transcript(exchanges):
    """Format exchanges for the summarisation model."""
    lines = []

    for exchange in exchanges:
        for message in exchange:
            role = message["role"].upper()
            content = message["content"]
            lines.append(f"{role}: {content}")

    return "\n".join(lines)


def update_conversation_summary(
    conversation_id,
    summarize_fn,
    keep_recent=KEEP_RECENT_EXCHANGES,
):
    """Summarise older exchanges and persist the updated summary.

    Args:
        conversation_id: Database conversation ID.
        summarize_fn: Callable accepting (existing_summary, transcript)
                      and returning an updated summary string.
        keep_recent: Number of newest complete exchanges to retain in full.

    Returns:
        Dictionary containing the current summary and update status.
    """

    if keep_recent < 1:
        raise ValueError("keep_recent must be at least 1.")

    existing_summary, last_summarized_id = (
        get_conversation_summary_state(conversation_id)
    )

    rows = get_messages(conversation_id)
    messages = _normalise_messages(rows)

    # Only consider messages that have not already been summarised.
    pending_messages = [
        message
        for message in messages
        if message["id"] > last_summarized_id
    ]

    exchanges = _group_exchanges(pending_messages)

    # Nothing to summarise until there are enough complete exchanges.
    if len(exchanges) <= keep_recent:
        return {
            "updated": False,
            "summary": existing_summary or "",
            "reason": "Not enough older exchanges to summarise.",
        }

    # Keep the newest exchanges in full.
    older_exchanges = exchanges[:-keep_recent]

    if not older_exchanges:
        return {
            "updated": False,
            "summary": existing_summary or "",
            "reason": "No older exchanges to summarise.",
        }

    transcript = _format_transcript(older_exchanges)

    # The callback performs the actual LLM summarisation.
    updated_summary = summarize_fn(
        existing_summary or "",
        transcript,
    )

    if not isinstance(updated_summary, str) or not updated_summary.strip():
        raise ValueError("The summarisation model returned an empty summary.")

    # Record the ID of the last message included in the summary.
    through_message_id = older_exchanges[-1][-1]["id"]

    saved = save_conversation_summary(
        conversation_id=conversation_id,
        summary=updated_summary.strip(),
        through_message_id=through_message_id,
    )

    if not saved:
        raise RuntimeError(
            f"Could not save summary for conversation {conversation_id}."
        )

    return {
        "updated": True,
        "summary": updated_summary.strip(),
        "through_message_id": through_message_id,
        "summarised_exchanges": len(older_exchanges),
    }
