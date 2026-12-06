import importlib
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed

import streamlit as st


def _preload_agent_and_breeds():
    """Warm independent resources in the background."""

    def preload_groq():
        try:
            importlib.import_module("src.direct_agents.groq_setup")
            importlib.import_module("src.direct_agents.groq_agent")
            print("Groq module preloaded.")
        except Exception as exc:
            print(f"Groq preload failed: {exc}")

    def preload_qwen():
        try:
            import torch

            if not torch.cuda.is_available():
                print("Local Qwen preload skipped: CUDA GPU unavailable.")
                return

            from src.direct_agents.qwen import load_qwen_model

            print("Starting Local Qwen preload...")
            load_qwen_model()
        except Exception as exc:
            print(f"Local Qwen preload failed: {type(exc).__name__}: {exc}")

    def preload_embeddings():
        try:
            from src.rag.embeddings.embedding_provider import get_embeddings

            get_embeddings()
            print("Embedding model preloaded.")
        except Exception as exc:
            print(f"Embedding preload failed: {exc}")

    from src.providers.cached_breed_provider import DEFAULT_CACHED_PROVIDERS

    # Phase 1: Warm breed caches first.
    with ThreadPoolExecutor(max_workers=2) as pool:
        breed_tasks = {
            pool.submit(provider.get_breeds): species
            for species, provider in DEFAULT_CACHED_PROVIDERS.items()
        }

        for future in as_completed(breed_tasks):
            species = breed_tasks[future]
            try:
                result = future.result()
                print(f"{species} breed cache ready: {len(result)} records.")
            except Exception as exc:
                print(f"{species} breed cache preload failed: {exc}")

    # Phase 2: Warm the agents and embedding model after breed-cache attempts finish.
    with ThreadPoolExecutor(max_workers=3) as pool:
        tasks = {
            pool.submit(preload_groq): "Groq",
            pool.submit(preload_qwen): "Local Qwen",
            pool.submit(preload_embeddings): "Embeddings",
        }

        for future in as_completed(tasks):
            resource = tasks[future]
            try:
                future.result()
            except Exception as exc:
                print(f"{resource} preload failed: {exc}")


@st.cache_resource
def start_agent_preload():
    """Start one background warmup per Streamlit process/cache lifetime."""

    thread = threading.Thread(
        target=_preload_agent_and_breeds,
        daemon=True
    )
    thread.start()

    return thread
