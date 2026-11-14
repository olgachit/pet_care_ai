import importlib
import threading

import streamlit as st


@st.cache_resource
def start_agent_preload():
    """Import agent modules once in the background."""

    def preload():
        try:
            importlib.import_module("src.agents.groq_setup")
            importlib.import_module("src.agents.groq_agent")
            print("PetCare AI agent modules preloaded.")

        except Exception as exc:
            print(f"Agent preload failed: {exc}")

    thread = threading.Thread(
        target=preload,
        daemon=True
    )
    thread.start()

    return thread
