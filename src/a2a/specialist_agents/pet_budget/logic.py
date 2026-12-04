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

        if not isinstance(currency, str) or len(currency) != 3 or not currency.isalpha():
            raise ValueError("currency must be a 3-letter currency code, such as EUR, USD, or JPY.")

        currency = currency.upper()

        allowed_arguments = {
            "monthly_food",
            "monthly_supplies",
            "monthly_insurance",
            "annual_vet",
            "annual_grooming",
            "annual_other",
        }

        unknown = set(arguments) - allowed_arguments - {"currency"}
        if unknown:
            raise ValueError(f"Unsupported budget fields: {sorted(unknown)}")

        costs = {}
        for field in allowed_arguments:
            value = arguments.get(field, 0)

            if isinstance(value, bool) or not isinstance(value, (int, float)):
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
        return json.dumps({"error": str(error)}, ensure_ascii=False)