"""Run independent RAG-on/off pairs from the project root or a notebook."""

import argparse
import json
import os
import platform
import sys
from datetime import datetime, timezone
from functools import partial
from pathlib import Path
from time import perf_counter
from uuid import uuid4


EVALUATION_DIR = Path(__file__).resolve().parent
BACKENDS = ("groq", "qwen")
AGENT_LIMITS = {"max_rounds": 3, "max_tool_calls": 3}


def _configure_backend(backend, model_config):
    """Load only the selected backend and record its current configuration."""
    if backend == "groq":
        from src.direct_agents.groq_setup import GROQ_CLIENT, MODEL_ID, REASONING_EFFORT
        from src.direct_agents.groq_agent import run_groq_agent

        model_config.update(
            model_id=MODEL_ID,
            max_completion_tokens={"tool_turn": 600, "final_turn": 2000},
            client_timeout_seconds=GROQ_CLIENT.timeout,
            client_max_retries=GROQ_CLIENT.max_retries,
        )
        if MODEL_ID == "qwen/qwen3.8-27b":
            model_config.update(reasoning_effort=REASONING_EFFORT, reasoning_format="hidden")
        return partial(
            run_groq_agent, client=GROQ_CLIENT, model_id=MODEL_ID,
            reasoning_effort=REASONING_EFFORT,
        )

    from src.direct_agents.qwen import MODEL_DIR, MODEL_ID, load_qwen_model
    from src.direct_agents.qwen_local_agent import run_local_agent

    model_config.update(
        model_id=MODEL_ID,
        model_directory=str(MODEL_DIR),
        max_new_tokens=700,
        do_sample=False,
        enable_thinking=False,
        quantization="4-bit NF4 with double quantization",
        compute_dtype="float16",
    )
    model, _, _ = load_qwen_model()
    model_config["device"] = str(model.device)
    return run_local_agent


def _run_request(agent, question, rag_mode, setup_error):
    started = perf_counter()
    if setup_error is not None:
        trace = {"status": "setup_error", "error": setup_error}
    else:
        try:
            trace = agent(
                question=question,
                rag_mode=rag_mode,
                history=[],
                conversation_id=None,
                verbose=False,
                **AGENT_LIMITS,
            )
        except Exception as exc:
            trace = {"status": "execution_error", "error": f"{type(exc).__name__}: {exc}"}

    return {
        "rag_mode": rag_mode,
        "answer": trace.get("answer"),
        "retrieval_attempted": trace.get("retrieval_attempted", False),
        "retrieved_context_supplied": trace.get("retrieved_context_supplied", False),
        "retrievals": trace.get("retrievals", []),
        "selected_sources": trace.get("sources", []),
        "elapsed_seconds": round(perf_counter() - started, 3),
        "agent_elapsed_seconds": trace.get("elapsed_seconds"),
        "status": trace["status"],
        "error": trace.get("error"),
    }


def run_evaluation(backend="groq", question_id=None, results_dir=None):
    """Run on/off pairs and return the path to the saved JSON result.

    From Colab, import this function from the project root and call it with
    backend="groq" or backend="qwen". A question ID limits the run to one pair.
    """
    if backend not in BACKENDS:
        raise ValueError(f"Unknown backend {backend!r}. Choose from {', '.join(BACKENDS)}.")

    questions = json.loads((EVALUATION_DIR / "rag_questions.json").read_text(encoding="utf-8"))
    if question_id is not None:
        questions = [question for question in questions if question["id"] == question_id]
        if not questions:
            raise ValueError(f"Unknown question ID {question_id!r}.")

    started_at = datetime.now(timezone.utc)
    environment = {
        "runtime": "colab" if "google.colab" in sys.modules or os.getenv("COLAB_RELEASE_TAG") else "local",
        "platform": platform.platform(),
        "python_version": platform.python_version(),
    }
    model_config = {"model_id": None, **AGENT_LIMITS}
    agent = setup_error = None
    try:
        agent = _configure_backend(backend, model_config)
    except Exception as exc:
        setup_error = f"{type(exc).__name__}: {exc}"

    report = {
        "started_at_utc": started_at.isoformat(),
        "backend": backend,
        "execution_environment": environment,
        "model_config": model_config,
        "retrieval_config": {
            "tool": "search_pet_docs",
            "embedding_model": "resources/all-MiniLM-L6-v2",
            "embedding_local_files_only": True,
            "vector_store": "Chroma",
            "persist_directory": "resources/chroma_pet_care_db",
            "collection": "pet_care_information",
            "prefetch_multi_document": False,
            "prefetch_k": 3,
            "external_resource_search": False,
        },
        "results": [],
    }
    for question in questions:
        for rag_mode in ("on", "off"):
            result = _run_request(agent, question["question"], rag_mode, setup_error)
            report["results"].append({
                **result,
                "question_id": question["id"],
                "question": question["question"],
                "model_id": model_config["model_id"],
            })

    output_dir = Path(results_dir) if results_dir is not None else EVALUATION_DIR / "results"
    output_dir.mkdir(parents=True, exist_ok=True)
    timestamp = started_at.strftime("%Y%m%dT%H%M%SZ")
    output_path = output_dir / f"rag_{backend}_{timestamp}_{uuid4().hex}.json"
    with output_path.open("x", encoding="utf-8") as file:
        json.dump(report, file, ensure_ascii=False, indent=2)
        file.write("\n")
    return output_path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--backend", choices=BACKENDS, required=True)
    parser.add_argument("--question", metavar="ID", help="Run only this question ID")
    args = parser.parse_args()
    try:
        output_path = run_evaluation(args.backend, args.question)
    except ValueError as exc:
        parser.error(str(exc))
    print(f"Results saved to {output_path}")


if __name__ == "__main__":
    main()