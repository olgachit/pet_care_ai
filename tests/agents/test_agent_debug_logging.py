import contextlib
from copy import deepcopy
import io
import os
import unittest
from contextlib import asynccontextmanager
from types import SimpleNamespace
from unittest.mock import Mock, patch

from src.direct_agents.debug_logging import debug_logs_enabled, print_debug_details, redact_text
from src.direct_agents.groq_agent import run_groq_agent
from tests.agents.test_groq_performance import response, MODEL


class TestAgentDebugLogging(unittest.TestCase):
    def setUp(self):
        self.trace = {"turns": [{"calls": [{"name": "search_pets_mcp", "arguments": {
            "species": "dog", "max_shedding": 2, "hypoallergenic": False}}]}],
            "answer": "These breeds shed relatively little."}

        fake_tools = {
            name: SimpleNamespace(
                name=name,
                description="Test MCP tool",
                args_schema={"type": "object", "properties": {}},
            )
            for name in (
                "search_pets_mcp",
                "get_breed_info_mcp",
                "search_pet_care_resources_mcp",
            )
        }

        @asynccontextmanager
        async def fake_session():
            yield Mock(), fake_tools

        self.session_patcher = patch(
            "src.direct_agents.groq_agent.petcare_mcp_session",
            fake_session,
        )
        self.session_patcher.start()
        self.addCleanup(self.session_patcher.stop)

    def render(self, **kwargs):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            print_debug_details(self.trace, question="Find small dogs", **kwargs)
        return output.getvalue()

    def test_default_is_disabled_and_only_explicit_true_values_enable(self):
        with patch.dict(os.environ, {}, clear=True):
            self.assertFalse(debug_logs_enabled())
            self.assertEqual(self.render(), "")
        for value in ("true", "TRUE", "1", "yes", "on", " true "):
            with self.subTest(value=value), patch.dict(os.environ, {"DEBUG_AGENT_LOGS": value}):
                self.assertTrue(debug_logs_enabled())
        for value in ("false", "0", "production", ""):
            with self.subTest(value=value), patch.dict(os.environ, {"DEBUG_AGENT_LOGS": value}):
                self.assertFalse(debug_logs_enabled())

    @patch.dict(os.environ, {"DEBUG_AGENT_LOGS": "true"})
    def test_enabled_prints_tools_arguments_and_final_answer_without_mutation(self):
        original = deepcopy(self.trace)
        output = self.render()
        self.assertIn("search_pets_mcp", output)
        self.assertIn('"max_shedding": 2', output)
        self.assertIn('"hypoallergenic": false', output)
        self.assertIn(self.trace["answer"], output)
        self.assertEqual(self.trace, original)

    @patch.dict(os.environ, {"DEBUG_AGENT_LOGS": "true", "GROQ_API_KEY": "example-private-key"})
    def test_secret_email_and_phone_are_redacted(self):
        self.trace["answer"] = "example-private-key gsk_abc123 email alice@example.com phone +358 40 123 4567"
        output = self.render()
        for private in ("example-private-key", "gsk_abc123", "alice@example.com", "+358 40 123 4567"):
            self.assertNotIn(private, output)
        self.assertIn("[redacted", output)
        self.assertNotIn("hunter2", redact_text("password=hunter2"))

    @patch.dict(os.environ, {"DEBUG_AGENT_LOGS": "true"})
    def test_profile_suppresses_answer_and_free_text_arguments(self):
        self.trace["answer"] = "Bella belongs to Alice and lives at Secret Street."
        self.trace["turns"][0]["calls"] = [{"name": "get_breed_info_mcp", "arguments": {
            "species": "dog", "name": "Bella"}}]
        output = self.render(user_context="Name: Bella\nOwner: Alice\nAddress: Secret Street")
        for private in ("Bella", "Alice", "Secret Street"):
            self.assertNotIn(private, output)
        self.assertIn("[omitted: saved profile context is enabled]", output)

    @patch.dict(os.environ, {"DEBUG_AGENT_LOGS": "true"})
    def test_personal_input_in_history_also_suppresses_answer(self):
        self.trace["answer"] = "Your email address is alice@example.com."
        output = self.render(history=[
            {"role": "user", "content": "My email is alice@example.com"}
        ])
        self.assertNotIn("alice@example.com", output)
        self.assertIn("[omitted", output)

    @patch.dict(os.environ, {"DEBUG_AGENT_LOGS": "true"})
    def test_assistant_welcome_and_identity_do_not_hide_answer(self):
        output = self.render(history=[
            {"role": "assistant", "content": "Hello! I'm your PetCare AI Assistant."},
            {"role": "user", "content": "Who are you?"},
            {"role": "assistant", "content": "I'm PetCare AI, developed by Group 6."},
        ])
        self.assertIn(self.trace["answer"], output)
        self.assertNotIn("[omitted", output)

    @patch.dict(os.environ, {"DEBUG_AGENT_LOGS": "true"})
    def test_empty_profile_notice_does_not_hide_answer(self):
        output = self.render(user_context="The user has no saved pet profiles or preferences.")
        self.assertIn(self.trace["answer"], output)
        self.assertNotIn("[omitted", output)

    @patch.dict(os.environ, {"DEBUG_AGENT_LOGS": "true"})
    def test_unknown_tools_and_extra_arguments_are_not_dumped(self):
        self.trace["turns"][0]["calls"].extend([
            {"name": "evil-secret-name", "arguments": {"password": "secret-value"}},
            {"name": "search_pets_mcp", "arguments": {"species": "dog", "profile": "Alice"}},
        ])
        output = self.render()
        for private in ("evil-secret-name", "secret-value", "Alice"):
            self.assertNotIn(private, output)

    def test_metrics_remain_in_both_modes_without_changing_request_or_answer(self):
        requests = []
        for enabled in ("false", "true"):
            client = Mock()
            client.chat.completions.create.return_value = response("Hello there")
            output = io.StringIO()
            with patch.dict(os.environ, {"DEBUG_AGENT_LOGS": enabled}), contextlib.redirect_stdout(output):
                result = run_groq_agent(client, MODEL, "Hello", verbose=True)
            requests.append(client.chat.completions.create.call_args.kwargs)
            text = output.getvalue()
            self.assertIn("usage:", text)
            self.assertIn("First text:", text)
            self.assertIn("total:", text)
            self.assertEqual("[FINAL RESPONSE]" in text, enabled == "true")
            self.assertEqual(result["answer"], "Hello there")
        self.assertEqual(requests[0], requests[1])


if __name__ == "__main__":
    unittest.main()
