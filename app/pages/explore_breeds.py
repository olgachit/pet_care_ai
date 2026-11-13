import streamlit as st
import string

from app.components.breed_component import render_breed_card
from src.services.breed_service import BreedService

def load_breed_styles():
    st.markdown("""
        <style>
        /* Breed card */
        .breed-card {
            background: white;
            border: 1.5px solid #E3E1DE;
            border-radius: 30px;
            overflow: hidden;
            margin-bottom: 10px;
            transition: transform 0.2s ease,
                        box-shadow 0.2s ease;
        }

        .breed-card:hover {
            transform: translateY(-4px);
            box-shadow: 0 10px 25px rgba(0,0,0,0.09);
        }

        /* Image */
        .image-wrapper {
            position: relative;
            width: 100%;
            aspect-ratio: 4 / 3;
            overflow: hidden;
        }

        .breed-image {
            width: 100%;
            height: 100%;
            object-fit: cover;
            object-position: center;
            display: block;
        }

        /* Species label */
        .species-chip {
            position: absolute;
            top: 18px;
            left: 18px;
            background: #FAF9F7;
            color: #333;
            border-radius: 999px;
            padding: 8px 18px;
            font-size: 13px;
            font-weight: 600;
        }

        /* Card information */
        .card-content {
            padding: 22px 24px 25px;
        }

        .title-row {
            display: flex;
            justify-content: space-between;
            align-items: center;
        }

        .breed-title {
            font-size: 24px;
            font-weight: 700;
            color: #353535;
        }

        .breed-arrow {
            font-size: 25px;
            color: #777;
        }

        .breed-subtitle {
            color: #777;
            font-size: 17px;
            margin-top: 12px;
            margin-bottom: 18px;
        }

        /* Tags */
        .tag-container {
            display: flex;
            flex-wrap: wrap;
            gap: 8px;
        }

        .tag {
            display: inline-block;
            background: #F7F5F3;
            border: 1px solid #E0DEDC;
            border-radius: 999px;
            padding: 7px 14px;
            color: #555;
            font-size: 14px;
        }

        /* Search input */
        div[data-testid="stTextInput"] input {
            border: 1px solid #DEDEDE;
        }

        /* Dialog */
        div[data-testid="stDialog"] > div {
            border-radius: 28px;
        }

        /* Top chips */
        .detail-chips {
            display: flex;
            flex-wrap: wrap;
            gap: 10px;
            margin-bottom: 25px;
        }

        .detail-chips span {
            background: #F7F5F3;
            border: 1px solid #E2E0DE;
            border-radius: 999px;
            padding: 8px 18px;
            color: #555;
            font-size: 14px;
        }

        /* Breed title */
        .detail-title {
            font-size: 42px;
            font-weight: 750;
            color: #333;
            margin-bottom: 12px;
        }

        .detail-description {
            font-size: 18px;
            line-height: 1.7;
            color: #777;
            margin-bottom: 35px;
        }

        /* Information cards */
        .detail-info-card {
            background: #FAF9F7;
            border: 1.5px solid #E5E2DF;
            border-radius: 24px;
            padding: 22px;
            min-height: 105px;
            margin-bottom: 15px;
        }

        .detail-info-label {
            font-size: 13px;
            letter-spacing: 2px;
            color: #888;
            margin-bottom: 12px;
        }

        .detail-info-value {
            font-size: 17px;
            color: #333;
            font-weight: 500;
        }

        /* Filter radio buttons */
        div[role="radiogroup"] {
            gap: 8px;
        }

        div[role="radiogroup"] label {
            background: white;
            border: 1px solid #DDD;
            border-radius: 999px;
            padding: 9px 23px;
            color: #555;
        }

        div[data-testid="stHorizontalBlock"] {
            gap: 20px;
        }

        /* Alphabet navigation */
        .alphabet-divider {
            border-top: 1px solid #E5E2DE;
            margin-top: 35px;
            margin-bottom: 20px;
        }

        .alphabet-heading {
            font-size: 11px;
            font-weight: 700;
            letter-spacing: 1.8px;
            color: #999;
            margin-bottom: 12px;
        }

        /* Compact horizontal letter navigation */
        div[data-testid="stRadio"] div[role="radiogroup"] {
            display: flex;
            flex-wrap: wrap;
            gap: 5px;
        }

        /* Individual letters */
        div[data-testid="stRadio"] div[role="radiogroup"] label {
            min-width: 32px;
            min-height: 32px;
            padding: 5px 9px;
            justify-content: center;
            border: 1px solid #E3E0DC;
            border-radius: 8px;
            background: white;
            color: #555;
            font-size: 13px;
        }

        /* Selected letter */
        div[data-testid="stRadio"] div[role="radiogroup"] label:has(input:checked) {
            background: #333;
            border-color: #333;
            color: white;
        }

        </style>
    """, unsafe_allow_html=True)

