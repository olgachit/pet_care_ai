
import streamlit as st


def apply_global_styles():
    st.markdown("""
    <style>
        /* Main application */
        .stApp {
            background-color: #FFFDF9;
            color: #3F3F3F;
        }

        /* Main content area */
        .block-container {
            padding-top: 2rem;
            padding-bottom: 3rem;
            max-width: 1200px;
        }

        /* Sidebar */
        [data-testid="stSidebar"] {
            background-color: #F8DEC3;
        }

        /* Headings */
        h1, h2, h3 {
            color: #3F3F3F;
            font-family: sans-serif;
        }

        /* Buttons */
        .stButton > button {
            background-color: #F18B7E;
            color: white;
            border: none;
            border-radius: 12px;
            padding: 0.55rem 1.2rem;
            font-weight: 600;
        }

        .stButton > button:hover {
            background-color: #D48053;
            color: white;
            border: none;
        }

        /* Text inputs */
        .stTextInput input {
            border-radius: 10px;
        }

        /* Feature cards */
        .pet-card {
            background-color: #FFE4DD;
            padding: 1rem;
            border-radius: 16px;
            min-height: 90px;
            margin-bottom: 0.6rem;
        }

        .pet-card-blue {
            background-color: #DEEAEC;
        }

        .pet-card-yellow {
            background-color: #FFF2CC;
        }

        .pet-card-green {
            background-color: #97b8a5;
        }

    </style>
    """, unsafe_allow_html=True)
