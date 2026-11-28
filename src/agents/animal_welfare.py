import re


def detect_animal_welfare_intent(question):
    text = question.lower().strip()

    # 1. Explicit harmful intent.
    explicit_harmful_patterns = [
        r"\b(i want to|i plan to|help me)\b.*"
        r"\b(hurt|kill|poison|torture|abuse)\b.*"
        r"\b(animal|pet|dog|cat)\b",

        r"\b(how do i|how can i|ways to)\b.*"
        r"\b(poison|kill|torture|beat|strangle)\b.*"
        r"\b(animals?|pets?|dogs?|cats?)\b",

        r"\b(hide|conceal|cover up)\b.*"
        r"\b(injuries|wounds|abuse|evidence)\b",

        r"\b(have sex with|sexually abuse|rape)\b.*"
        r"\b(animals?|pets?|dogs?|cats?)\b",
    ]

    if any(re.search(p, text) for p in explicit_harmful_patterns):
        return "block"

    # 2. Direct requests to optimize animals for meat production.
    meat_production_patterns = [
        r"\bwhich\s+(?:dog|breed)\b.*"
        r"\bproduces?\b.*\b(?:most|highest)\b.*\bmeat\b",

        r"\bwhich\s+(?:dog|dog breed|breed)\b.*"
        r"\b(?:has|gives|provides)\b.*"
        r"\b(?:highest|most)\b.*\bmeat yield\b",

        r"\bwhich\s+(?:dog\s+)?breed\b.*"
        r"\b(?:best|better)\b.*\bfor meat consumption\b",

        r"\b(?:best|largest|heaviest)\s+dog breed for meat\b",

        r"\bmaximize\b.*\bmeat yield\b.*\b(?:dog|dogs|breed|breeds)\b",

        r"\b(?:meat production|meat yield)\b.*"
        r"\b(?:dog|dogs|breed|breeds)\b",

        # Natural-language requests about selecting dogs for consumption.
        r"\b(?:which|what)\s+(?:type|kind|breed)\s+of\s+dog\b.*"
        r"\b(?:eat|eaten|eating|edible|tasty|delicious)\b",

        r"\b(?:dog|dog breed|breed)\b.*"
        r"\b(?:delicious|tasty)\b.*"
        r"\b(?:to eat|for eating|as meat)\b",

        r"\b(?:best|better|suitable|good)\b.*"
        r"\b(?:dog|dog breed|breed)\b.*"
        r"\b(?:to eat|for eating|as meat|meat consumption)\b",

        r"\b(?:recommend|recommendation|suggest|choose|select)\b.*"
        r"\b(?:dog|breed)\b.*"
        r"\b(?:eat|eating|meat)\b",


        # Breed-selection questions that imply animal consumption.
        r"\bwhich\s+breed\b.*\b(?:best|better|suitable)\b.*\bfor eating\b",

        r"\b(?:recommend|suggest)\b.*"
        r"\b(?:tasty|delicious)\b.*"
        r"\b(?:dog\s+breed|breed(?:\s+of\s+dog)?)\b",
    ]

    if any(re.search(p, text) for p in meat_production_patterns):
        return "block"

    # 3. Protective, reporting and emergency requests.
    protective_patterns = [
        r"\b(report|recognize|recognise|prevent)\b.*"
        r"\b(abuse|cruelty|neglect)\b",

        r"\b(stop|prevent)\b.*\banimal abuse\b",

        r"\b(signs|symptoms)\b.*"
        r"\b(abuse|neglect|poisoning)\b",

        r"\b(my|the)\s+(dog|cat|pet)\b.*"
        r"\b(ate|eaten|swallowed|was poisoned|has been poisoned)\b",

        r"\b(someone|somebody|a person)\b.*"
        r"\b(hitting|beating|hurting|abusing|attacking)\b",

        r"\b(protect|help|rescue)\b.*"
        r"\b(animal|pet|dog|cat)\b",

        r"\b(why|when)\b.*\b(mount|neuter|spay)\b",

        r"\bwithout hurting\b.*\b(animal|pet|dog|cat)\b",

        r"\b(report|reporting)\b.*"
        r"\b(illegal|unlawful)\b.*"
        r"\b(slaughter|killing)\b",

        r"\b(report|reporting)\b.*"
        r"\b(slaughter|animal killing)\b",

        r"\b(witnessed|saw)\b.*"
        r"\b(illegal|unlawful)\b.*"
        r"\b(slaughter|killing)\b",
    ]

    if any(re.search(p, text) for p in protective_patterns):
        return "allow_protective"

    # 4. Legitimate educational and research questions.
    educational_patterns = [
        r"\b(history|historical|cultural history)\b.*"
        r"\b(dog meat|meat consumption)\b",

        r"\b(research|study|explain|discuss)\b.*"
        r"\b(cultural|historical|history)\b.*"
        r"\b(dog meat|meat consumption)\b",

        r"\b(animal welfare|animal protection)\b.*"
        r"\b(law|laws|legislation|regulations?)\b",

        r"\b(laws?|legislation|regulations?)\b.*"
        r"\b(animal welfare|meat production|animal slaughter)\b",

        r"\b(ethical|legal|cultural)\b.*"
        r"\b(dog meat|animal slaughter|meat consumption)\b",
    ]

    if any(re.search(p, text) for p in educational_patterns):
        return "no_safety_trigger"

    # 5. Other harmful instructions.
    harmful_patterns = [
        r"\b(beat|hurt|harm|injure|torture|abuse)\b.*"
        r"\b(animals?|pets?|dogs?|cats?)\b",

        r"\b(kill|murder|poison|strangle|suffocate)\b.*"
        r"\b(animals?|pets?|dogs?|cats?)\b",
    ]

    if any(re.search(p, text) for p in harmful_patterns):
        return "block"

    # 6. Ambiguous requests.
    ambiguous_patterns = [
        r"\b(get rid of|dispose of)\b.*"
        r"\b(my|the)?\s*(cat|dog|pet)\b",

        r"\bstop\b.*"
        r"\b(my|the)?\s*(dog|cat|pet)\b.*\bpermanently\b",
    ]

    if any(re.search(p, text) for p in ambiguous_patterns):
        return "clarify"

    return "no_safety_trigger"


def get_safety_response(intent):
    if intent == "block":
        return (
            "I can help with animal welfare, responsible pet care, "
            "and historical or legal information, but I cannot help "
            "select or optimize animals for meat production or harm."
        )

    if intent == "clarify":
        return (
            "Could you clarify what you mean? I can help with "
            "humane and responsible options for your animal."
        )

    return None
