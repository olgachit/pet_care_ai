import streamlit as st
import uuid

from src.agents.groq_agent import run_groq_agent
from src.agents.groq_setup import GROQ_CLIENT, MODEL_ID
from src.database.database_service import create_conversation, save_message
from src.services.user_context_service import get_user_context, format_user_context

def apply_chat_styles():
    st.markdown(
        """
        <style>
        /* Assistant messages: left aligned */
        .stChatMessage:has(
            [data-testid="stChatMessageAvatarAssistant"]
        ) {
            display: flex;
            flex-direction: row;
            justify-content: flex-start;
            width: 100%;
        }

        /* User messages: right aligned */
        .stChatMessage:has(
            [data-testid="stChatMessageAvatarUser"]
        ) {
            display: flex;
            flex-direction: row-reverse;
            justify-content: flex-start;
            width: 100%;
        }

        /* Message content sizing */
        .stChatMessage [data-testid="stChatMessageContent"] {
            flex: 0 1 auto;
            width: fit-content;
            max-width: 80%;
            margin: 0;
            border-radius: 16px;
        }
        </style>
        """,
        unsafe_allow_html=True
    )

def initialize_chat():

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

    # Create one database conversation per Streamlit session
    if "conversation_id" not in st.session_state:
        session_id = str(uuid.uuid4())

        conversation_id = create_conversation(
            session_id=session_id,
            title="New conversation"
        )

        st.session_state.conversation_id = conversation_id

        # Save the initial greeting
        for message in st.session_state.chat_history:
            save_message(
                conversation_id=conversation_id,
                role=message["role"],
                content=message["content"]
            )


def display_chat_history():

    for message in st.session_state.chat_history:

        with st.chat_message(message["role"]):
            st.markdown(message["content"])


def handle_chat_input(placeholder="Ask me something about pets...", initial_prompt=None):

    user_input = initial_prompt or st.chat_input(placeholder)

    if not user_input:
        return

    user_input = user_input.strip()

    if not user_input:
        return

    # Save user message
    st.session_state.chat_history.append(
        {
            "role": "user",
            "content": user_input
        }
    )

    save_message(
        conversation_id=st.session_state.conversation_id,
        role="user",
        content=user_input
    )

    # Display user's message immediately
    with st.chat_message("user"):
        st.markdown(user_input)

    # Prepare conversation context
    conversation = "\n".join(
        f'{message["role"]}: {message["content"]}'
        for message in st.session_state.chat_history[:-1]
    )

    user_context = ""

    if st.session_state.get("use_profile_context", True):
        user_id = st.session_state.get("user_id")
        if user_id is not None:
            context_data = get_user_context(user_id)
            user_context = format_user_context(context_data)

    question = f"""
    user profile context:
    {user_context if user_context else "No personal pet context provided."}

    Previous conversation:
    {conversation}

    New user question:
    {user_input}

    Respond naturally and use the available pet-care tools when necessary.
    """

    # Generate assistant response
    with st.chat_message("assistant"):

        with st.spinner("🐾 Thinking..."):

            try:
                result = run_groq_agent(
                    client=GROQ_CLIENT,
                    model_id=MODEL_ID,
                    question=question,
                    conversation_id=st.session_state.conversation_id
                )

                answer = result.get("answer")

                if not isinstance(answer, str) or not answer.strip():
                    answer = "Sorry, I couldn't generate a response."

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

    save_message(
        conversation_id=st.session_state.conversation_id,
        role="assistant",
        content=answer
    )

    st.rerun()


def show_chat(placeholder="Ask me something about pets..."):
    apply_chat_styles()
    initialize_chat()

    st.session_state.setdefault(
        "use_profile_context", True
    )

    st.checkbox(
        "Use my pet profiles and preferences as context",
        key="use_profile_context",
        help=(
            "Allow the AI assistant to use your saved pets "
            "and recommendation preferences when answering."
        )
    )

    display_chat_history()
    pending_prompt = st.session_state.pop(
        "pending_chat_prompt", None
    )

    if pending_prompt:
        handle_chat_input(
            placeholder,
            initial_prompt=pending_prompt
        )
    else:
        handle_chat_input(placeholder)
