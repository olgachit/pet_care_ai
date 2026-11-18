from streamlit.testing.v1 import AppTest


def test_login_dialog_rejects_invalid_credentials():
    app = AppTest.from_string(
        """
import app.components.login_dialog as login

login.authenticate_user = lambda email, password: None
class CookieManager:
    def set(self, *args, **kwargs):
        pass
login.show_login_dialog(CookieManager())
"""
    ).run(timeout=20)

    assert not app.exception
    assert any("Welcome back" in item.value for item in app.markdown)
    app.text_input[0].set_value("wrong@example.com")
    app.text_input[1].set_value("Wrong123!")
    app.button[0].click().run()

    assert any("Invalid email or password." in item.value for item in app.error)
    assert "user_id" not in app.session_state


def test_login_dialog_success_updates_session_and_transfers_guest():
    app = AppTest.from_string(
        """
import streamlit as st
import app.components.login_dialog as login

login.authenticate_user = lambda email, password: 12
login.transfer_guest_conversation = lambda conversation_id, session_id, user_id: True
login.create_auth_session = lambda user_id: ("test-token", None)
from types import SimpleNamespace
login.st.context = SimpleNamespace(url="http://localhost")

st.session_state["conversation_id"] = 7
st.session_state["session_id"] = "guest-session"

class CookieManager:
    def set(self, *args, **kwargs):
        st.session_state["cookie_was_set"] = True

login.show_login_dialog(CookieManager())
"""
    ).run(timeout=20)

    assert not app.exception
    app.text_input[0].set_value("member@example.com")
    app.text_input[1].set_value("PetCare123!")
    app.button[0].click().run()

    assert app.session_state["user_id"] == 12
    assert app.session_state["auth_cookie_write_pending"]
    assert app.session_state["cookie_was_set"]


def test_registration_validation_rejects_invalid_fields():
    app = AppTest.from_string(
        """
import app.components.registration_dialog as registration

registration.register_user = lambda **kwargs: (_ for _ in ()).throw(
    AssertionError("Valid form should not call register_user")
)
registration.show_registration_dialog()
"""
    ).run(timeout=20)

    assert not app.exception
    app.text_input(key="registration_email").set_value("invalid-email")
    app.text_input(key="registration_username").set_value("tester")
    app.text_input(key="registration_password").set_value("short")
    app.text_input(key="registration_confirm_password").set_value("different")
    app.checkbox(key="registration_age").set_value(False)
    app.button[0].click().run()

    error_text = " ".join(item.value for item in app.error)
    assert "valid email" in error_text.lower()
    assert "at least 8 characters" in error_text.lower()
    assert "passwords don't match" in error_text.lower()
    assert "18 or older" in error_text.lower()


def test_registration_submission_is_successful_and_opens_login():
    app = AppTest.from_string(
        """
import streamlit as st
import app.components.registration_dialog as registration

def fake_register_user(**kwargs):
    st.session_state["registration_submitted"] = kwargs

registration.register_user = fake_register_user
registration.show_registration_dialog()
"""
    ).run(timeout=20)

    assert not app.exception
    app.text_input(key="registration_email").set_value("new@example.com")
    app.text_input(key="registration_username").set_value("newuser")
    app.text_input(key="registration_password").set_value("PetCare123!")
    app.text_input(key="registration_confirm_password").set_value("PetCare123!")
    app.checkbox(key="registration_age").set_value(True)
    app.button[0].click().run()

    assert app.session_state["registration_submitted"]["email"] == "new@example.com"
    assert app.session_state["registration_submitted"]["username"] == "newuser"
    assert app.session_state["open_login_dialog"]
    assert "Please log in" in app.session_state["login_notice"]


def test_registration_duplicate_email_is_shown():
    app = AppTest.from_string(
        """
import app.components.registration_dialog as registration

def reject_duplicate(**kwargs):
    raise ValueError("This email is already registered.")

registration.register_user = reject_duplicate
registration.show_registration_dialog()
"""
    ).run(timeout=20)

    app.text_input(key="registration_email").set_value("used@example.com")
    app.text_input(key="registration_username").set_value("")
    app.text_input(key="registration_password").set_value("PetCare123!")
    app.text_input(key="registration_confirm_password").set_value("PetCare123!")
    app.checkbox(key="registration_age").set_value(True)
    app.button[0].click().run()

    assert any(
        "already registered" in item.value.lower()
        for item in app.error
    )
