import streamlit as st

from src.auth.registration_service import is_valid_email, is_valid_password, passwords_match, register_user

def validate_registration_fields():

    errors = {}

    email = st.session_state.registration_email.strip()
    username = st.session_state.registration_username.strip()
    password = st.session_state.registration_password
    confirm_password = st.session_state.registration_confirm_password
    age_confirmed = st.session_state.registration_age

    # Email validation
    if not email:
        errors["email"] = "Please enter your email."
    elif not is_valid_email(email):
        errors["email"] = "Enter a valid email address."

    # Password validation
    if not is_valid_password(password):
        errors["password"] = "At least 8 characters and include a number or symbol."

    # Confirm password
    if not passwords_match(password, confirm_password):
        errors["confirm_password"] = "Passwords don't match."

    # Age confirmation
    if not age_confirmed:
        errors["age"] = "You must be 18 or older to register."

    # Register user if validation passes
    if not errors:
        try:
            register_user(
                email=email,
                username=username or None,
                password=password,
                confirm_password=confirm_password,
                age_confirmed=age_confirmed
            )

            st.session_state.registration_success = True
            st.session_state.registration_errors = {}

        except ValueError as error:
            message = str(error)

            if "email" in message.lower():
                errors["email"] = message

            elif "username" in message.lower():
                errors["username"] = message

            else:
                errors["form"] = message

        except Exception:
            errors["form"] = "Something went wrong. Please try again."

    st.session_state.registration_errors = errors


def clear_registration_form():

    keys = [
        "registration_email",
        "registration_username",
        "registration_password",
        "registration_confirm_password",
        "registration_age",
    ]

    for key in keys:
        st.session_state.pop(key, None)

    st.session_state.registration_errors = {}


def cancel_registration():
    clear_registration_form()
    st.session_state.registration_cancelled = True


@st.dialog("🐾 Create your PetCare AI account")
def show_registration_dialog():

    if st.session_state.pop("registration_cancelled", False):
        st.rerun()
        
    if "registration_errors" not in st.session_state:
        st.session_state.registration_errors = {}

    if st.session_state.get("registration_success", False):
        clear_registration_form()

        st.session_state["registration_success"] = False
        st.session_state["open_login_dialog"] = True
        st.session_state["login_notice"] = "Account created successfully! 🐾 Please log in."
        
        st.rerun(scope="app")
        return

    errors = st.session_state.registration_errors

    with st.container(key="registration_card"):
        st.markdown("🐶 **Welcome!** Create an account to get started.")

        with st.form("registration_form"):

            st.text_input(
                "Email address",
                placeholder="you@example.com",
                key="registration_email"
            )

            if "email" in errors:
                st.error(errors["email"])

            st.text_input(
                "Username (optional)",
                placeholder="Choose a username",
                key="registration_username"
            )

            if "username" in errors:
                st.error(errors["username"])

            st.text_input(
                "Password",
                type="password",
                help=("At least 8 characters and include a number or symbol."),
                key="registration_password"
            )

            if "password" in errors:
                st.error(errors["password"])

            st.text_input(
                "Confirm password",
                type="password",
                key="registration_confirm_password"
            )

            if "confirm_password" in errors:
                st.error(errors["confirm_password"])

            st.checkbox(
                "I confirm that I am 18 years or older.",
                key="registration_age"
                )

            if "age" in errors:
                st.error(errors["age"])

            col1, col2 = st.columns([1.5, 1])

            with col1:
                st.form_submit_button(
                    "Create Account",
                    use_container_width=True,
                    on_click=validate_registration_fields
                )

            with col2:
                st.form_submit_button(
                    "Cancel",
                    use_container_width=True,
                    on_click=cancel_registration
                )

            if "form" in errors:
                st.error(errors["form"])

    with st.container(key="registration_login_link"):
        if st.button("Already have an account? Log in", type="tertiary"):
            st.session_state["open_login_dialog"] = True
            st.rerun(scope="app")
