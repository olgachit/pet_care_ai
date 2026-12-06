"""Compare PetCare's Groq agent and A2A Concierge on fresh questions."""

import argparse
import asyncio
import json
import math
import re
import sys
from contextlib import redirect_stdout
from datetime import datetime, timezone
from functools import partial
from io import StringIO
from pathlib import Path
from time import perf_counter, sleep
from unittest.mock import patch
from uuid import uuid4


EVALUATION_DIR = Path(__file__).resolve().parent
MODEL_ID = "qwen/qwen3.8-27b"
LIMITS = {"max_rounds": 3, "max_tool_calls": 3}


def _error(exc):
    return f"{type(exc).__name__}: {exc}"


def _configure_multi(settings):
    from src.a2a.deep_agents import concierge
    from src.a2a.shared.config import AGENT_PORTS, HOST

    def observe_model(*args, **kwargs):
        model = create_model(*args, **kwargs)
        settings.update(
            reasoning_effort=model.reasoning_effort,
            reasoning_format=model.reasoning_format,
            temperature=model.temperature,
            max_completion_tokens=model.model_kwargs.get("max_completion_tokens"),
            client_timeout_seconds=model.request_timeout,
            client_max_retries=model.max_retries,
        )
        return model

    settings["specialist_endpoints"] = {
        name: f"http://{HOST}:{port}/" for name, port in AGENT_PORTS.items()
    }
    create_model = concierge.create_deep_agent_model
    with patch.object(concierge, "create_deep_agent_model", observe_model):
        return concierge.create_petcare_concierge(model_name=MODEL_ID)


def _configure_single(settings, effort):
    from src.direct_agents.groq_agent import run_groq_agent
    from src.direct_agents.groq_setup import GROQ_CLIENT

    settings.update(
        reasoning_effort=effort,
        reasoning_format="hidden",
        temperature=None,
        max_completion_tokens={"tool_turn": 600, "final_turn": 2000},
        client_timeout_seconds=GROQ_CLIENT.timeout,
        client_max_retries=GROQ_CLIENT.max_retries,
    )
    return partial(
        run_groq_agent, client=GROQ_CLIENT, model_id=MODEL_ID,
        reasoning_effort=effort, rag_mode="auto", verbose=False, **LIMITS,
    )


def _source_urls(value):
    return list(dict.fromkeys(
        url.rstrip(".,;:") for url in re.findall(r"https?://[^\s<>\"'\]\)]+", str(value))
    ))


def _run_single(agent, question, result):
    trace = agent(question=question, history=[], conversation_id=None)
    calls = [call for turn in trace["turns"] for call in turn["calls"]]
    outputs = [output for turn in trace["turns"] for output in turn["results"]]
    result.update(
        answer=trace["answer"], status=trace["status"], error=trace.get("error"),
        sources={
            "selected": trace["sources"],
            "answer_urls": _source_urls(trace["answer"]),
            "tool_result_urls": _source_urls(outputs),
        },
        tool_calls=calls,
        tool_results=outputs,
        agent_trace=trace,
    )


def _record_messages(messages, result):
    calls = result["tool_calls"]
    outputs = result["tool_results"]
    for message in messages:
        if message.type == "ai":
            calls.extend(message.tool_calls)
            calls.extend(message.invalid_tool_calls)
            if message.text:
                result.setdefault("assistant_messages", []).append(str(message.text))
        elif message.type == "tool":
            outputs.append({
                "name": message.name, "tool_call_id": message.tool_call_id,
                "status": message.status, "content": message.content,
                "artifact": message.artifact,
            })

    outputs_by_id = {output["tool_call_id"]: output for output in outputs}
    for call in calls:
        arguments = call.get("args")
        if (call["name"] == "task" and isinstance(arguments, dict)
                and arguments.get("subagent_type") == "reviewer"):
            output = outputs_by_id.get(call.get("id"))
            result["reviewer_calls"].append({
                "tool_call_id": call.get("id"),
                "status": output["status"] if output else "attempted",
            })

    last = messages[-1] if messages else None
    finish_reason = None
    if last is not None and last.type == "ai":
        finish_reason = last.response_metadata.get("finish_reason")
        result["finish_reason"] = finish_reason
        text = last.text
        result["answer"] = text or None

    if finish_reason == "length":
        result["status"] = "truncated_answer"
    elif last is not None and last.type == "ai":
        if last.tool_calls or last.invalid_tool_calls or finish_reason not in (None, "stop"):
            result["status"] = "incomplete_response"
        else:
            result["status"] = "final_answer" if result["answer"] else "empty_answer"
    else:
        result["status"] = "incomplete_response"

    result["sources"] = {
        "answer_urls": _source_urls(result["answer"]),
        "tool_result_urls": _source_urls(
            outputs + [call.get("result") for call in result["specialist_calls"]]
        ),
    }


