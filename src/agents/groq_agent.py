import json
import time
import asyncio
import traceback

from src.mcp_client.petcare_mcp_client import petcare_mcp_session
from src.agents.request_context import build_messages
from src.agents.debug_logging import print_debug_details, safe_tool_name
from src.agents.shared_modules.animal_welfare import detect_animal_welfare_intent, get_safety_response

from src.agents.shared_modules.shared_config import SYSTEM_PROMPT, TOOL_DESCRIPTIONS
from src.agents.shared_modules.shared_tools import build_shared_tool_registry
from src.agents.shared_modules.shared_execution import execute_shared_tool
from src.agents.shared_modules.shared_rag_response import (extract_rag_sources, parse_rag_response, prepare_tool_result, 
    requires_pet_docs,
    RAG_TOOL_NAME,
)

def to_groq_schema(item):
    """Convert a LangChain tool description into Groq's tool format."""
    if isinstance(item.args_schema, dict):
        parameters = item.args_schema.copy()
    else:
        parameters = item.args_schema.model_json_schema()

    # Remove root metadata; keep argument definitions and required fields.
    parameters.pop("description", None)
    parameters.pop("title", None)

    return {
        "type": "function",
        "function": {
            "name": item.name,
            "description": TOOL_DESCRIPTIONS.get(
                item.name,
                item.description
            ),
            "parameters": parameters,
        },
    }

def build_tool_registry(mcp_tools):
    """Build the Groq tool registry and provider-specific schemas."""

    all_tools, tool_registry = build_shared_tool_registry(mcp_tools)

    groq_tool_schemas = [
        to_groq_schema(tool)
        for tool in all_tools
    ]

    return tool_registry, groq_tool_schemas


async def execute_api_calls(parsed_calls, tool_registry, conversation_id=None):
    """Execute registered tools using shared execution logic."""
    results = []

    for call in parsed_calls:
        name = call["name"]

        execution = await execute_shared_tool(
            name=name,
            arguments=call["arguments"],
            tool_registry=tool_registry,
            conversation_id=conversation_id,
            validate_schema=False,
            error_max_length=None,
        )

        result = {
            "execution_time_ms": execution["execution_time_ms"],
        }

        if execution["status"] == "success":
            result.update({
                "status": "ok",
                "data": execution["data"],
            })
        else:
            result.update({
                "status": execution["status"],
                "error": execution["error"],
            })

        results.append(result)

    return results


def _usage_dict(usage):
    if usage is None:
        return {}
    if isinstance(usage, dict):
        return usage
    return usage.model_dump()


def _create_with_rate_limit_retry(client, request_args, stream=False):
    """Retry one Groq request once after an HTTP 429 response."""
    request_kwargs = dict(request_args)

    if stream:
        request_kwargs["stream"] = True

    try:
        response = client.chat.completions.create(**request_kwargs)
        return response, 0

    except Exception as exc:
        response = getattr(exc, "response", None)
        status_code = getattr(exc, "status_code", None)

        if status_code is None and response is not None:
            status_code = getattr(response, "status_code", None)

        # Do not retry errors other than rate limits.
        if status_code != 429:
            raise

        headers = getattr(response, "headers", {}) or {}
        retry_after = headers.get("retry-after")

        try:
            delay = max(0.0, float(retry_after))
        except (TypeError, ValueError):
            delay = 2.0

        print(f"Groq rate limit (429). Retrying once after {delay:g} seconds.")
        time.sleep(delay)

        try:
            response = client.chat.completions.create(**request_kwargs)
            return response, 1
        except Exception as retry_exc:
            retry_exc.retry_count = 1
            raise


def _request_turn(client, request_args, on_text=None):
    """Stream only final synthesis, when no further tools are permitted."""
    if on_text is None:
        response, retry_count = _create_with_rate_limit_retry(
            client, request_args
        )
        msg = response.choices[0].message
        return (
            msg.content or "",
            msg.tool_calls or [],
            _usage_dict(response.usage),
            response.choices[0].finish_reason,
            retry_count,
        )

    stream, retry_count = _create_with_rate_limit_retry(
        client, request_args, stream=True
    )

    text = ""
    usage = {}
    finish_reason = None

    try:
        for chunk in stream:
            chunk_usage = getattr(chunk, "usage", None)
            if chunk_usage is None:
                chunk_usage = getattr(
                    getattr(chunk, "x_groq", None), "usage", None
                )

            if chunk_usage is not None:
                usage = _usage_dict(chunk_usage)

            for choice in chunk.choices:
                if choice.finish_reason:
                    finish_reason = choice.finish_reason

                content = choice.delta.content or ""
                if content:
                    text += content
                    on_text(text)

    finally:
        stream.close()

    return text, [], usage, finish_reason, retry_count