@st.cache_resource
def get_breed_service():
    return BreedService()

@st.cache_data(ttl=3600)
def load_all_breeds():
    service = get_breed_service()

    cats = service.get_breeds("cat")
    dogs = service.get_breeds("dog")

    return cats + dogs

def filter_breeds_by_letter(breeds, letter):
    return [
        breed for breed in breeds
        if breed.name.upper().startswith(letter)
    ]
    
def show_breed_explorer():
    st.markdown("""
            <div class="page-heading">
                <div class="page-heading-label">BREED LIBRARY</div>
                <h1>Get to know dogs and cats</h1>
                <p>
                    Temperament, energy, grooming and care notes for the breeds people ask about most.
                </p>
            </div>
        """, unsafe_allow_html=True)

    breeds = load_all_breeds()
    filter_col, search_col = st.columns([1.5, 1])

    with filter_col:
        species_filter = st.pills(
            "Species",
            ["All", "Dogs", "Cats"],
            label_visibility="collapsed",
            key="breed_species_filter"
        )

    with search_col:
        search = st.text_input(
            "Search breeds",
            placeholder="Search breeds",
            label_visibility="collapsed",
            key="breed_search"
        )

    # Filter breeds
    filtered_breeds = breeds

    if species_filter == "Dogs":
        filtered_breeds = [
            b for b in filtered_breeds
            if b.species.lower() == "dog"
        ]

    elif species_filter == "Cats":
        filtered_breeds = [
            b for b in filtered_breeds
            if b.species.lower() == "cat"
        ]

    if search:
        filtered_breeds = [
            b for b in filtered_breeds
            if search.casefold() in b.name.casefold()
        ]

    # Sort alphabetically
    filtered_breeds.sort(key=lambda b: b.name.casefold())
    available_letters = sorted({
        breed.name[0].upper()
        for breed in filtered_breeds
        if breed.name
    })

    if not available_letters:
        st.info("No breeds found.")
        return

    if (
        "selected_breed_letter" not in st.session_state
        or st.session_state.selected_breed_letter
        not in available_letters
    ):
        st.session_state.selected_breed_letter = available_letters[0]

    selected_letter = st.session_state.selected_breed_letter

    letter_breeds = filter_breeds_by_letter(
        filtered_breeds,
        selected_letter
    )

    st.markdown("<div style='height:25px'></div>",
                unsafe_allow_html=True)

    # Display breeds in two columns
    for i in range(0, len(letter_breeds), 2):
        col1, col2 = st.columns(2)

        with col1:
            breed = letter_breeds[i]
            if render_breed_card(breed):
                st.session_state["selected_breed_id"] = breed.external_id

        if i + 1 < len(letter_breeds):
            with col2:
                breed = letter_breeds[i + 1]
                if render_breed_card(breed):
                    st.session_state["selected_breed_id"] = breed.external_id

    st.markdown("""
        <div class="alphabet-divider"></div>
    """, unsafe_allow_html=True)

    selected_letter = st.radio(
        "Browse alphabetically",
        available_letters,
        horizontal=True,
        label_visibility="collapsed",
        key="selected_breed_letter"
    )

load_breed_styles()
show_breed_explorer()