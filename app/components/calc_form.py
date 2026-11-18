import streamlit as st
from src.services.breed_service import BreedService

def render_calc_form(breed_service: BreedService) -> dict:

    # Species Selector
    st.markdown('<div class="input-label">SPECIES</div>', unsafe_allow_html=True)
    species_display = st.pills(
        "SPECIES",
        options=["Dog", "Cat"],
        selection_mode="single",
        default="Dog",
        label_visibility="collapsed",
        key="input_species"
    )

    if species_display == "Dog":
        species = "dog"
    elif species_display == "Cat":
        species = "cat"
    else:
        species = "dog"  # Default to dog if neither is selected

    # Breed Mode Toggle
    st.markdown('<div class="input-label">SIZE</div>', unsafe_allow_html=True)
    size_mode = st.pills(
        "SIZE",
        options=["Enter weight", "Pick a breed"],
        selection_mode="single",
        default="Enter weight",
        label_visibility="collapsed",
        key="input_size_mode"
    )

    weight_kg = None

    if size_mode == "Enter weight":
        max_val = 60.0 if species == "dog" else 15.0
        weight_kg = st.slider(
            "kg · current weight",
            min_value=1.0,
            max_value=max_val,
            value=1.0,
            step=1.0,
            key="weight_slider"
        )
    else:
        try:
            available_breeds = breed_service.get_breeds(species)
            breed_names = sorted([b.name for b in available_breeds if b.name])

            selected_breed_name = st.selectbox(
                "Select or type breed name",
                options=breed_names,
                index=None,
                placeholder="Type to search breed...",
                key="breed_select"
            )

            if selected_breed_name:
                breed_info = breed_service.get_breed_info(species, selected_breed_name)
                if breed_info and hasattr(breed_info, "weight") and breed_info.weight and breed_info.weight.max_kg:
                    weight_kg = float(breed_info.weight.max_kg)
                    st.caption(f"Max weight calculated for **{selected_breed_name}**: **{weight_kg} kg**")
                else:
                    weight_kg = 10.0
                    st.caption("Weight unavailable for breed. Defaulting to 10.0 kg.")
        except Exception as e:
            st.error(f"Error loading breed data: {e}")

    # Age Selection
    st.markdown('<div class="input-label">AGE</div>', unsafe_allow_html=True)
    age_options = ["Puppy", "Adult", "Senior"] if species == "dog" else ["Kitten", "Adult", "Senior"]
    age = st.pills(
        "AGE",
        options=age_options,
        selection_mode="single",
        default="Adult",
        label_visibility="collapsed",
        key="input_age"
    )

    # Activity Level Selection
    st.markdown('<div class="input-label">ACTIVITY</div>', unsafe_allow_html=True)
    activity = st.pills(
        "ACTIVITY",
        options=["Low", "Moderate", "High"],
        selection_mode="single",
        default="Moderate",
        label_visibility="collapsed",
        key="input_activity"
    )

    return {
        "species": species,
        "weight_kg": weight_kg,
        "age": age,
        "activity": activity
    }