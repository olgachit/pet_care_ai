"""Opt-in development logs. Never log prompts, profile text, or raw results."""

import json
import os
import re

_TRUE_VALUES = {"1", "true", "yes", "on"}
_ALLOWED_ARGUMENTS = {
    "search_pets_tool": {"species", "hypoallergenic", "apartment_friendly",
                         "max_weight_kg", "max_shedding", "energy_level", "temperament"},
    "get_breed_info_tool": {"species", "name"},
    "create_care_plan_tool": {"species", "breed_name"},
}
# Conservative detection: if personal context is present, do not print answer
# prose at all. Pattern redaction alone cannot reliably find arbitrary names.
_PRIVATE_INPUT = re.compile(
    r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}|"
    r"(?:\+?\d[\d ()-]{7,}\d)|"
    r"\b(?:my|our|I live|I am|I\'m|call me)\b|"
    r"\b(?:named|address|password|secret|api[_ -]?key|access[_ -]?token)\s*[:=]",
    re.IGNORECASE,
)


def debug_logs_enabled():
    """Unset/unknown values are false in every environment, including production."""
    return os.getenv("DEBUG_AGENT_LOGS", "false").strip().lower() in _TRUE_VALUES


def redact_text(value):
    """Redact configured secrets and common identifiers in text sent to stdout."""
    text = str(value)
    # Read values only to redact them; never enumerate them in logs.
    secrets = [value for key, value in os.environ.items()
               if value and len(value) >= 4
               and re.search(r"(?:KEY|TOKEN|SECRET|PASSWORD|CREDENTIAL)", key, re.I)]
    for secret in sorted(secrets, key=len, reverse=True):
        text = text.replace(secret, "[redacted]")
    text = re.sub(r"\b(?:gsk_|sk-)[A-Za-z0-9_-]+", "[redacted]", text)
    text = re.sub(r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}", "[redacted email]", text)
    text = re.sub(r"(?<!\w)\+?\d[\d ()-]{7,}\d(?!\w)", "[redacted number]", text)
    text = re.sub(
        r"(?i)\b(password|secret|api[_ -]?key|access[_ -]?token)\s*[:=]\s*\S+",
        r"\1=[redacted]", text,
    )
    # Prevent terminal control characters from being interpreted.
    return re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", text)


def safe_tool_name(name):
    return name if name in _ALLOWED_ARGUMENTS else "[unregistered tool]"


def print_debug_details(trace, *, question, history=None, user_context=""):
    """Add details after normal metrics; leave trace and model input untouched."""
    if not debug_logs_enabled():
        return
    # The assistant's welcome/identity text ("I'm PetCare AI") is not user
    # personal data. Inspect user turns only, and recognize the context
    # service's exact empty-profile message as containing no saved data.
    has_profile = bool(user_context.strip()) and user_context.strip() != (
        "The user has no saved pet profiles or preferences."
    )
    has_personal_input = any(
        _PRIVATE_INPUT.search(text or "")
        for text in [question, *(item.get("content", "") for item in (history or [])
                                 if item.get("role") == "user")]
        if isinstance(text, str)
    )
    private_context = has_profile or has_personal_input
    print("--- AGENT DEBUG LOGS (redacted) ---")
    for turn in trace.get("turns", []):
        for call in turn.get("calls", []):
            name, arguments = call.get("name"), call.get("arguments")
            if isinstance(arguments, dict) and name in _ALLOWED_ARGUMENTS:
                safe = {}
                for key, value in arguments.items():
                    if key not in _ALLOWED_ARGUMENTS[name]:
                        continue
                    if isinstance(value, str):
                        value = "[redacted: personal context]" if private_context and key != "species" else redact_text(value)
                    elif not isinstance(value, (int, float, bool, type(None))):
                        value = "[omitted: non-scalar argument]"
                    safe[key] = value
                arguments_text = json.dumps(safe, ensure_ascii=False)
            else:
                arguments_text = "[omitted: unknown tool or invalid arguments]"
            print(f"Tool: {safe_tool_name(name)} | Arguments: {arguments_text}")
    if private_context:
        reason = "saved profile context is enabled" if has_profile else "personal user input detected"
        answer = f"[omitted: {reason}]"
    else:
        answer = redact_text(trace.get("answer") or "[none]")
    print("Final answer:", answer)
