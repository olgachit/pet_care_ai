"""Exercise chat UI wiring using offline agent and persistence substitutes."""
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from streamlit.testing.v1 import AppTest


class TestChatUI(unittest.TestCase):
    def test_raw_question_structured_history_and_streamed_answer(self):
        config = SimpleNamespace(
            GROQ_API_KEY="test-key",
            GROQ_CLIENT=object(),
            MODEL_ID="test-model",
            REASONING_EFFORT="none",
        )
        # Avoid reading credentials or constructing a real client in this test.
        fake_agent_module = SimpleNamespace(run_groq_agent=None)
        with patch.dict(sys.modules, {
            "src.direct_agents.groq_setup": config,
            "src.direct_agents.groq_agent": fake_agent_module,
        }):
            app = AppTest.from_string('''
from unittest.mock import patch
from app.components import chat_component as chat

def fake_agent(**kwargs):
    assert kwargs["question"] == "Hello"
    assert isinstance(kwargs["history"], list)
    assert kwargs["user_context"] == ""
    kwargs["on_text"]("Partial")
    kwargs["on_text"]("Complete reply")
    return {"answer": "Complete reply", "status": "final_answer"}

with patch.multiple(
    chat,
    create_conversation=lambda **kwargs: 1,
    save_message=lambda **kwargs: None,
    get_conversation_summary=lambda conversation_id: "",
    update_conversation_summary=lambda **kwargs: {"updated": False},
    run_groq_agent=fake_agent,
):
    chat.show_chat()
''').run()
            self.assertFalse(app.exception)
            app.chat_input[0].set_value("Hello").run()
            self.assertFalse(app.exception)
            self.assertEqual(app.session_state["chat_history"][-1]["content"], "Complete reply")
            self.assertEqual(app.session_state["chat_history"][-2]["content"], "Hello")
            self.assertTrue(any(item.value == "Complete reply" for item in app.markdown))
        # Do not leave the mocked module globals installed for other test cases.
        sys.modules.pop("app.components.chat_component", None)


if __name__ == "__main__":
    unittest.main()
