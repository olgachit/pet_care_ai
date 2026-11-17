import streamlit as st

from app.components.chat_component import show_chat, start_new_chat

def show_ai_assistant():

    st.markdown("""
            <div class="page-heading">
                <div class="page-heading-label">AI ASSISTANT</div>
                <h1>Ask about your pet</h1>
            </div>
        """, unsafe_allow_html=True)

    button_col = st.columns([5, 1])[1]

    with button_col:
        st.button(
            ":material/add: New Chat",
            key="new_chat_button",
            on_click=start_new_chat
        )

    st.divider()

    with st.container(key="chat_window"):
        show_chat()

show_ai_assistant()
