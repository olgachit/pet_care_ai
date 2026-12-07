from pathlib import Path

from streamlit.testing.v1 import AppTest


PROJECT_ROOT = Path(__file__).resolve().parents[2]


def test_home_page_renders_offline():
    app = AppTest.from_file(str(PROJECT_ROOT / "app" / "Home.py"))
    app.run(timeout=20)

    assert not app.exception


def test_find_pet_page_defines_pet_management_ui():
    app = AppTest.from_string(
        f"""
import sys
sys.path.insert(0, r"{PROJECT_ROOT / 'app'}")
exec(compile(open(r"{PROJECT_ROOT / 'app' / 'pages' / 'find_your_pet.py'}", encoding="utf-8").read(), r"{PROJECT_ROOT / 'app' / 'pages' / 'find_your_pet.py'}", "exec"))
"""
    ).run(timeout=20)

    assert not app.exception
    assert any("Please log in to access this feature!" in item.value for item in app.warning)


def test_food_calculator_page_defines_calculation_ui():
    app = AppTest.from_string(
        f"""
import sys
sys.path.insert(0, r"{PROJECT_ROOT / 'app'}")
exec(compile(open(r"{PROJECT_ROOT / 'app' / 'pages' / 'food_calculator.py'}", encoding="utf-8").read(), r"{PROJECT_ROOT / 'app' / 'pages' / 'food_calculator.py'}", "exec"))
"""
    ).run(timeout=20)

    assert not app.exception
    assert any("How much should they eat?" in item.value for item in app.markdown)
