
import streamlit as st
from src.agents.groq_agent import run_groq_agent
from src.agents.groq_setup import GROQ_CLIENT, MODEL_ID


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

        # Prepare previous conversation as context
        conversation = "\n".join(
            f'{message["role"]}: {message["content"]}'
            for message in st.session_state.chat_history[:-1]
        )

        question = f"""
        Previous conversation:
        {conversation}

        New user question:
        {user_input}

        Respond naturally and use the available pet-care tools
        when necessary.
        """

        # Generate Qwen response
        with st.chat_message("assistant"):

            with st.spinner("🐾 Thinking..."):

                try:
                    result = run_groq_agent(
                        client=GROQ_CLIENT,
                        model_id=MODEL_ID,
                        question=question
                    )

                    answer = result.get(
                        "answer",
                        "Sorry, I couldn't generate a response."
                    )

                    st.markdown(answer)

                except Exception as e:

                    answer = (
                        "Sorry, something went wrong while "
                        f"generating a response: {e}"
                    )

                    st.error(answer)

        # Save assistant response
        st.session_state.chat_history.append(
            {
                "role": "assistant",
                "content": answer
            }
        )

        st.rerun()

# Display page
show_ai_assistant()
