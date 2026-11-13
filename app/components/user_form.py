from dbm import sqlite3

import streamlit as st
from src.database.recommendation_service import get_recommendation_profile, save_recommendation_profile, save_local_answers

questions = {
    "species": {
        "title": "Which pet are you open to?",
        "subtitle": "We will weigh dogs and cats against your answers.",
        "options": [
            {"label": "A dog", "description": "Walks, training, company", "value": "dog"},
            {"label": "A cat", "description": "Independent, quieter homes", "value": "cat"},
            {"label": "Either one", "description": "Show me the best of both", "value": "both"},
        ]
    },
    "home": {
        "title": "Where do you live?",
        "subtitle": "This helps us match pets suitable for your space.",
        "options": [
            {"label": "Apartment", "description": "No private outdoor space", "value": "apartment"},
            {"label": "Small house", "description": "Small yard", "value": "small_house"},
            {"label": "Large house", "description": "Garden or lots of room", "value": "large_house"},
        ]
    },
    "experience": {
        "title": "How much pet experience do you have?",
        "subtitle": "Experience can help with training and care.",
        "options": [
            {"label": "This would be my first", "description": "", "value": "first_time"},
            {"label": "I have had a pet before", "description": "", "value": "some_experience"},
            {"label": "I have lived with several", "description": "", "value": "experienced"},
        ]
    },
    "time": {
        "title": "How much time can you give each day?",
        "subtitle": "Walks, play and training together.",
        "options": [
            {"label": "Under 30 minutes", "description": "", "value": "under_30"},
            {"label": "30 to 60 minutes", "description": "", "value": "30_60"},
            {"label": "More than an hour", "description": "", "value": "over_60"},
        ]
    },
    "children": {
        "title": "Are there children under 10 at home?",
        "subtitle": "Some pets are better suited for families.",
        "options": [
            {"label": "Yes",  "description": "", "value": "1"},
            {"label": "No", "description": "", "value": "0"},
        ]
    },
    "other_pets": {
        "title": "Are there other pets at home?",
        "subtitle": "Some pets are better suited for multi-pet households.",
        "options": [
            {"label": "Yes", "description": "", "value": "1"},
            {"label": "No", "description": "", "value": "0"},
        ]
    }
}

answer_keys = ["species", "home", "time", "children", "other_pets", "experience"]

def load_saved_answers(user_id):
    profile = get_recommendation_profile(user_id)

    if profile is None:
        return

    st.session_state["species"] = profile["preferred_species"]
    st.session_state["home"] = profile["home_type"]
    st.session_state["time"] = profile["daily_care_time"]
    st.session_state["children"] = str(profile["has_children"])
    st.session_state["other_pets"] = str(profile["has_other_pets"])
    st.session_state["experience"] = profile["experience_level"]

def question_card(question_key, question):

    with st.container(key=f"preference_card_{question_key}"):
        st.markdown(
            f'<div class="question-title">{question["title"]}</div>',
            unsafe_allow_html=True
        )

        if question["subtitle"]:
            st.markdown(
                f'<div class="question-description">'
                f'{question["subtitle"]}</div>',
                unsafe_allow_html=True
            )

        options = question["options"]
        values = [option["value"] for option in options]
        labels = {
            option["value"]: option["label"]
            for option in options
        }
        captions = [
            option["description"]
            for option in options
        ]

        st.radio(
            label=question["title"],
            options=values,
            format_func=lambda value: labels[value],
            captions=captions,
            index=None,
            key=question_key,
            label_visibility="collapsed"
        )

def render_user_form(user_id=None):
    editing = st.session_state.get("editing_preferences", False)
    if st.session_state.get("clear_answers", False):

        for key in answer_keys:
            st.session_state[key] = None

        st.session_state.clear_answers = False

    left_column, right_column = st.columns(2, gap="medium")
    with left_column:
        question_card("species", questions["species"])
    with right_column:
        question_card("home", questions["home"])

    left_column, right_column = st.columns(2, gap="medium")
    with left_column:
        question_card("time", questions["time"])
    with right_column:
        question_card("experience", questions["experience"])

    left_column, right_column = st.columns(2, gap="medium")
    with left_column:
        question_card("other_pets", questions["other_pets"])
    with right_column:
        question_card("children", questions["children"])

    answered = sum(
        st.session_state.get(key) is not None
        for key in answer_keys
    )

    total = len(answer_keys)

    st.markdown("<br>", unsafe_allow_html=True)

    save_col, counter_col, clear_col = st.columns([1, 1, 1])

    with save_col:
        button_text = "Save changes" if editing else "Save answers"
        save_clicked = st.button(
            button_text,
            type="primary",
            use_container_width=False,
            key="save_answers"
        )

    with counter_col:
        st.markdown(
            f'<div class="answer-counter">'
            f'{answered} / {total} answered'
            f'</div>',
            unsafe_allow_html=True
        )

    clear_clicked = False
    cancel_clicked = False

    if editing:
        with clear_col:
            cancel_clicked = st.button(
                "Cancel",
                type="primary",
                use_container_width=False,
                key="cancel_preferences"
            )
    else:
        with clear_col:
            clear_clicked = st.button(
                "⟲ Clear answers",
                type="tertiary",
                key="clear_button"
            )

    if clear_clicked:
        st.session_state.clear_answers = True
        st.rerun()

    if cancel_clicked:
        st.session_state["editing_preferences"] = False
        st.session_state["preferences_loaded"] = False
        st.rerun()

    if save_clicked:
        if answered != total:
            st.warning("Please answer all questions before saving.")

        elif user_id is None:
            st.error(
                "You must be logged in to save your preferences."
            )

        else:
            answers = {
                key: st.session_state[key]
                for key in answer_keys
            }

            try:
                save_local_answers(user_id, answers)
                save_recommendation_profile(user_id, answers)
                st.success("Your preferences have been saved!")
                st.session_state["editing_preferences"] = False
                st.session_state["preferences_loaded"] = False

            except (sqlite3.Error, OSError) as error:
                st.error(f"Could not save your preferences: {error}")

            st.rerun()