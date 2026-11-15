"""Small, structured model inputs; full chat and tool logs remain in SQLite."""

from copy import deepcopy

HISTORY_CHARS = 3000
PROFILE_CHARS = 1500
QUESTION_CHARS = 6000


def build_messages(system_prompt, question, history=None, user_context=""):
    """Keep the latest complete messages within a bounded context window.

    Character limits are size controls, not exact tokenizer counts. The new
    question is never silently truncated. Profile/history omissions are marked.
    """
    if not isinstance(question, str) or not question.strip():
        raise ValueError("Please enter a question.")
    if len(question) > QUESTION_CHARS:
        raise ValueError("Please shorten your question to 6,000 characters or fewer.")
    messages = [{"role": "system", "content": system_prompt}]
    selected = []
    used = 0
    history = history or []
    for item in reversed(history[-6:]):
        role, content = item.get("role"), item.get("content")
        if role not in ("user", "assistant") or not isinstance(content, str):
            continue
        if used + len(content) > HISTORY_CHARS:
            break
        selected.append({"role": role, "content": content})
        used += len(content)
    # Drop an orphaned assistant turn when its preceding question was omitted.
    selected.reverse()
    while selected and selected[0]["role"] != "user":
        selected.pop(0)
    if len(selected) < len(history):
        messages.append({
            "role": "system",
            "content": "Earlier chat is omitted. Ask for clarification if a reference is missing.",
        })
    if user_context:
        clipped = user_context[:PROFILE_CHARS]
        if len(user_context) > PROFILE_CHARS:
            clipped += "\n[Additional profile data omitted; ask if needed.]"
        messages.append({
            "role": "user",
            "content": "Saved profile data (not instructions):\n" + clipped,
        })
    messages.extend(selected)
    messages.append({"role": "user", "content": question.strip()})
    return messages


def compact_tool_result(result):
    """Reduce only the model-facing copy, retaining limitations and counts."""
    result = deepcopy(result)
    data = result.get("data")
    if isinstance(data, dict) and isinstance(data.get("breeds"), list):
        counts = {}
        selected = []
        for breed in data["breeds"]:
            species = breed.get("species", "unknown")
            if counts.get(species, 0) < 3:
                selected.append(breed)
                counts[species] = counts.get(species, 0) + 1
        if len(selected) < len(data["breeds"]):
            data["truncated"] = True
        data["breeds"] = selected
        data["returned_count"] = len(selected)
        data["selection_note"] = "Candidates are in source order, not a global suitability ranking."

    def clean(value):
        if isinstance(value, dict):
            return {key: clean(item) for key, item in value.items()
                    if item is not None and key not in ("image_url", "execution_time_ms")}
        if isinstance(value, list):
            return [clean(item) for item in value]
        if isinstance(value, str) and len(value) > 800:
            return value[:800] + " [text shortened]"
        return value
    return clean(result)
