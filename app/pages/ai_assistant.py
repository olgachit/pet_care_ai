import streamlit as st

from app.components.chat_component import show_chat

def show_ai_assistant():
    st.title("💬 AI Assistant")

    st.markdown(
        """
        Ask questions about pets, breeds, everyday care,
        and responsible pet ownership.
        """
    )

    st.divider()

    with st.container(key="chat_window"):
        show_chat()

show_ai_assistant()
