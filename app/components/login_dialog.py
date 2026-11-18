import streamlit as st

from src.auth.login_service import authenticate_user
from src.auth.session_service import (
    AUTH_COOKIE_NAME,
    create_auth_session,
)
from src.database.database_service import transfer_guest_conversation


@st.dialog("🐾 Log in to PetCare AI")
def show_login_dialog(cookie_manager):
    st.markdown("🐶 **Welcome back!** Log in to your account.")

    if st.session_state.get("login_notice"):
        st.success(st.session_state.pop("login_notice"))

    with st.form("login_form", clear_on_submit=False):
        email = st.text_input("Email address", placeholder="you@example.com")
        password = st.text_input("Password", type="password")

        login_column, cancel_column = st.columns([1.5, 1])
        with login_column:
            submitted = st.form_submit_button("Log In", use_container_width=True)
        with cancel_column:
            cancelled = st.form_submit_button("Cancel", use_container_width=True)

    if cancelled:
        st.rerun()

    if submitted:
        user_id = authenticate_user(email, password)

        if user_id is None:
            st.error("Invalid email or password.")
        else:
            conversation_id = st.session_state.get("conversation_id")
            session_id = st.session_state.get("session_id")

            # Transfer the current guest conversation if one exists
            if conversation_id is not None and session_id is not None:
                transferred = transfer_guest_conversation(conversation_id, session_id, user_id)

                if not transferred:
                    st.error(
                        "We couldn't transfer your guest conversation. "
                        "Please try again."
                    )
                    st.stop()

            # Complete login after the conversation transfer
            token, expires_at = create_auth_session(user_id)
            cookie_manager.set(
                AUTH_COOKIE_NAME,
                token,
                key=f"set_auth_{token[:8]}",
                expires_at=expires_at,
                path="/",
                secure=st.context.url.startswith("https://"),
                same_site="lax",
            )
            st.session_state["user_id"] = user_id
            st.session_state["auth_cookie_write_pending"] = True

    if (
        st.session_state.get("auth_cookie_write_pending")
        and not submitted
    ):
        st.session_state.pop("auth_cookie_write_pending", None)
        st.rerun(scope="app")

    
    with st.container(key="login_registration_link"):
        if st.button("Don't have an account? Create one", type="tertiary"):
            st.session_state["open_registration_dialog"] = True
            st.rerun(scope="app")
        