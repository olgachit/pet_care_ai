import json
import re
import time
import torch
import asyncio

from src.mcp_client.petcare_mcp_client import petcare_mcp_session
from src.direct_agents.qwen import MODEL_ID, get_qwen_resources
from src.direct_agents.request_context import build_messages
from src.direct_agents.debug_logging import print_debug_details, safe_tool_name
from src.direct_agents.shared_modules.animal_welfare import detect_animal_welfare_intent, get_safety_response

from src.direct_agents.shared_modules.shared_config import EVALUATION_SYSTEM_PROMPT, SYSTEM_PROMPT, TOOL_DESCRIPTIONS
from src.direct_agents.shared_modules.shared_tools import build_shared_tool_registry, remove_tools
from src.direct_agents.shared_modules.shared_execution import execute_shared_tool
from src.direct_agents.shared_modules.shared_rag_response import (
    EXTERNAL_RESOURCE_TOOL_NAME,
    RAG_TOOL_NAME,
    extract_rag_sources,
    initialize_rag_trace,
    mark_retrieved_context_supplied,
    parse_rag_response,
    prefetch_pet_docs,
    prepare_tool_result,
    record_retrieval,
    should_prefetch,
)


def build_tool_registry(mcp_tools):
    """Build the Qwen tool registry and provider-specific schemas."""

    all_tools, tool_registry = build_shared_tool_registry(mcp_tools)

    tool_schemas = [
        {
            "type": "function",
            "function": {
                "name": item.name,
                "description": TOOL_DESCRIPTIONS.get(item.name, item.description),
                "parameters": item.args_schema.model_json_schema(),
            },
        }
        for item in all_tools
    ]

    return tool_registry, tool_schemas


CALL_PATTERN = re.compile(
    r"<tool_call>\s*<function=([A-Za-z_][A-Za-z0-9_]*)>"
    r"(.*?)</function>\s*</tool_call>", re.DOTALL
)
PARAM_PATTERN = re.compile(
    r"<parameter=([A-Za-z_][A-Za-z0-9_]*)>\s*"
    r"(.*?)\s*</parameter>", re.DOTALL
)


def parse_local_calls(output):
    """Read the XML-like tool format used by this model's chat template."""
    matches = list(CALL_PATTERN.finditer(output))
    if "<tool_call>" in output and not matches:
        return [], "malformed_tool_call"
    
    if matches and output[matches[-1].end():].strip():
        return [], "unexpected_text_after_tool_call"
    
    calls = []

    for match in matches:
        name, body = match.group(1), match.group(2)
        params = list(PARAM_PATTERN.finditer(body))

        if PARAM_PATTERN.sub("", body).strip():
            return [], "malformed_parameters"
        
        arguments = {}

        for param in params:
            key = param.group(1)
            if key in arguments:
                return [], "duplicate_parameter"
            raw = param.group(2).strip()
            try:
                arguments[key] = json.loads(raw)
            except json.JSONDecodeError:
                arguments[key] = raw
        calls.append({"name": name, "arguments": arguments})

    return calls, None


async def execute_local_call(name, arguments, tool_registry, conversation_id=None):
    """Execute an approved MCP or local tool using shared execution logic and format the Qwen result."""

    execution = await execute_shared_tool(
        name=name,
        arguments=arguments,
        tool_registry=tool_registry,
        conversation_id=conversation_id,
        validate_schema=True,
        error_max_length=300,
    )

    result = {
        "status": (
            "ok" if execution["status"] == "success"
            else execution["status"]
        ),
        "name": name,
        "execution_time_ms": execution["execution_time_ms"],
    }

    if execution["status"] == "success":
        result["data"] = execution["data"]
        # Extract RAG metadata
        if name == RAG_TOOL_NAME:
            result["sources"] = extract_rag_sources(result)
    else:
        result["error"] = execution["error"]

    return result


def generate_local(messages, tool_schemas, max_new_tokens=700):
    """Generate from the model and report basic performance metrics."""
    model, processor, tokenizer = get_qwen_resources()

    inputs = processor.apply_chat_template(
        messages,
        tools=tool_schemas,
        add_generation_prompt=True,
        enable_thinking=False,
        tokenize=True,
        return_dict=True,
        return_tensors="pt",
    ).to(model.device)

    input_tokens = inputs["input_ids"].shape[-1]
    generation_start = time.perf_counter()

    with torch.inference_mode():
        outputs = model.generate(
            **inputs,
            max_new_tokens=max_new_tokens,
            do_sample=False,
            pad_token_id=tokenizer.eos_token_id,
        )

    new_tokens = outputs[0][input_tokens:]
    generation_time = time.perf_counter() - generation_start
    output_tokens = new_tokens.numel()

    print(
        f"Qwen: input={input_tokens} tokens | "
        f"output={output_tokens} tokens | "
        f"time={generation_time:.2f}s | "
        f"speed={output_tokens / max(generation_time, 0.001):.2f} tokens/s",
        flush=True,
    )

    text = processor.decode(new_tokens, skip_special_tokens=True)

    if "</think>" in text:
        text = text.split("</think>", 1)[1]

    return text.strip()


