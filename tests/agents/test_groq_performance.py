"""Offline request/stream protocol tests; no Groq key or network required."""
import json
import unittest
from contextlib import asynccontextmanager
from types import SimpleNamespace
from unittest.mock import Mock, patch

from groq.types.chat import ChatCompletion, ChatCompletionChunk

from src.direct_agents.groq_agent import SYSTEM_PROMPT, run_groq_agent
from src.direct_agents.request_context import build_messages, compact_tool_result
from src.direct_agents.groq_agent import SYSTEM_PROMPT, build_tool_registry, run_groq_agent

MODEL = "qwen/qwen3.8-27b"


def response(text="Done", tool=None, arguments=None, finish="stop"):
    message = {"role": "assistant", "content": text}
    if tool:
        message["tool_calls"] = [{"id": "call_1", "type": "function", "function": {
            "name": tool, "arguments": arguments if arguments is not None else '{"species":"dog"}'}}]
    return ChatCompletion.model_validate({
        "id": "reply", "object": "chat.completion", "created": 0, "model": MODEL,
        "choices": [{"index": 0, "message": message, "finish_reason": finish}],
        "usage": {"prompt_tokens": 100, "completion_tokens": 20, "total_tokens": 120},
    })


def stream_chunks():
    chunks = []
    for content, finish in (("Here ", None), ("are matches.", None), (None, "stop")):
        chunks.append(ChatCompletionChunk.model_validate({
            "id": "chunk", "object": "chat.completion.chunk", "created": 0, "model": MODEL,
            "choices": [{"index": 0, "delta": {"content": content}, "finish_reason": finish}],
        }))
    chunks.append(ChatCompletionChunk.model_validate({
        "id": "usage", "object": "chat.completion.chunk", "created": 0, "model": MODEL,
        "choices": [], "x_groq": {"usage": {
            "prompt_tokens": 200, "completion_tokens": 30, "total_tokens": 230}},
    }))
    stream = Mock()
    stream.__iter__ = Mock(return_value=iter(chunks))
    return stream


class TestRequestContext(unittest.TestCase):
    def test_history_is_structured_recent_and_bounded(self):
        history = [{"role": role, "content": f"{i}:" + "x" * 700}
                   for i in range(12) for role in ("user", "assistant")]
        messages = build_messages("rules", "new question", history)
        old = [item for item in messages if item["role"] in ("user", "assistant")][:-1]
        self.assertLessEqual(sum(len(item["content"]) for item in old), 3000)
        self.assertEqual(old[0]["role"], "user")
        self.assertIn("11:", old[-1]["content"])
        self.assertEqual(messages[-1], {"role": "user", "content": "new question"})
        self.assertEqual(len(history), 24)

    def test_long_profile_is_marked_and_question_is_not_truncated(self):
        messages = build_messages("rules", "question", user_context="x" * 5000)
        self.assertIn("omitted", messages[1]["content"])
        self.assertLess(len(messages[1]["content"]), 1700)
        with self.assertRaises(ValueError):
            build_messages("rules", "x" * 6001)

    def test_compaction_keeps_species_counts_and_limitations_without_mutation(self):
        breeds = [{"name": f"{s}{i}", "species": s, "shedding": None,
                   "hypoallergenic": False} for s in ("cat", "dog") for i in range(10)]
        result = {"status": "ok", "data": {"status": "partial", "breeds": breeds,
                  "match_counts": {"cat": 10, "dog": 30},
                  "limitations": [{"species": "cat", "message": "Missing ratings"}]}}
        compact = compact_tool_result(result)
        self.assertEqual(len(compact["data"]["breeds"]), 6)
        self.assertTrue(compact["data"]["truncated"])
        self.assertEqual(compact["data"]["match_counts"], result["data"]["match_counts"])
        self.assertEqual(compact["data"]["limitations"], result["data"]["limitations"])
        self.assertFalse(compact["data"]["breeds"][0]["hypoallergenic"])
        self.assertEqual(len(result["data"]["breeds"]), 20)
        self.assertIsNone(result["data"]["breeds"][0]["shedding"])

    def test_prompt_and_schema_transport_are_small(self):
        self.assertLess(len(SYSTEM_PROMPT.split()), 1300)

        fake_mcp_tools = {
            name: SimpleNamespace(
                name=name,
                description="Test tool",
                args_schema={
                    "type": "object",
                    "properties": {}
                },
            )
            for name in (
                "search_pets_mcp",
                "get_breed_info_mcp",
                "search_pet_care_resources_mcp",
            )
        }

        _, groq_tool_schemas = build_tool_registry(fake_mcp_tools)

        self.assertLess(len(json.dumps(groq_tool_schemas)), 4000)


