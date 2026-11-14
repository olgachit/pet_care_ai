import streamlit as st
from components.user_form import render_user_form
from components.pet_form import add_pet_dialog, show_pet_card, edit_pet_dialog, remove_pet_dialog

from src.database.recommendation_service import get_recommendation_profile
from src.database.pets_service import get_user_pets

def load_pet_styles():
    st.markdown("""
        <style>
        /* Individual pet card */
        div[class*="st-key-my-pet-card-"] {
            background: #FFFFFF;
            border: 1.5px solid #E3E3E3;
            border-radius: 34px;
            padding: 20px;
            margin-top: 24px;
            margin-bottom: 24px;
            box-sizing: border-box;
        }
    
        /* Pet header */
        .my-pet-header {
            display: flex;
            align-items: center;
            gap: 24px;
        }
    
        /* Dog/cat avatar */
        .my-pet-avatar {
            width: 88px;
            height: 88px;
            min-width: 88px;
            border-radius: 50%;
            background: #F9DEDC;
            display: flex;
            justify-content: center;
            align-items: center;
        }
    
        .my-pet-avatar svg {
            width: 48px;
            height: 48px;
        }
    
        /* Name */
        .my-pet-info h2 {
            font-size: 25px;
            font-weight: 650;
            line-height: 1.2;
        }
    
        /* Breed, sex, age, weight */
        .my-pet-info p {
            color: #777777;
            font-size: 15px;
            margin: 0;
            line-height: 1.4;
        }
    
        /* Notes */
        .my-pet-notes {
            color: #707070;
            font-size: 17px;
            margin-top: 30px;
            margin-bottom: 32px;
            line-height: 1.5;
        }
    
        /* Add pet button */
        .st-key-my-pets-add button {
            background: #333333 !important;
            color: white !important;
            border: none !important;
            border-radius: 40px !important;
            min-height: 64px;
            font-size: 18px !important;
            padding: 12px 25px !important;
        }
    
        .st-key-my-pets-add button:hover {
            background: #555555 !important;
            color: white !important;
        }
    
        /* Empty state */
        .st-key-my-pets-empty {
            background: #FFFFFF;
            border: 1.5px solid #E5E5E5;
            border-radius: 34px;
            padding: 65px 30px;
            min-height: 450px;
            box-sizing: border-box;

            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            text-align: center;
        }
    
        .my-pets-empty-icon {
            font-size: 45px;
            margin-bottom: 20px;
            text-align: center;
            text-align: center;
        }
    
        .my-pets-empty-title {
            font-size: 30px;
            font-weight: 650;
            color: #333333;
            margin-bottom: 12px;
            text-align: center;
        }
    
        .my-pets-empty-description {
            color: #777777;
            font-size: 19px;
            line-height: 1.6;
            max-width: 650px;
            margin: 0 auto 30px auto;
            text-align: center;
        }

        .st-key-my-pets-empty .stButton {
            display: flex;
            justify-content: center;
            width: 100%;
        }
    
        .st-key-my-pets-empty .stButton button {
            background: #FFA096 !important;
            color: #333333 !important;
            border: none !important;
            border-radius: 40px !important;
            min-height: 58px;
            padding: 10px 30px !important;
            font-size: 18px !important;
        }
    
        </style>
    """, unsafe_allow_html=True)

def show_find_your_pet():
    user_id = st.session_state.get("user_id")

    if user_id is None:
        with st.container(key="login-required-message"):
            st.warning("Please log in to continue.")
        return

    # Check whether the questionnaire is completed
    profile = get_recommendation_profile(user_id)

    if profile is None:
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

        render_user_form(user_id=user_id)
        return

    pets = get_user_pets(user_id)

    # If the questionnaire is completed, show the user's pets
    load_pet_styles()
    st.markdown("""
        <div class="page-heading">
            <div class="input-label">MY PETS</div>
            <h1>The pets in your life</h1>
            <p>
                Saved profiles give the assistant context,
                so answers fit your pet instead of a generic
                dog or cat.
            </p>
        </div>
    """, unsafe_allow_html=True)

    # Add pet button
    _, add_col = st.columns([4, 1])

    with add_col:
        with st.container(key="my-pets-add"):
            if st.button(
                "＋  Add a pet",
                key="add_pet_button",
                use_container_width=True
            ):
                add_pet_dialog(user_id)

    if not pets:
        with st.container(key="my-pets-empty"):
            st.markdown("""
                <div class="my-pets-empty-icon">🐾</div>
                <div class="my-pets-empty-title">
                    No pets saved yet
                </div>
                <div class="my-pets-empty-description">
                    Add a profile by filling in the details,
                    or let the assistant ask you a few questions.
                </div>
            """, unsafe_allow_html=True)

            if st.button(
                "Add my first pet",
                key="first_pet_button",
                type="primary"
            ):
                add_pet_dialog(user_id)

    else:
        columns = st.columns(2, gap="medium")
        for index, pet in enumerate(pets):
            with columns[index % 2]:
                show_pet_card(pet)

        editing_pet_id = st.session_state.get("editing_pet_id")

        if editing_pet_id is not None:
            selected_pet = next(
                (
                    pet for pet in pets
                    if pet["id"] == editing_pet_id
                ),
                None
            )

            if selected_pet:
                edit_pet_dialog(user_id, selected_pet)
            else:
                st.session_state.pop("editing_pet_id", None)

        removing_pet_id = st.session_state.get("removing_pet_id")

        if removing_pet_id is not None:
            selected_pet = next(
                (
                    pet for pet in pets
                    if pet["id"] == removing_pet_id
                ),
                None
            )

            if selected_pet:
                remove_pet_dialog(user_id, selected_pet)
            else:
                st.session_state.pop("removing_pet_id", None)  

show_find_your_pet()