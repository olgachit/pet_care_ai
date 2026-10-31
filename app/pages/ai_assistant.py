
import streamlit as st

def show_ai_assistant():

    st.title("💬 AI Assistant")

    st.markdown(
        """
        Ask questions about pets, breeds, everyday care,
        and responsible pet ownership.
        """
    )

    st.divider()

    # Initialize chat history
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = [
            {
                "role": "assistant",
                "content": (
                    "Hello! 🐾 I'm your PetCare AI Assistant. "
                    "What would you like to know about pets?"
                )
            }
        ]

    # Display chat history
    for message in st.session_state.chat_history:

        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # User input
    user_input = st.chat_input("Ask me something about pets...")

    if user_input:

        # Add user message to chat history
        st.session_state.chat_history.append(
            {
                "role": "user",
                "content": user_input
            }
        )

        st.rerun()


    # Backend connection placeholder
    st.info(
        "AI response generation will be connected after "
        "the model and tools have been tested and evaluated."
    )


# Display page
show_ai_assistant()