async def _run_local_agent_async(
    question, max_rounds=3, max_tool_calls=3,
    verbose=True, conversation_id=None, history=None,
    user_context="", conversation_summary="", rag_mode="auto",
    image_observation="",
):
    trace = {
        "model": MODEL_ID,
        "question": question,
        "status": "max_rounds",
        "answer": "",
        "sources": [],
        "tool_call_count": 0,
        "turns": [],
        **initialize_rag_trace(rag_mode),
    }
    previous_requests = set()
    rag_used = False
    rag_sources = []
    started = time.perf_counter()

    # Deterministic safety check before local model generation.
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
            time.perf_counter() - started, 2
        )

        if verbose:
            print(
                f"Agent {MODEL_ID}: {trace['status']} "
                "| tool calls: 0"
            )

        return trace
    
    try:
        async with petcare_mcp_session() as (_, mcp_tools):
            tool_registry, tool_schemas = build_tool_registry(mcp_tools)
            if rag_mode != "auto":
                tool_schemas = remove_tools(
                    tool_registry, tool_schemas, EXTERNAL_RESOURCE_TOOL_NAME
                )
            if rag_mode == "off":
                tool_schemas = remove_tools(tool_registry, tool_schemas, RAG_TOOL_NAME)

            rag_context = ""

            if should_prefetch(rag_mode, question):
                rag_context, rag_sources = await prefetch_pet_docs(
                    trace, question, tool_registry, conversation_id
                )
                rag_used = bool(rag_context)

                if rag_used or rag_mode == "on":
                    tool_schemas = remove_tools(tool_registry, tool_schemas, RAG_TOOL_NAME)

            messages = build_messages(
                SYSTEM_PROMPT if rag_mode == "auto" else EVALUATION_SYSTEM_PROMPT,
                question,
                history=history,
                user_context=user_context,
                conversation_summary=conversation_summary,
                rag_context=rag_context,
                image_observation=image_observation,
            )

            for round_no in range(1, max_rounds + 1):
                mark_retrieved_context_supplied(trace)

                is_final_round = round_no == max_rounds
                available_tools = [] if is_final_round else tool_schemas

                raw = generate_local(messages, available_tools)

                calls, parse_error = parse_local_calls(raw)
                turn = {
                    "round": round_no,
                    "model_output": raw,
                    "calls": calls,
                    "results": [],
                    }
                trace["turns"].append(turn)
                
                if parse_error:
                    trace["status"] = parse_error
                    break
                if round_no == max_rounds and calls:
                    trace["status"] = "unexpected_final_tool_call"
                    break
            
                if not calls:
                    if rag_used:
                        answer, sources = parse_rag_response(raw, rag_sources)
                        trace["answer"] = answer
                        trace["sources"] = sources
                    else:
                        trace["answer"] = raw

                    trace["status"] = "complete"
                    break
                if trace["tool_call_count"] + len(calls) > max_tool_calls:
                    trace["status"] = "max_tool_calls"
                    break

                messages.append({"role": "assistant", "content": raw})

                for call in calls:
                    fingerprint = json.dumps(call, sort_keys=True)
                    if fingerprint in previous_requests:
                        trace["status"] = "repeated_call"
                        break

                    previous_requests.add(fingerprint)
                    trace["tool_call_count"] += 1

                    result = await execute_local_call(
                        call["name"],
                        call["arguments"],
                        tool_registry,
                        conversation_id=conversation_id)
                    
                    turn["results"].append(result)
                    
                    if call["name"] == RAG_TOOL_NAME and RAG_TOOL_NAME in tool_registry:
                        rag_used = True
                        _, rag_sources = record_retrieval(trace, "model", call["arguments"], result)

                    tool_result = prepare_tool_result(call["name"], result)

                    messages.append({
                        "role": "tool",
                        "name": call["name"],
                        "content": json.dumps(
                            tool_result,
                            ensure_ascii=False,
                            separators=(",", ":"),
                        ),
                    })
                if trace["status"] == "repeated_call":
                    break
    except Exception as exc:
        trace["status"] = "generation_or_runtime_error"
        trace["error"] = f"{type(exc).__name__}: {str(exc)}"[:500]
        if verbose:
            print(
                f"Local Qwen request failed: "
                f"{type(exc).__name__}"
            )
    finally:
        trace["elapsed_seconds"] = round(time.perf_counter() - started, 2)
    if verbose:
        print(
            f"Agent {MODEL_ID}: {trace['status']} "
            f"| tool calls: {trace['tool_call_count']}"
        )

        for turn in trace["turns"]:
            for call, result in zip(
                turn["calls"],
                turn["results"],
            ):
                print(
                    f"  {safe_tool_name(call['name'])}: "
                    f"{result.get('execution_time_ms', 0)} ms"
                )

        print(f"Total time: {trace['elapsed_seconds']} seconds")

        print_debug_details(
            trace,
            question=question,
            history=history,
            user_context=user_context,
        )

    return trace


def run_local_agent(
    question, max_rounds=3, max_tool_calls=3,
    verbose=True, conversation_id=None, history=None,
    user_context="", conversation_summary="", rag_mode="auto",
    image_observation="",
):
    """Synchronous entry point for the local Qwen agent."""

    return asyncio.run(
        _run_local_agent_async(
            question=question,
            max_rounds=max_rounds,
            max_tool_calls=max_tool_calls,
            verbose=verbose,
            conversation_id=conversation_id,
            history=history,
            user_context=user_context,
            conversation_summary=conversation_summary,
            rag_mode=rag_mode,
            image_observation=image_observation,
        )
    )