async def _run_groq_agent_async(
    client, model_id, question, max_rounds=3, max_tool_calls=3,
    verbose=True, conversation_id=None, history=None, user_context="",
    on_text=None, reasoning_effort="none", conversation_summary="",
):
    """Bounded tool selection followed by concise (optionally streamed) synthesis.

    Existing notebook calls remain valid. UI passes raw question and structured
    history separately. Raw results stay in the trace/DB; compact copies go to Groq.
    """
    trace = {
        "model": model_id, "status": "running", "answer": None,
        "turns": [], "tool_call_count": 0, "elapsed_seconds": 0.0,
        "prompt_tokens": 0, "completion_tokens": 0,
        "first_text_ms": None,
        "sources": [],
    }

    started = time.perf_counter()
    phase = "initialization"
    finalizing = False
    seen_requests = set()
    rag_used = False
    rag_sources = []

    # Deterministic safety check before any LLM or MCP interaction.
    safety_intent = detect_animal_welfare_intent(question)
    trace["safety_intent"] = safety_intent

    if safety_intent in ("block", "clarify"):
        trace["status"] = (
            "safety_blocked"
            if safety_intent == "block"
            else "safety_clarification"
        )
        trace["answer"] = get_safety_response(safety_intent)
        trace["elapsed_seconds"] = round(
            time.perf_counter() - started, 3
        )

        if verbose:
            print(
                f"Agent {model_id}: {trace['status']} "
                "| tool calls: 0"
            )

        return trace
    
    def emit(text):
        if trace["first_text_ms"] is None:
            trace["first_text_ms"] = round((time.perf_counter() - started) * 1000)
        if on_text:
            on_text(text)

    try:
        phase = "mcp_session"

        async with petcare_mcp_session() as (mcp_client, mcp_tools):
            phase = "tool_registry"
            tool_registry, groq_tool_schemas = build_tool_registry(mcp_tools)

            # Retrieve local knowledge-base evidence before Groq when required.
            rag_context = ""
<<<<<<< HEAD

            if requires_pet_docs(question):
                phase = "rag_retrieval"

                rag_result = await execute_shared_tool(
                    name=RAG_TOOL_NAME,
                    arguments={"query": question},
                    tool_registry=tool_registry,
                    conversation_id=conversation_id,
                    validate_schema=False,
                    error_max_length=None,
                )

                if rag_result["status"] == "success":
                    rag_data = rag_result["data"]
                    rag_context = rag_data.get("context", "")
                    rag_sources = rag_data.get("sources", [])
                    rag_used = bool(rag_context)

                # Remove RAG from both registries to prevent a duplicate model call.
                tool_registry.pop(RAG_TOOL_NAME, None)
                groq_tool_schemas = [
                    schema for schema in groq_tool_schemas
                    if schema["function"]["name"] != RAG_TOOL_NAME
                ]

            phase = "build_messages"
            messages = build_messages(
                SYSTEM_PROMPT,
                question,
                history=history,
                user_context=user_context,
                conversation_summary=conversation_summary,
                rag_context=rag_context,
            )
