import streamlit as st
from components.user_form import load_saved_answers, render_user_form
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
            border-radius: 30px;
            padding: 0px;
            margin-top: 24px;
            margin-bottom: 24px;
            overflow: hidden;
            box-sizing: border-box;
        }

        div[class*="st-key-my-pet-card-"] > div {
            gap: 0;
        }
    
        /* Pet header */
        .my-pet-header {
            background: #FFF5D9;
            min-height: 145px;
            padding: 24px 32px;
            display: flex;
            align-items: center;
            gap: 20px;
            box-sizing: border-box;
        }
    
        /* Dog/cat avatar */
        .my-pet-avatar {
            width: 100px;
            height: 100px;
            min-width: 100px;
            border-radius: 50%;
            background: #FFFFFF;
            display: flex;
            justify-content: center;
            align-items: center;
        }

        .my-pet-avatar-inner {
            width: 88px;
            height: 88px;

            border-radius: 50%;
            background: #FFE9AA;

            display: flex;
            align-items: center;
            justify-content: center;
        }
    
        .my-pet-avatar svg {
            width: 44px;
            height: 44px;
            object-fit: cover;
        }
    
        /* Details */
        .my-pet-info {
            display: flex;
            flex-direction: column;
            align-items: flex-start;
            gap: 7px;
        }

        .my-pet-info h2 {
            font-size: 23px;
            font-weight: 650;
            line-height: 1.1;
            margin: 0;
        }
    
        .my-pet-species {
            display: inline-block;
            background: #FFFFFF;
            color: #888888;
            font-size: 14px;
            letter-spacing: 2px;
            padding: 5px 17px;
            border-radius: 30px;
        }

        .my-pet-content {
            padding: 28px 32px 8px;
            box-sizing: border-box;
        }

        /* metadata pills */

        .my-pet-meta {
            display: flex;
            align-items: center;
            flex-wrap: wrap;
            gap: 9px;

            margin-bottom: 18px;
        }

        .my-pet-tag {
            display: inline-block;

            background: #F5F4F3;
            color: #707070;

            font-size: 15px;
            font-weight: 400;

            padding: 9px 16px;
            border-radius: 35px;

            white-space: nowrap;
        }
    
        /* Notes */
        .my-pet-notes {
            background: #FAF9F8;
            color: #707070;
            font-size: 17px;
            line-height: 1.5;
            padding: 14px 20px;
            border-radius: 25px;
            min-height: 60px;
            box-sizing: border-box;
            display: flex;
            align-items: center;

            overflow-wrap: anywhere;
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

        /* button spacing */
        div[class*="st-key-my-pet-card-"]
        div[data-testid="stHorizontalBlock"] {

            padding: 14px 32px 22px;
            align-items: center;
        }
        </style>
    """, unsafe_allow_html=True)

def load_user_form_styles():
    st.markdown("""
        <style>
        /* Question containers */
        div[data-testid="stVerticalBlockBorderWrapper"] {
            border: 1px solid #E5E5E5;
            border-radius: 32px;
            background-color: #FFFFFF;
            padding: 24px;
        }
        
        .question-title {
            font-size: 22px;
            font-weight: 500;
            color: #383838;
            margin-bottom: 5px;
        }
        
        .question-description {
            font-size: 16px;
            color: #777777;
            margin-bottom: 20px;
        }
        
        /* Radio option cards */
        div[role="radiogroup"] {
            gap: 10px;
        }
        
        div[role="radiogroup"] label {
            border: 1px solid #E7E7E7;
            border-radius: 20px;
            padding: 13px 18px;
            background-color: #FFFFFF;
            transition: all 0.2s ease;
        }
        
        div[role="radiogroup"] label:hover {
            border-color: #F18B7E;
            background-color: #FAF9F7;
        }
        
        div[role="radiogroup"] label:has(input:checked) {
            border-color: #F18B7E;
        }
        
        div[role="radiogroup"] label > div:first-child {
            align-self: flex-start;
        }

        .answer-counter {
            color: #3F3F3F;
            font-size: 15px;
            text-align: center;
            padding-top: 12px;
        }
        
        div[class*="preference_card_"] {
            background: #FFFFFF;
            border: 1px solid #E7E5E4;
            border-radius: 40px;
            overflow: hidden;
        }
        
        div[class*="preference_card_"] {
            padding: 30px 36px;
            min-height: 200px;
        }

        /* Edit preferences button */
        .st-key-my-pets-preferences button {
            background: #FFFFFF !important;
            color: #333333 !important;
            border: 1.5px solid #D6D3D1 !important;
            border-radius: 40px !important;
            min-height: 64px;
            font-size: 18px !important;
            padding: 12px 25px !important;
        }

        .st-key-my-pets-preferences button:hover {
            background: #F8F6F3 !important;
            border-color: #AAAAAA !important;
        }
        </style>
    """, unsafe_allow_html=True)

def show_find_your_pet():
    load_user_form_styles()
    user_id = st.session_state.get("user_id")

    if user_id is None:
        with st.container(key="login-required-message"):
            st.warning("Please log in to access this feature!")
        return

    # Check whether the questionnaire is completed
    profile = get_recommendation_profile(user_id)

    # If the user is editing preferences
    if st.session_state.get("editing_preferences", False):
        if not st.session_state.get("preferences_loaded", False):
            load_saved_answers(user_id)
            st.session_state["preferences_loaded"] = True
            
        st.markdown("""
            <div class="page-heading">
                <div class="page-heading-label">EDIT PREFERENCES</div>
                <h1>Update your preferences</h1>
                <p>
                    Change your answers to get recommendations
                    that better match your lifestyle.
                </p>
            </div>
        """, unsafe_allow_html=True)

        render_user_form(user_id=user_id)
        return

    if profile is None:
        st.markdown("""
            <div class="page-heading">
                <div class="page-heading-label">FIND YOUR PET</div>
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
            <div class="page-heading-label">MY PETS</div>
            <h1>The pets in your life</h1>
            <p>
                Saved profiles give the assistant context,
                so answers fit your pet instead of a generic
                dog or cat.
            </p>
        </div>
    """, unsafe_allow_html=True)

    # Edit preferences, Add pet button
    _, preferences_col, add_col = st.columns([3, 1.7, 1])

    with preferences_col:
        with st.container(key="my-pets-preferences"):
            if st.button(
                "Edit preferences",
                icon=":material/tune:",
                key="edit_preferences_button",
                use_container_width=True
            ):
                st.session_state["editing_preferences"] = True
                st.session_state["preferences_loaded"] = False
                st.rerun()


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