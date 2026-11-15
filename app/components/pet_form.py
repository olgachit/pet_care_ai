import streamlit as st
from datetime import date, datetime
import html

from app.components.icons import get_icon
from src.database.pets_service import save_pet, delete_pet, update_pet

@st.dialog("Add a pet", width="medium", on_dismiss="rerun")
def add_pet_dialog(user_id):
    st.markdown(
        "Fill in what you know — you can always update it later."
    )

    with st.form("add_pet_form"):
        name = st.text_input(
            "Name",
            placeholder="Luna"
        )

        col1, col2 = st.columns(2)

        with col1:
            species = st.selectbox(
                "Species",
                ["dog", "cat"],
                format_func=lambda x: x.capitalize()
            )

        with col2:
            sex = st.selectbox(
                "Sex",
                ["not_set", "male", "female"],
                format_func=lambda x: {
                    "not_set": "Not set",
                    "male": "Male",
                    "female": "Female"
                }[x]
            )

        breed = st.text_input(
            "Breed",
            placeholder="e.g. Border Collie, Siamese, etc."
        )

        col1, col2 = st.columns(2)
        with col1:
            date_of_birth = st.date_input(
                "Date of birth",
                value=None,
            )
        with col2:
            weight = st.number_input(
                "Weight (kg)",
                min_value=0.0,
                max_value=300.0,
                value=None,
                step=0.1,
                placeholder="18"
            )

        age_estimated = st.checkbox(
            "Age is estimated"
        )
        notes = st.text_area(
            "Notes",
            placeholder=(
                "Sensitive stomach, loves the park, "
                "nervous around loud noises..."
            ),
            height=120
        )

        col1, col2 = st.columns([3, 1])
        with col1:
            save_clicked = st.form_submit_button(
                "Save pet",
                type="primary",
                use_container_width=True
            )
        with col2:
            cancel_clicked = st.form_submit_button(
                "Cancel",
                use_container_width=True
            )

        if cancel_clicked:
            st.rerun()

        if save_clicked:
            if not name.strip():
                st.error("Please enter your pet's name.")

            else:
                pet_data = {
                    "name": name.strip(),
                    "species": species,
                    "sex": sex,
                    "breed": breed.strip() or None,
                    "date_of_birth": date_of_birth if date_of_birth is not None else None,
                    "age_estimated": age_estimated,
                    "weight_kg": float(weight) if weight is not None else None,
                    "notes": notes.strip() or None
                }

                try:
                    save_pet(user_id, pet_data)
                    st.session_state["pet_saved"] = True
                    st.rerun()

                except Exception as error:
                    st.error(f"Could not save pet: {error}")

@st.dialog("Edit pet", width="medium", on_dismiss=lambda: st.session_state.pop("editing_pet_id", None))
def edit_pet_dialog(user_id, pet):

    pet_id = pet["id"]

    st.markdown(
        "Update your pet's information below."
    )

    # Convert saved date string into a Python date
    saved_dob = pet.get("date_of_birth")

    if isinstance(saved_dob, str) and saved_dob:
        saved_dob = date.fromisoformat(saved_dob[:10])

    elif not saved_dob:
        saved_dob = None

    with st.form(f"edit_pet_form_{pet_id}"):
        name = st.text_input(
            "Name",
            value=pet.get("name") or ""
        )

        col1, col2 = st.columns(2)
        with col1:
            species = st.selectbox(
                "Species",
                ["dog", "cat"],
                index=["dog", "cat"].index(
                    pet.get("species", "dog")
                )
            )

        with col2:
            sex_options = ["not_set", "male", "female"]
            sex = st.selectbox(
                "Sex",
                sex_options,
                index=sex_options.index(
                    pet.get("sex", "not_set")
                )
            )

        breed = st.text_input(
            "Breed",
            value=pet.get("breed") or ""
        )

        col1, col2 = st.columns(2)
        with col1:
            date_of_birth = st.date_input(
                "Date of birth",
                value=saved_dob,
            )
        with col2:
            weight = st.number_input(
                "Weight (kg)",
                min_value=0.0,
                max_value=300.0,
                value=(
                    float(pet["weight_kg"])
                    if pet.get("weight_kg") is not None
                    else None
                ),
                step=0.1
            )

        age_estimated = st.checkbox(
            "Age is estimated",
            value=bool(pet.get("age_estimated", False))
        )
        notes = st.text_area(
            "Notes",
            value=pet.get("notes") or "",
            height=120
        )

        col1, col2 = st.columns([3, 1])
        with col1:
            save_clicked = st.form_submit_button(
                "Save changes",
                type="primary",
                use_container_width=True
            )
        with col2:
            cancel_clicked = st.form_submit_button(
                "Cancel",
                use_container_width=True
            )
        if cancel_clicked:
            st.session_state.pop("editing_pet_id", None)
            st.rerun()

        if save_clicked:
            if not name.strip():
                st.error("Please enter your pet's name.")
            else:
                pet_data = {
                    "name": name.strip(),
                    "species": species,
                    "sex": sex,
                    "breed": breed.strip() or None,
                    "date_of_birth": (
                        date_of_birth.isoformat()
                        if date_of_birth else None
                    ),
                    "age_estimated": age_estimated,
                    "weight_kg": (
                        float(weight)
                        if weight is not None else None
                    ),
                    "notes": notes.strip() or None
                }

                try:
                    update_pet(user_id, pet_id, pet_data)
                    st.session_state["pet_updated"] = True
                    st.session_state.pop("editing_pet_id", None)
                    st.rerun()

                except Exception as error:
                    st.error(f"Could not update pet: {error}")



