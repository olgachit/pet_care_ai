"""Deterministic logic for the Pet Budget A2A specialist."""

import json


def pet_budget_logic(query: str) -> str:
    """Calculate monthly and annual pet costs from supplied amounts."""

    try:
        request = json.loads(query)

        if not isinstance(request, dict):
            raise ValueError("Request must be a JSON object.")

        if request.get("action") != "calculate_budget":
            raise ValueError("Unsupported action.")

        arguments = request.get("arguments", {})

        if not isinstance(arguments, dict):
            raise ValueError("Arguments must be a JSON object.")

        currency = arguments.get("currency", "EUR")

        if (
            not isinstance(currency, str)
            or len(currency) != 3
            or not currency.isalpha()
        ):
            raise ValueError("currency must be a 3-letter currency code.")

        currency = currency.upper()

        fields = (
            "monthly_food",
            "monthly_supplies",
            "monthly_insurance",
            "annual_vet",
            "annual_grooming",
            "annual_other",
        )

        unknown = set(arguments) - set(fields) - {"currency"}

        if unknown:
            raise ValueError(f"Unsupported budget fields: {sorted(unknown)}")

        missing = [
            field for field in fields
            if field not in arguments or arguments[field] is None
        ]

        if missing:
            return json.dumps(
                {
                    "status": "needs_input",
                    "currency": currency,
                    "missing_fields": missing,
                    "message": (
                        "Actual cost figures are required. "
                        "Do not treat missing costs as zero."
                    ),
                },
                ensure_ascii=False,
            )

        costs = {}

        for field in fields:
            value = arguments[field]

            if isinstance(value, bool) or not isinstance(
                value, (int, float)
            ):
                raise ValueError(f"{field} must be a number.")

            if value < 0:
                raise ValueError(f"{field} cannot be negative.")

            costs[field] = value

        monthly_total = (
            costs["monthly_food"]
            + costs["monthly_supplies"]
            + costs["monthly_insurance"]
            + (
                costs["annual_vet"]
                + costs["annual_grooming"]
                + costs["annual_other"]
            ) / 12
        )

        result = {
            "status": "success",
            "currency": currency,
            "monthly_total": round(monthly_total, 2),
            "annual_total": round(monthly_total * 12, 2),
            "monthly_costs": {
                "food": costs["monthly_food"],
                "supplies": costs["monthly_supplies"],
                "insurance": costs["monthly_insurance"],
                "annual_costs_divided_by_12": round(
                    (
                        costs["annual_vet"]
                        + costs["annual_grooming"]
                        + costs["annual_other"]
                    ) / 12,
                    2,
                ),
            },
        }

        return json.dumps(result, ensure_ascii=False)

    except Exception as error:
        return json.dumps(
            {"error": str(error)},
            ensure_ascii=False,
        )
