
"""Opt-in development logs. Never log prompts, profile text, or raw results."""

import json
import os
import re

_TRUE_VALUES = {"1", "true", "yes", "on"}

_EMPTY_PROFILE_CONTEXT = (
    "The user has no saved pet profiles or preferences."
)

_ALLOWED_ARGUMENTS = {
    "search_pets_mcp": {
        "species", "hypoallergenic", "apartment_friendly",
        "max_weight_kg", "max_shedding", "energy_level", "temperament"
    },
    "get_breed_info_mcp": {"species", "name"},
    "create_care_plan_tool": {"species", "breed_name"},
    "search_pet_care_resources_mcp": {
        "query", "species", "topic", "jurisdiction"
    },
    "search_pet_docs": {"query", "multi_document"},
}

# Detect likely sensitive information, not ordinary personal pronouns.
_PRIVATE_INPUT = re.compile(
    r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}|"
    r"(?:\+?\d[\d ()-]{7,}\d)|"
    r"\b(?:my\s+(?:name|address|phone|email|password)\s+is|"
    r"my\s+(?:address|phone|email|password)\b|"
    r"I\s+live\s+at|I\s+am\s+located\s+at|"
    r"call\s+me)\b|"
    r"\b(?:password|secret|api[_ -]?key|access[_ -]?token)"
    r"\s*(?:[:=]|\bis\b)\s*\S+",
    re.IGNORECASE,
)


def debug_logs_enabled():
    """Unset/unknown values are false in every environment."""
    return os.getenv("DEBUG_AGENT_LOGS", "false").strip().lower() in _TRUE_VALUES


def redact_text(value):
    """Redact configured secrets and common identifiers."""
    text = str(value)

    secrets = [
        secret
        for key, secret in os.environ.items()
        if secret
        and len(secret) >= 4
        and re.search(r"(?:KEY|TOKEN|SECRET|PASSWORD|CREDENTIAL)", key, re.I)
    ]

    for secret in sorted(secrets, key=len, reverse=True):
        text = text.replace(secret, "[redacted]")

    text = re.sub(r"\b(?:gsk_|sk-)[A-Za-z0-9_-]+", "[redacted]", text)

    text = re.sub(
        r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}",
        "[redacted email]",
        text,
    )

    text = re.sub(
        r"(?<!\w)\+?\d[\d ()-]{7,}\d(?!\w)",
        "[redacted number]",
        text,
    )

    text = re.sub(
        r"(?i)\b(password|secret|api[_ -]?key|access[_ -]?token)"
        r"\s*(?:[:=]|\bis\b)\s*\S+",
        r"\1=[redacted]",
        text,
    )

    return re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", text)


def safe_tool_name(name):
    """Only display names of registered, approved tools."""
    return name if name in _ALLOWED_ARGUMENTS else "[unregistered tool]"


def _format_arguments(name, arguments, private_context):
    """Format only approved, safe-to-log tool arguments."""

    if not isinstance(arguments, dict) or name not in _ALLOWED_ARGUMENTS:
        return "[omitted: unknown tool or invalid arguments]"

    safe = {}

    for key, value in arguments.items():
        if key not in _ALLOWED_ARGUMENTS[name]:
            continue

        # Search queries can contain personal information.
        if name == "search_pet_care_resources_mcp" and key == "query":
            safe[key] = "[omitted: search query]"
            continue

        if isinstance(value, str):
            value = (
                "[redacted: personal context]"
                if private_context and key != "species"
                else redact_text(value)
            )
        elif not isinstance(value, (int, float, bool, type(None))):
            value = "[omitted: non-scalar argument]"

        safe[key] = value

    return json.dumps(safe, ensure_ascii=False)


def print_debug_details(trace, *, question, history=None, user_context=""):
    """Print readable, privacy-conscious development logs."""

    if not debug_logs_enabled():
        return

    profile_text = user_context.strip()

    has_profile = (
        bool(profile_text)
        and profile_text != _EMPTY_PROFILE_CONTEXT
    )

    user_messages = [
        item.get("content", "")
        for item in (history or [])
        if isinstance(item, dict) and item.get("role") == "user"
    ]

    has_personal_input = any(
        _PRIVATE_INPUT.search(text)
        for text in [question, *user_messages]
        if isinstance(text, str)
    )

    private_context = has_profile or has_personal_input

    print("\n" + "=" * 60)
    print("PETCARE AI — AGENT DEBUG")
    print("=" * 60)

    calls_found = 0

    for turn in trace.get("turns", []):
        for call in turn.get("calls", []):
            calls_found += 1

            name = call.get("name")
            arguments = call.get("arguments")

            print(f"\n[TOOL CALL {calls_found}]")
            print(f"Name      : {safe_tool_name(name)}")
            print(
                f"Arguments : "
                f"{_format_arguments(name, arguments, private_context)}"
            )

    if calls_found == 0:
        print("\n[TOOL EXECUTION]")
        print("No tool calls.")

    print("\n[FINAL RESPONSE]")

    if private_context:
        reasons = []
        if has_profile:
            reasons.append("saved profile context is enabled")
        if has_personal_input:
            reasons.append("sensitive information detected")

        print(f"[omitted: {', '.join(reasons)}]")
    else:
        answer = redact_text(trace.get("answer") or "[none]")
        print(answer)

    print("\n" + "=" * 60 + "\n")