@st.dialog("Remove pet", width="medium", on_dismiss=lambda: st.session_state.pop("removing_pet_id", None))
def remove_pet_dialog(user_id, pet):

    pet_id = pet["id"]
    pet_name = pet.get("name", "this pet")

    st.markdown(
        f"Are you sure you want to remove **{html.escape(pet_name)}**?"
    )
    st.warning(
        "This will permanently delete the saved pet profile."
    )

    col1, col2 = st.columns(2)
    with col1:
        if st.button(
            "Yes, remove",
            use_container_width=True,
            key=f"confirm-remove-{pet_id}"
        ):
            try:
                delete_pet(user_id, pet_id)

                st.session_state.pop(
                    "removing_pet_id", None
                )
                st.success("Pet removed successfully!")
                st.rerun()
            except Exception as error:
                st.error(f"Could not remove pet: {error}")
    with col2:
        if st.button(
            "Cancel",
            use_container_width=True,
            key=f"cancel-remove-{pet_id}"
        ):
            st.session_state.pop(
                "removing_pet_id", None
            )
            st.rerun()

def format_pet_age(dob):
    if not dob:
        return "Age not set"

    if isinstance(dob, str):
        dob = datetime.fromisoformat(dob.replace("Z", "+00:00")).date()
    elif isinstance(dob, datetime):
        dob = dob.date()

    today = date.today()
    years = today.year - dob.year
    months = today.month - dob.month

    if today.day < dob.day:
        months -= 1

    if months < 0:
        years -= 1
        months += 12

    if years > 0:
        return f"{years} Years Old"
    return f"{months} Months Old"

def show_pet_card(pet):

    pet_id = pet["id"]
    species = pet.get("species", "dog").lower()
    species_icon = (
        get_icon("dog") if species == "dog"
        else get_icon("cat")
    )

    name = html.escape(pet.get("name", "Unnamed Pet"))
    breed = html.escape(pet.get("breed") or species.capitalize())
    sex = html.escape(pet.get("sex", "not_set").replace("_", " ").title())
    weight = pet.get("weight_kg")

    age = format_pet_age(pet.get("date_of_birth"))
    weight_text = f"{weight:g} Kg" if weight is not None else "Weight not set"
    notes = html.escape(pet.get("notes") or "No notes added yet.")

    species_label = species.upper()

    with st.container(key=f"my-pet-card-{pet_id}"):
        st.markdown(f"""
            <div class="my-pet-header">
                <div class="my-pet-avatar">
                    <div class="my-pet-avatar-inner">
                        {species_icon}
                    </div>
                </div>
                <div class="my-pet-info">
                    <h2>{name}</h2>
                    <span class="my-pet-species">
                        {species_label}
                    </span>
                </div>
            </div>
        """, unsafe_allow_html=True)

        st.markdown(f"""
            <div class="my-pet-content">
                <div class="my-pet-meta">
                    <span class="my-pet-tag">{breed}</span>
                    <span class="my-pet-tag">{sex}</span>
                    <span class="my-pet-tag">{age}</span>
                    <span class="my-pet-tag">{html.escape(weight_text)}</span>
                </div>
                <div class="my-pet-notes">
                    {notes}
                </div>
            </div>
        """, unsafe_allow_html=True)

        col1, col2, _ = st.columns([2, 3, 5])

        with col1:
            if st.button(
                "Edit",
                key=f"edit-{pet_id}"
            ):
                st.session_state["editing_pet_id"] = pet_id
                st.rerun()

        with col2:
            if st.button(
                "Remove",
                key=f"remove-{pet_id}"
            ):
                st.session_state["removing_pet_id"] = pet_id
                st.rerun()
