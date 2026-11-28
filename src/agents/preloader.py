import importlib
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from time import perf_counter

import streamlit as st


def _preload_agent_and_breeds():
    """Warm independent resources without blocking the page or each other."""
    # Load Groq in the background.
    try:
        importlib.import_module("src.agents.groq_setup")
        importlib.import_module("src.agents.groq_agent")
        print("PetCare AI agent modules preloaded.")
    except Exception as exc:
        print(f"Agent preload failed: {exc}")

    from src.providers.cached_breed_provider import DEFAULT_CACHED_PROVIDERS

    started = perf_counter()
    with ThreadPoolExecutor(max_workers=2) as pool:
        pending = {pool.submit(provider.get_breeds): species
                   for species, provider in DEFAULT_CACHED_PROVIDERS.items()}
        for future in as_completed(pending):
            species = pending[future]
            try:
                count = len(future.result())
                print(f"Breed cache ready: {species}, {count} records ({perf_counter() - started:.2f}s since warmup start)")
            except Exception as exc:
                print(f"Breed preload failed ({species}): {exc}")

    # Load Local Qwen in the background.
        try:
            from src.agents.qwen import load_qwen_model
    
            print("Starting Local Qwen preload...")
            load_qwen_model()
        except Exception as exc:
            print(f"Local Qwen preload failed: {type(exc).__name__}: {exc}")


@st.cache_resource
def start_agent_preload():
    """Start one background warmup per Streamlit process/cache lifetime."""

    thread = threading.Thread(
        target=_preload_agent_and_breeds,
        daemon=True
    )
    thread.start()

    return thread
