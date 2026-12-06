"""Check inline chat order during generation, not only after the final rerun."""
import sys
from types import SimpleNamespace
from unittest.mock import patch
from unittest.mock import Mock

from streamlit.testing.v1 import AppTest


APP = '''
import streamlit as st
from unittest.mock import patch
from app.components import chat_component as chat

if "events" not in st.session_state:
    st.session_state.events = []

original_chat_message = st.chat_message

def track_message(role, *args, **kwargs):
    st.session_state.events.append("render:" + role)
    return original_chat_message(role, *args, **kwargs)

def create(**kwargs):
    st.session_state.events.append("create")
    return 1

def save(**kwargs):
    st.session_state.events.append("save:" + kwargs["role"])

def agent(**kwargs):
    st.session_state.events.append("agent")
    st.session_state.last_question = kwargs["question"]
    st.session_state.agent_history = kwargs["history"]
    kwargs["on_text"]("Partial answer")
    kwargs["on_text"]("Complete reply")
    return {"answer": "Complete reply", "status": "final_answer"}

with patch.multiple(
    chat,
    create_conversation=create,
    save_message=save,
    run_groq_agent=agent,
    get_conversation_summary=lambda conversation_id: "",
    update_conversation_summary=lambda **kwargs: {"updated": False},
):
    with patch.object(st, "chat_message", side_effect=track_message):
        # Leave the submitted-run tree in place to inspect the transient layout.
        # A separate app.run() below checks the normal history redraw afterward.
        with patch.object(st, "rerun"):
            with st.container(key="chat_window"):
                chat.show_chat()
'''


def run_app(setup=""):
    config = SimpleNamespace(
        GROQ_API_KEY="test-key",
        GROQ_CLIENT=object(),
        MODEL_ID="test-model",
        REASONING_EFFORT="none",
    )

    fake_agent = SimpleNamespace(
        run_groq_agent=Mock(),
    )

    with patch.dict(
        sys.modules,
        {
            "src.direct_agents.groq_setup": config,
            "src.direct_agents.groq_agent": fake_agent,
        },
    ):
        app = AppTest.from_string(setup + APP).run(timeout=30)

    assert not app.exception
    return app


def assert_layout(app, expected_roles):
    assert not app.exception

    window = next(
        child for child in app.main.children.values()
        if getattr(child, "key", None) == "chat_window"
    )

    children = list(window.children.values())

    messages = next(
        child for child in children
        if getattr(child, "key", None) == "chat_messages"
    )

    assert [message.name for message in messages.chat_message] == expected_roles

    # No extra user/reply bubbles directly below the message container.
    assert not any(child.type == "chat_message" for child in children)

    # The bottom composer must remain available.
    assert len(app.chat_input) == 1


def test_submission_and_streamed_reply_stay_above_inline_composer_before_rerun():
    app = run_app()
    app.chat_input[0].set_value("  Hello  ").run(timeout=30)
    assert_layout(app, ["assistant", "user", "assistant"])
    assert app.session_state["last_question"] == "Hello"
    events = app.session_state["events"]
    assert events.index("render:user") < events.index("create")
    assert events.index("render:user") < events.index("save:user") < events.index("agent")
    assert app.session_state["chat_history"][-1]["content"] == "Complete reply"
    app.run()
    assert_layout(app, ["assistant", "user", "assistant"])
    assert app.session_state["events"].count("agent") == 1


def test_suggested_prompt_keeps_composer_visible_and_is_consumed_once():
    app = run_app('''
import streamlit as st
if "suggestion_set" not in st.session_state:
    st.session_state.pending_chat_prompt = "Tell me about a Bengal cat"
    st.session_state.suggestion_set = True
''')
    assert_layout(app, ["assistant", "user", "assistant"])
    assert app.session_state["last_question"] == "Tell me about a Bengal cat"
    assert "pending_chat_prompt" not in app.session_state
    app.run()
    assert_layout(app, ["assistant", "user", "assistant"])
    assert app.session_state["events"].count("agent") == 1


def test_saved_conversation_continues_in_same_message_container():
    app = run_app('''
import streamlit as st
from unittest.mock import patch
from app.components import chat_component as chat
if "loaded_saved_chat" not in st.session_state:
    st.session_state.user_id = 5
    st.session_state.use_profile_context = False
    with patch.object(chat, "get_user_conversation", return_value=(42, "Saved chat")), \\
         patch.object(chat, "get_messages", return_value=[
             (1, "user", "Tell me about dogs", "timestamp"),
             (2, "assistant", "Saved answer", "timestamp")]):
        assert chat.load_conversation(42)
    st.session_state.loaded_saved_chat = True
''')
    app.chat_input[0].set_value("What about cats?").run()
    assert_layout(app, ["user", "assistant", "user", "assistant"])
    assert app.session_state["conversation_id"] == 42
    assert "create" not in app.session_state["events"]
    assert app.session_state["agent_history"] == [
        {"role": "user", "content": "Tell me about dogs"},
        {"role": "assistant", "content": "Saved answer"},
    ]


def test_whitespace_does_not_render_a_message_or_start_agent():
    app = run_app()
    app.chat_input[0].set_value("   ").run()
    assert_layout(app, ["assistant"])
    assert "agent" not in app.session_state["events"]
    assert "create" not in app.session_state["events"]
