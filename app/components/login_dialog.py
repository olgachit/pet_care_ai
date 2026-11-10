import streamlit as st

from src.auth.login_service import authenticate_user


@st.dialog("🐾 Log in to PetCare AI")
def show_login_dialog():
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
            st.session_state["user_id"] = user_id
            st.rerun()

    
    with st.container(key="login_registration_link"):
        if st.button("Don't have an account? Create one", type="tertiary"):
            st.session_state["open_registration_dialog"] = True
            st.rerun(scope="app")
        