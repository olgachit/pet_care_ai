import streamlit as st
from components.user_form import render_user_form

def show_find_your_pet():
    st.markdown("""
        <div class="page-heading">
            <div class="input-label">FIND YOUR PET</div>
            <h1>Which pet fits your lifestyle?</h1>
            <p>
                Answer a few questions and we will show you the best breed
                matches for your home, time and preferences.
            </p>
        </div>
    """, unsafe_allow_html=True)

    with st.container(key="input_card"):
        render_user_form()

show_find_your_pet()