class TestGroqLoop(unittest.TestCase):
    def setUp(self):
        self.client = Mock()
        self.create = self.client.chat.completions.create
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

    def run_agent(self, **kwargs):
        return run_groq_agent(self.client, MODEL, "Find a small dog", verbose=False, **kwargs)

    def test_direct_answer_needs_one_request_and_disables_reasoning(self):
        self.create.return_value = response("Hello")
        result = self.run_agent()
        self.assertEqual(result["answer"], "Hello")
        self.assertEqual(result["prompt_tokens"], 100)
        self.create.assert_called_once()
        self.assertEqual(self.create.call_args.kwargs["reasoning_effort"], "none")

    def test_successful_tool_finalizes_without_more_tool_schemas(self):
        self.create.side_effect = [response(None, "search_pets_tool"), response("Matches")]
        tool_result = [{"status": "ok", "data": {"status": "no_matches", "breeds": []}}]
        with patch("src.direct_agents.groq_agent.execute_api_calls", return_value=tool_result):
            result = self.run_agent(max_rounds=2)
        self.assertEqual(result["status"], "final_answer")
        self.assertEqual(result["tool_call_count"], 1)
        final_args = self.create.call_args_list[1].kwargs
        self.assertNotIn("tools", final_args)
        wire = final_args["messages"][-1]
        self.assertEqual(wire["tool_call_id"], "call_1")
        self.assertEqual(json.loads(wire["content"])["data"]["status"], "no_matches")

    def test_stream_assembles_content_accounts_usage_and_closes(self):
        stream = stream_chunks()
        self.create.side_effect = [
            response(None, "search_pets_tool"),
            response(None, "get_breed_info_mcp", '{"species":"dog","name":"Labrador"}'),
            stream,
        ]
        callback = Mock()
        with patch("src.direct_agents.groq_agent.execute_api_calls", return_value=[{
            "status": "ok", "data": {"status": "unsupported_filters", "breeds": [],
            "limitations": [{"message": "Missing ratings"}]}}]):
            result = self.run_agent(on_text=callback)
        self.assertEqual(result["answer"], "Here are matches.")
        self.assertEqual(result["prompt_tokens"], 400)
        self.assertEqual(result["completion_tokens"], 70)
        self.assertTrue(self.create.call_args.kwargs["stream"])
        self.assertEqual(callback.call_args.args[0], "Here are matches.")
        self.assertIsNotNone(result["first_text_ms"])
        stream.close.assert_called_once()

    def test_stream_failure_closes_and_does_not_report_partial_answer_as_success(self):
        stream = Mock()
        def broken():
            yield next(iter(stream_chunks()))
            raise RuntimeError("connection lost")
        stream.__iter__ = Mock(side_effect=broken)
        self.create.side_effect = [
            response(None, "search_pets_tool"),
            response(None, "get_breed_info_mcp", '{"species":"dog","name":"Labrador"}'),
            stream,
        ]
        with patch("src.direct_agents.groq_agent.execute_api_calls", return_value=[{"status": "ok", "data": {}}]):
            result = self.run_agent(on_text=Mock())
        self.assertEqual(result["status"], "api_error")
        self.assertNotEqual(result["answer"], "Here ")
        stream.close.assert_called_once()

    def test_invalid_tool_arguments_can_be_repaired_once(self):
        self.create.side_effect = [response(None, "search_pets_tool", "not-json"),
                                   response(None, "search_pets_tool"), response("Done")]
        with patch("src.direct_agents.groq_agent.execute_api_calls", side_effect=[
                [{"status": "invalid_arguments", "error": "JSON required"}],
                [{"status": "ok", "data": {}}]]) as execute:
            result = self.run_agent()
        self.assertIsNone(execute.call_args_list[0].args[0][0]["arguments"])
        self.assertEqual(result["status"], "final_answer")
        self.assertEqual(self.create.call_count, 3)

    def test_repeated_failed_call_is_stopped(self):
        self.create.side_effect = [response(None, "search_pets_tool")] * 2
        with patch("src.direct_agents.groq_agent.execute_api_calls", return_value=[{"status": "tool_error"}]):
            result = self.run_agent()
        self.assertEqual(result["status"], "repeated_tool_request")
        self.assertTrue(result["answer"])

    def test_rate_limit_is_explained_and_failed_request_is_timed(self):
        class RateError(Exception):
            status_code = 429
        self.create.side_effect = RateError("input token limit")
        result = self.run_agent()
        self.assertEqual(result["status"], "api_error")
        self.assertIn("limit", result["answer"])
        self.assertIsNotNone(result["turns"][0]["api_elapsed_ms"])
        self.assertEqual(self.create.call_count, 2)
        self.assertEqual(result["turns"][0]["retry_count"], 1)

    def test_other_models_do_not_receive_qwen_specific_parameters(self):
        self.create.return_value = response()
        run_groq_agent(self.client, "another-model", "Hello", verbose=False)
        self.assertNotIn("reasoning_effort", self.create.call_args.kwargs)

    def test_long_question_fails_before_network_and_length_finish_is_visible(self):
        result = run_groq_agent(self.client, MODEL, "x" * 6001, verbose=False)
        self.assertEqual(result["status"], "invalid_input")
        self.create.assert_not_called()
        self.create.return_value = response("Partial", finish="length")
        self.assertEqual(self.run_agent()["status"], "truncated_answer")


if __name__ == "__main__":
    unittest.main()
