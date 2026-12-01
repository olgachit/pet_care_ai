import streamlit as st
from langchain_huggingface import HuggingFaceEmbeddings

@st.cache_resource
def get_embeddings():
    return HuggingFaceEmbeddings(
        model_name="resources/all-MiniLM-L6-v2",
        model_kwargs={"local_files_only": True}
    )