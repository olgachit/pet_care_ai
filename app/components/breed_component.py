import streamlit as st
from html import escape
from src.models.breed import Breed


def energy_text(level: int | None) -> str | None:
    return {
        1: "Very Low Energy",
        2: "Low Energy",
        3: "Medium Energy",
        4: "High Energy",
        5: "Very High Energy",
    }.get(level)


def grooming_text(level: int | None) -> str | None:
    return {
        1: "Very Low Grooming",
        2: "Low Grooming",
        3: "Medium Grooming",
        4: "High Grooming",
        5: "Very High Grooming",
    }.get(level)


def size_text(weight) -> str | None:
    if weight.max_kg is None:
        return None

    if weight.max_kg <= 8:
        return "Small"

    if weight.max_kg <= 25:
        return "Medium"

    return "Large"

def get_weight_text(weight):
    minimum = getattr(weight, "min_kg", None)
    maximum = getattr(weight, "max_kg", None)

    if minimum is not None and maximum is not None:
        return f"{minimum}–{maximum} Kg"

    if maximum is not None:
        return f"Up to {maximum} Kg"

    return "Not available"

def get_temperament(breed: Breed) -> str:
    temperament = breed.temperament or []
    if isinstance(temperament, str):
        return temperament

    return ", ".join(str(t) for t in temperament)


def rating_text(level):
    return {
        1: "Very Low",
        2: "Low",
        3: "Medium",
        4: "High",
        5: "Very High",
    }.get(level, "Not available")

@st.dialog("Breed Details", width="large")
def show_breed_dialog(breed: Breed):

    traits = breed.traits
    weight = breed.weight

    # Basic information
    size = size_text(weight) or "Not available"
    energy = rating_text(traits.energy)
    grooming = rating_text(traits.grooming)
    temperament = get_temperament(breed)
    lifespan = (
        getattr(breed, "life_span", None)
        or getattr(breed, "lifespan", None)
    )

    if lifespan:
        minimum = getattr(lifespan, "min_years", None)
        maximum = getattr(lifespan, "max_years", None)

        if minimum is not None and maximum is not None:
            lifespan = f"{minimum}–{maximum} Years"
        else:
            lifespan = "Not available"
    else:
        lifespan = "Not available"

    description = (
        getattr(breed, "description", None)
        or f"Known for being {temperament.lower()}."
        if temperament
        else "Explore this breed's characteristics and care requirements."
    )

    st.markdown(f"""
        <div class="detail-chips">
            <span>{escape(breed.species.title())}</span>
        </div>
        <h1 class="detail-title">
            {escape(breed.name)}
        </h1>
        <p class="detail-description">
            {escape(str(description))}
        </p>
    """, unsafe_allow_html=True)

    # Information cards
    information = [
        ("SIZE", size),
        ("ENERGY", energy),
        ("GROOMING", grooming),
        ("WEIGHT", get_weight_text(weight)),
        ("LIFESPAN", lifespan),
        ("TEMPERAMENT", temperament or "Not available"),
    ]

    for i in range(0, len(information), 3):
        columns = st.columns(3)
        for col, (label, value) in zip(
            columns, information[i:i + 3]
        ):
            with col:
                st.markdown(f"""
                    <div class="detail-info-card">
                        <div class="detail-info-label">
                            {escape(label)}
                        </div>
                        <div class="detail-info-value">
                            {escape(str(value))}
                        </div>
                    </div>
                """, unsafe_allow_html=True)

    st.markdown(
        '<div style="height:20px"></div>',
        unsafe_allow_html=True
    )

    # Ask about this breed (link to chat)
    if st.button(
        ":material/search: Ask about this breed",
        key=f"ask_breed_{breed.external_id}",
        type="primary",
        use_container_width=False
    ):
        st.session_state["pending_chat_prompt"] = (
            f"Tell me what it's really like to live with a {breed.name}?"
        )
        st.switch_page("pages/ai_assistant.py")
        st.rerun()

def breed_card(breed: Breed) -> bool:

    tags = []

    size = size_text(breed.weight)
    if size:
        tags.append(size)

    energy = energy_text(breed.traits.energy)
    if energy:
        tags.append(energy)

    grooming = grooming_text(breed.traits.grooming)
    if grooming:
        tags.append(grooming)

    subtitle = ", ".join(breed.temperament[:3])

    image = ""
    if breed.image:
        image = breed.image.url
    else:
        image = "https://via.placeholder.com/400x300?text=No+Image"

    tags_html = ""

    for tag in tags:
        tags_html += f'<span class="tag">{tag}</span>'

    st.markdown(
        f"""
        <div class="breed-card">
            <div class="image-wrapper">
                <img
                    class="breed-image"
                    src="{image}"
                >
                <div class="species-chip">
                    {breed.species.upper()}
                </div>
            </div>
            <div class="card-content">
                <div class="title-row">
                    <div class="breed-title">
                        {breed.name}
                    </div>
                    <div class="breed-arrow">
                        ↗
                    </div>
                </div>
                <div class="breed-subtitle">
                    {subtitle}
                </div>
                <div class="tag-container">
                    {tags_html}
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if st.button(
        "View Breed ↗",
        key=f"breed_{breed.external_id}",
        use_container_width=True
    ):
        show_breed_dialog(breed)
        return True
    return False

render_breed_card = breed_card