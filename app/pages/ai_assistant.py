import streamlit as st

from app.components.chat_component import show_chat

def show_ai_assistant():
    st.markdown("""
            <div class="page-heading">
                <div class="page-heading-label">AI ASSISTANT</div>
                <h1>Ask about your pet</h1>
                <p>
                    Breeds, routines, behaviour, settling in - answers use your saved profiles where they help.
                </p>
            </div>
        """, unsafe_allow_html=True)

    st.divider()

    with st.container(key="chat_window"):
        show_chat()

show_ai_assistant()
