import streamlit as st
from src.services.breed_service import BreedService
from components.calc_form import render_calc_form
from components.calc_result import render_recommendation_card

# Cache service instance in session state
if "breed_service" not in st.session_state:
    st.session_state.breed_service = BreedService()

def show_food_calculator():
    st.markdown("""
        <div class="page-heading">
            <div class="input-label">FOOD CALCULATOR</div>
            <h1>How much should they eat?</h1>
            <p>
                A daily starting point built from weight, age and activity —
                the same numbers a feeding chart is based on, tailored to
                your pet instead of a bag.
            </p>
        </div>
    """, unsafe_allow_html=True)

    # Application Layout
    left_col, right_col = st.columns([1, 1], gap="large")

    with left_col:
        with st.container(key="input_card"):
            form_data = render_calc_form(st.session_state.breed_service)

    with right_col:
        with st.container(key="result_card"):
            render_recommendation_card(form_data)

show_food_calculator()