import unittest

from src.direct_agents.request_context import build_messages


class TestBuildMessages(unittest.TestCase):

    def test_preserves_conversation_order(self):
        history = [
            {"role": "user", "content": "My dog's name is Max."},
            {"role": "assistant", "content": "Nice to meet Max!"},
            {"role": "user", "content": "He is a Golden Retriever."},
            {"role": "assistant", "content": "That's useful to know."},
        ]

        messages = build_messages(
            "You are a pet-care assistant.",
            "What food is suitable for him?",
            history=history,
        )

        self.assertEqual(
            [message["role"] for message in messages],
            ["system", "user", "assistant", "user", "assistant", "user"],
        )

        self.assertEqual(
            messages[-1]["content"],
            "What food is suitable for him?",
        )


    def test_selects_older_exchange_when_newer_exchange_does_not_fit(self):
        history = [
            {"role": "user", "content": "Older question"},
            {"role": "assistant", "content": "Older answer"},
            {"role": "user", "content": "X" * 2000},
            {"role": "assistant", "content": "Y" * 1500},
        ]

        messages = build_messages(
            "You are a pet-care assistant.",
            "What did I ask earlier?",
            history=history,
        )

        contents = [message["content"] for message in messages]

        self.assertIn("Older question", contents)
        self.assertIn("Older answer", contents)
        self.assertEqual(contents[-1], "What did I ask earlier?")

    def test_includes_conversation_summary_before_recent_history(self):
        messages = build_messages(
            system_prompt="You are a pet-care assistant.",
            question="What food is suitable for Max?",
            conversation_summary="The user has a dog named Max.",
            history=[
                {"role": "user", "content": "Tell me about Golden Retrievers."},
                {"role": "assistant", "content": "They are friendly dogs."},
            ],
        )

        assert messages[0]["role"] == "system"
        assert "Max" in messages[1]["content"]
        assert messages[2]["content"] == "Tell me about Golden Retrievers."
        assert messages[3]["content"] == "They are friendly dogs."
        assert messages[4]["content"] == "What food is suitable for Max?"

if __name__ == "__main__":
    unittest.main()