=======
>>>>>>> 7965a314b32ca3b0caf20ca1b63f6ee7bbe8b23a

            if requires_pet_docs(question):
                phase = "rag_retrieval"

                rag_result = await execute_shared_tool(
                    name=RAG_TOOL_NAME,
                    arguments={"query": question},
                    tool_registry=tool_registry,
                    conversation_id=conversation_id,
                    validate_schema=False,
                    error_max_length=None,
                )

                print("DEBUG RAG EXECUTION:", rag_result)

                if rag_result["status"] == "success":
                    rag_data = rag_result["data"]
                    rag_context = rag_data.get("context", "")
                    rag_sources = rag_data.get("sources", [])
                    rag_used = bool(rag_context)

                # Remove RAG from both registries to prevent a duplicate model call.
                tool_registry.pop(RAG_TOOL_NAME, None)
                groq_tool_schemas = [
                    schema for schema in groq_tool_schemas
                    if schema["function"]["name"] != RAG_TOOL_NAME
                ]

            phase = "build_messages"
            messages = build_messages(
                SYSTEM_PROMPT,
                question,
                history=history,
                user_context=user_context,
                conversation_summary=conversation_summary,
                rag_context=rag_context,
            )
            if max_rounds < 1 or max_tool_calls < 1:
                raise ValueError("Agent limits must be positive")
            for turn in range(1, max_rounds + 1):
                # Reserve the final round for an answer, even after tool failures.
                finalizing = finalizing or (turn == max_rounds)
                request_args = {
                    "model": model_id, "messages": messages,
                    "max_completion_tokens": 2000 if finalizing else 600,
                }
                if model_id == "qwen/qwen3.8-27b":
                    request_args["reasoning_effort"] = reasoning_effort
                    request_args["reasoning_format"] = "hidden"
                if not finalizing:
                    request_args.update(tools=groq_tool_schemas,
                                        tool_choice="auto",
                                        parallel_tool_calls=False)

                payload_bytes = len(json.dumps(request_args, ensure_ascii=False).encode("utf-8"))
                # A payload bound is not an exact token count; provider rate limits
                # can still reject a request. Do not repeatedly retry oversized input.
                if payload_bytes > 24000:
                    trace["status"] = "input_too_large"
                    trace["answer"] = "Please shorten your question or start a new conversation; this request is too large."
                    break
                metrics = {
                    "turn": turn,
                    "calls": [],
                    "results": [],
                    "request_bytes": payload_bytes,
                    "api_elapsed_ms": None,
                    "retry_count": 0,
                }
                trace["turns"].append(metrics)

                phase = f"groq_request_turn_{turn}"
                api_start = time.perf_counter()
                try:
                    content, api_calls, usage, finish_reason, retry_count = _request_turn(
                        client, request_args, emit if finalizing and on_text and not rag_used else None
                    )
                    metrics["retry_count"] = retry_count
                except Exception as exc:
                    metrics["retry_count"] = getattr(exc, "retry_count", 0)
                    raise
                finally:
                    metrics["api_elapsed_ms"] = round((time.perf_counter() - api_start) * 1000)

                metrics["usage"] = usage
                metrics["finish_reason"] = finish_reason
                for field in ("prompt_tokens", "completion_tokens"):
                    trace[field] += usage.get(field, 0) or 0

                if not api_calls:
                    if rag_used:
                        print("DEBUG GROQ RAW RAG RESPONSE:", content)
                        answer, sources = parse_rag_response(content, rag_sources)
                        trace["answer"] = answer
                        trace["sources"] = sources
                    else:
                        trace["answer"] = content.strip()

                    trace["status"] = (
                        "truncated_answer" if finish_reason == "length"
                        else "final_answer" if trace["answer"]
                        else "empty_answer"
                    )

                    if trace["answer"]:
                        emit(trace["answer"])

                    break

                calls = []
                for call in api_calls:
                    try:
                        arguments = json.loads(call.function.arguments)
                    except (TypeError, json.JSONDecodeError):
                        arguments = None
                    calls.append({"name": call.function.name, "arguments": arguments})
                if trace["tool_call_count"] + len(calls) > max_tool_calls:
                    trace["status"] = "max_tool_calls_reached"
                    trace["answer"] = "That request needs too many steps. Please ask for one breed search or checklist at a time."
                    break
                signature = json.dumps(calls, sort_keys=True)
                if signature in seen_requests:
                    trace["status"] = "repeated_tool_request"
                    trace["answer"] = "I couldn't complete that lookup. Please clarify the breed or search criteria."
                    break
                seen_requests.add(signature)
                results = await execute_api_calls(calls, tool_registry=tool_registry, conversation_id=conversation_id)
                metrics["calls"], metrics["results"] = calls, results
                trace["tool_call_count"] += len(calls)
                messages.append({
                    "role": "assistant", "content": content or None,
                    "tool_calls": [{"id": call.id, "type": "function", "function": {
                        "name": call.function.name, "arguments": call.function.arguments,
                    }} for call in api_calls],
                })
                for call, result in zip(api_calls, results):

                    tool_name = call.function.name

                    if tool_name == "search_pet_docs":
                        rag_used = True
                        rag_sources = extract_rag_sources(result)

                    tool_result = prepare_tool_result(tool_name, result)

                    messages.append({
                        "role": "tool",
                        "tool_call_id": call.id,
                        "content": json.dumps(
                            tool_result,
                            ensure_ascii=False,
                            separators=(",", ":")
                        ),
                    })
            else:
                trace["status"] = "max_rounds_reached"
    except ValueError as exc:
        trace.update(status="invalid_input", answer=str(exc))
    
    except Exception as exc:
        print(f"\nFailure stage: {phase}")
        traceback.print_exception(
            type(exc),
            exc,
            exc.__traceback__
        )

        response = getattr(exc, "response", None)
        code = getattr(exc, "status_code", None)

        if code is None and response is not None:
            code = getattr(response, "status_code", None)

        trace["status"] = "api_error"
        trace["error"] = f"{type(exc).__name__}: {exc}"[:500]

        headers = getattr(response, "headers", {}) or {}

        diagnostic_headers = (
            "retry-after",
            "x-ratelimit-limit-requests",
            "x-ratelimit-remaining-requests",
            "x-ratelimit-reset-requests",
            "x-ratelimit-limit-tokens",
            "x-ratelimit-remaining-tokens",
            "x-ratelimit-reset-tokens",
        )

        trace["provider_diagnostics"] = {
            "status_code": code,
            **{
                key: headers[key]
                for key in diagnostic_headers
                if key in headers
            },
        }

        if code == 429:
            trace["answer"] = (
                "The AI service is temporarily rate-limited. "
                "Please wait before trying again."
            )
        elif code == 413:
            trace["answer"] = (
                "This request is too large for the AI service. "
                "Please shorten your question or start a new conversation."
            )
        else:
            trace["answer"] = (
                "The AI service couldn't complete the response. "
                "Please try again."
            )

    finally:
        trace["elapsed_seconds"] = round(time.perf_counter() - started, 3)

    if verbose:
        print(f"Agent {model_id}: {trace['status']} | tool calls: {trace['tool_call_count']}")
        for item in trace["turns"]:
            print(
                f"Turn {item['turn']} — Groq: {item['api_elapsed_ms']} ms "
                f"| request: {item['request_bytes']} bytes "
                f"| retries: {item.get('retry_count', 0)} "
                f"| usage: {item.get('usage', {})}"
            )
            for call, result in zip(item["calls"], item["results"]):
                print(f"  {safe_tool_name(call['name'])}: {result.get('execution_time_ms', 0)} ms")
        print(f"First text: {trace['first_text_ms']} ms | total: {trace['elapsed_seconds']} s")
        if trace.get("error"):
            print("API error type:", trace["error"].split(":", 1)[0])
            print("HTTP status:", trace.get("provider_diagnostics", {}).get(
                "status_code", "See exception status"
            ))

            diagnostics = trace.get("provider_diagnostics", {})

            if diagnostics:
                print("Provider rate-limit headers:")
                for key, value in diagnostics.items():
                    print(f"  {key}: {value}")
            else:
                print("Provider did not expose rate-limit headers.")
        print_debug_details(trace, question=question, history=history, user_context=user_context)
    return trace


def run_groq_agent(
        client, model_id, question, max_rounds=3, max_tool_calls=3,
    verbose=True, conversation_id=None, history=None, user_context="",
    on_text=None, reasoning_effort="none", conversation_summary="",
):
    """Synchronous entry point for Streamlit and evaluation scripts."""
    return asyncio.run(
        _run_groq_agent_async(
            client=client,
            model_id=model_id,
            question=question,
            max_rounds=max_rounds,
            max_tool_calls=max_tool_calls,
            verbose=verbose,
            conversation_id=conversation_id,
            history=history,
            user_context=user_context,
            on_text=on_text,
            reasoning_effort=reasoning_effort,
            conversation_summary=conversation_summary,
        )
    )