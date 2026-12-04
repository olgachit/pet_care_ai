import json

from src.a2a.specialist_agents.pet_budget.logic import pet_budget_logic

def test_calculate_budget_in_usd():
    result = json.loads(
        pet_budget_logic(json.dumps({
            "action": "calculate_budget",
            "arguments": {
                "currency": "USD",
                "monthly_food": 60,
                "annual_vet": 240,
            },
        }))
    )

    assert result["status"] == "success"
    assert result["currency"] == "USD"
    assert result["monthly_total"] == 80.0
    assert result["annual_total"] == 960.0


def test_reject_negative_cost():
    result = json.loads(
        pet_budget_logic(json.dumps({
            "action": "calculate_budget",
            "arguments": {"monthly_food": -10},
        }))
    )

    assert "error" in result