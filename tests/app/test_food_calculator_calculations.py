import pytest

import app.components.calc_result as calc_result


@pytest.mark.parametrize(
    ("form_data", "expected_kcal", "expected_grams", "expected_cups", "expected_meal"),
    [
        ({"species": "dog", "weight_kg": 10, "age": "Adult", "activity": "Moderate"}, 630, 175, 1.8, 88),
        ({"species": "cat", "weight_kg": 4, "age": "Adult", "activity": "Moderate"}, 238, 60, 0.6, 30),
        ({"species": "dog", "weight_kg": 10, "age": "Puppy", "activity": "Low"}, 787, 219, 2.2, 110),
        ({"species": "cat", "weight_kg": 4, "age": "Kitten", "activity": "High"}, 594, 148, 1.5, 74),
        ({"species": "dog", "weight_kg": 20, "age": "Senior", "activity": "Low"}, 794, 221, 2.2, 110),
        ({"species": "cat", "weight_kg": 5, "age": "Senior", "activity": "Moderate"}, 257, 64, 0.6, 32),
    ],
)
def test_food_calculator_calculations_across_species_ages_weights_and_activity(
    monkeypatch,
    form_data,
    expected_kcal,
    expected_grams,
    expected_cups,
    expected_meal,
):
    rendered = []
    monkeypatch.setattr(calc_result.st, "markdown", lambda html, **kwargs: rendered.append(html))

    calc_result.render_recommendation_card(form_data)

    output = "\n".join(rendered)
    assert f"{expected_kcal}" in output
    assert f"{expected_grams} <span>g</span>" in output
    assert f"{expected_cups} <span>cups</span>" in output
    assert f"{expected_meal} <span>g</span>" in output


@pytest.mark.parametrize("weight", [None, 0, "", False])
def test_food_calculator_missing_or_empty_weight_shows_empty_result(monkeypatch, weight):
    rendered = []
    monkeypatch.setattr(calc_result.st, "markdown", lambda html, **kwargs: rendered.append(html))

    calc_result.render_recommendation_card({
        "species": "dog",
        "weight_kg": weight,
        "age": "Adult",
        "activity": "Moderate",
    })

    assert len(rendered) == 1
    assert "Pick a breed or enter your pet's weight" in rendered[0]


@pytest.mark.parametrize("weight", ["not-a-number", -2])
def test_food_calculator_rejects_invalid_numeric_weight(monkeypatch, weight):
    monkeypatch.setattr(calc_result.st, "markdown", lambda *args, **kwargs: None)

    with pytest.raises((ValueError, TypeError)):
        calc_result.render_recommendation_card({
            "species": "dog",
            "weight_kg": weight,
            "age": "Adult",
            "activity": "Moderate",
        })


@pytest.mark.parametrize(
    ("form_data", "expected_kcal"),
    [
        ({}, 112),
        ({"species": "unknown", "weight_kg": 1, "age": "Adult", "activity": "Unknown"}, 112),
        ({"species": "cat", "weight_kg": 1, "age": "Unknown", "activity": "Unknown"}, 84),
    ],
)
def test_food_calculator_uses_safe_defaults(monkeypatch, form_data, expected_kcal):
    rendered = []
    monkeypatch.setattr(calc_result.st, "markdown", lambda html, **kwargs: rendered.append(html))

    calc_result.render_recommendation_card(
        form_data if form_data else {"weight_kg": None}
    )

    if not form_data:
        assert "Pick a breed or enter your pet's weight" in "\n".join(rendered)
        return

    assert f"{expected_kcal}" in "\n".join(rendered)