async def _run_multi(agent, question, result):
    from src.a2a.deep_agents import a2a_execution

    consult = a2a_execution._consult_specialist

    async def observe_specialist(specialist, action, arguments):
        call = {
            "specialist": specialist, "action": action, "arguments": arguments,
            "status": "attempted", "task_id": None,
        }
        result["specialist_calls"].append(call)
        started = perf_counter()
        try:
            output = await consult(specialist, action, arguments)
            call.update(result=output, task_id=output.get("task_id"))
            try:
                payload = json.loads(output["text"])
            except json.JSONDecodeError:
                payload = None
            if isinstance(payload, dict) and payload.get("error"):
                call.update(status="failed", error=payload["error"])
            else:
                call["status"] = "success"
            return output
        except Exception as exc:
            call.update(status="failed", error=_error(exc))
            # The A2A client exposes failed task IDs in its exception message.
            failed_task = re.fullmatch(r"Task (.+): TASK_STATE_\w+", str(exc))
            if failed_task:
                call["task_id"] = failed_task[1]
            raise
        finally:
            call["elapsed_seconds"] = round(perf_counter() - started, 3)

    messages = []
    try:
        with patch.object(a2a_execution, "_consult_specialist", observe_specialist):
            # State snapshots retain completed messages if a later graph step fails.
            async for state in agent.astream(
                {"messages": [{"role": "user", "content": question}]},
                config={"configurable": {"thread_id": uuid4().hex}},
                stream_mode="values",
            ):
                messages = state.get("messages", [])
    finally:
        _record_messages(messages, result)


def _save_report(path, report):
    temporary_path = path.with_suffix(".tmp")
    temporary_path.write_text(
        json.dumps(report, ensure_ascii=False, indent=2, default=str) + "\n",
        encoding="utf-8",
    )
    temporary_path.replace(path)


def _load_questions():
    return json.loads((EVALUATION_DIR / "multi_agent_questions.json").read_text(encoding="utf-8"))


def run_evaluation(question_id=None, cooldown=0):
    """Run each selected comparison once and return the report path."""
    questions = [item for item in _load_questions() if question_id in (None, item["id"])]
    if not questions:
        raise ValueError(f"Unknown question ID {question_id!r}.")
    if not math.isfinite(cooldown) or cooldown < 0:
        raise ValueError("Cooldown must be a finite, non-negative number of seconds.")

    started_at = datetime.now(timezone.utc)
    configurations = {
        "single_agent": {
            "model_id": MODEL_ID, "rag_mode": "auto", **LIMITS,
            "reasoning_effort": "medium",
            "rate_limit_retry": "One built-in retry per Groq turn on HTTP 429",
        },
        "multi_agent": {
            "model_id": MODEL_ID, "retrieval": "A2A specialist tools",
            "reviewer": "Deep Agents forked subagent",
        },
    }
    report = {
        "started_at_utc": started_at.isoformat(),
        "cooldown_seconds": cooldown,
        "configurations": configurations,
        "evaluation_questions": questions,
        "results": [],
    }
    output_dir = EVALUATION_DIR / "results"
    output_dir.mkdir(parents=True, exist_ok=True)
    timestamp = started_at.strftime("%Y%m%dT%H%M%SZ")
    path = output_dir / f"multi_agent_{timestamp}_{uuid4().hex}.json"
    _save_report(path, report)
    print(f"Report: {path}", flush=True)

    agents = {}
    try:
        agents["multi_agent"] = _configure_multi(configurations["multi_agent"])
    except Exception as exc:
        configurations["multi_agent"]["setup_error"] = _error(exc)
    effort = configurations["multi_agent"].get("reasoning_effort") or "medium"
    try:
        agents["single_agent"] = _configure_single(configurations["single_agent"], effort)
    except Exception as exc:
        configurations["single_agent"]["setup_error"] = _error(exc)
    _save_report(path, report)

    previous_request = False
    for item in questions:
        for name, settings in configurations.items():
            agent = agents.get(name)
            if agent is not None and previous_request and cooldown:
                sleep(cooldown)
            result = {
                "question_id": item["id"], "configuration": name, "status": "running",
                "answer": None, "error": None, "sources": {},
                "tool_calls": [], "tool_results": [], "specialist_calls": [], "reviewer_calls": [],
            }
            report["results"].append(result)
            _save_report(path, report)
            print(f"{item['id']} {name} ...", flush=True)
            started = perf_counter()
            request_stdout = StringIO()
            try:
                if agent is None:
                    result.update(status="setup_error", error=settings["setup_error"])
                else:
                    previous_request = True
                    with redirect_stdout(request_stdout):
                        if name == "single_agent":
                            _run_single(agent, item["question"], result)
                        else:
                            asyncio.run(_run_multi(agent, item["question"], result))
            except KeyboardInterrupt:
                result.update(status="interrupted", error="KeyboardInterrupt")
                raise
            except Exception as exc:
                result.update(status="execution_error", error=_error(exc))
            finally:
                if request_stdout.getvalue():
                    result["stdout"] = request_stdout.getvalue()
                result["elapsed_seconds"] = round(perf_counter() - started, 3)
                _save_report(path, report)
            print(f"  {result['status']} ({result['elapsed_seconds']:.3f}s)", flush=True)

    return path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--question", choices=[item["id"] for item in _load_questions()])
    parser.add_argument("--cooldown", type=float, default=0, metavar="SECONDS",
                        help="Wait between requests (default: 0)")
    args = parser.parse_args()
    if not math.isfinite(args.cooldown) or args.cooldown < 0:
        parser.error("--cooldown must be a finite, non-negative number of seconds")
    sys.path.insert(0, str(EVALUATION_DIR.parent))
    path = run_evaluation(args.question, args.cooldown)
    print(f"Results saved to {path}")


if __name__ == "__main__":
    main()
