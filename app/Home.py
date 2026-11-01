
import streamlit as st
from PIL import Image, ImageDraw
import base64
from pathlib import Path
import sys

# Get the project root directory
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Add project root to Python path
sys.path.insert(0, str(PROJECT_ROOT))

from app.components.styles import apply_global_styles

# Page configuration
st.set_page_config(
    page_title="PetCare AI",
    page_icon="🐾",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Apply shared styling
apply_global_styles()


# Homepage function
def show_homepage():
    # Hero section
    hero_col1, hero_col2 = st.columns(
        [1.2, 1],
        gap="large",
        vertical_alignment="center"
    )

    with hero_col1:
        st.title("Welcome to PetCare AI🐾")

        st.markdown(
            """
            ### Find the right companion for your lifestyle

            Discover breeds, explore pet care, and get guidance
            to help you give your pet the care they deserve.
            """
        )

    with hero_col2:
        st.markdown(
          "<div style='height: 25px;'></div>",
          unsafe_allow_html=True
        )
          
        image_path = Path("app/assets/pets-image.jpg")

        image = Image.open(image_path).convert("RGBA")

        # Create rounded corners
        radius = 20
        mask = Image.new("L", image.size, 0)
        draw = ImageDraw.Draw(mask)
        draw.rounded_rectangle(
            (0, 0, image.width - 1, image.height - 1),
            radius=radius,
            fill=240
        )

        image.putalpha(mask)

        st.image(image, use_container_width=True)
         

    st.divider()

    # Feature section heading
    st.markdown(
        """
        <div style="margin-top: -20px; margin-bottom: 10px;">
            <h4 style="margin-bottom: 2px;">Explore PetCare AI</h4>
        </div>
        """,
        unsafe_allow_html=True
    )

    # Feature cards
    col1, col2 = st.columns(2, gap="medium")

    with col1:
        # AI Assistant
        st.markdown(
            """
            <div class="pet-card pet-card-yellow">
                <h3>💬 AI Assistant</h3>
                <p>
                    Get answers to your questions about pets and everyday care.
                </p>
                <span style="
                    display: inline-block;
                    background-color: #D8F3DC;
                    color: #237A3B;
                    padding: 5px 10px;
                    border-radius: 12px;
                    font-size: 0.75rem;
                    font-weight: 600;
                ">
                    Available
                </span>
            </div>
            """,
            unsafe_allow_html=True
        )
        
        # Explore Breeds
        st.markdown(
            """
            <div class="pet-card">
                <h3>🐶 Explore Breeds</h3>
                <p>
                    Discover dog and cat breeds and learn about
                    their characteristics.
                </p>
                <span style="
                    display: inline-block;
                    background-color: #f18b7e;
                    color: #7618f0;
                    padding: 5px 10px;
                    border-radius: 12px;
                    font-size: 0.75rem;
                    font-weight: 600;
                ">
                    Coming soon
                </span>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col2:
        # Find Your Pet
        st.markdown(
            """
            <div class="pet-card pet-card-blue">
                <h3>💛 Find Your Pet</h3>
                <p>
                    Find a pet and breed that suit your lifestyle.
                </p>
                 <span style="
                    display: inline-block;
                    background-color: #f18b7e;
                    color: #7618f0;
                    padding: 5px 10px;
                    border-radius: 12px;
                    font-size: 0.75rem;
                    font-weight: 600;
                ">
                    Coming soon
                </span>
            </div>
            """,
            unsafe_allow_html=True
        )

        # Care Checklists
        st.markdown(
            """
            <div class="pet-card pet-card-green">
                <h3>📋 Care Checklists</h3>
                <p>
                    Find practical checklists for daily dog and cat care.
                </p>
                <span style="
                    display: inline-block;
                    background-color: #f18b7e;
                    color: #7618f0;
                    padding: 5px 10px;
                    border-radius: 12px;
                    font-size: 0.75rem;
                    font-weight: 600;
                ">
                    Coming soon
                </span>
            </div>
            """,
            unsafe_allow_html=True
        )

    # Footer
    st.markdown(
        """
        <div style="
            text-align: center;
            font-size: 12px;
            color: #888888;
            padding-top: 2px;
            padding-bottom: 0;
        ">
            PetCare AI · Developed by Group 6
        </div>
        """,
        unsafe_allow_html=True
    )


# Page definitions
home_page = st.Page(
    show_homepage,
    title="Home",
    icon="🏠",
    default=True
)

explore_page = st.Page(
    "pages/explore_breeds.py",
    title="Explore Breeds",
    icon="🐶"
)

find_pet_page = st.Page(
    "pages/find_your_pet.py",
    title="Find Your Pet",
    icon="💛"
)

assistant_page = st.Page(
    "pages/ai_assistant.py",
    title="AI Assistant",
    icon="💬"
)

checklists_page = st.Page(
    "pages/care_checklists.py",
    title="Care Checklists",
    icon="📋"
)


# Navigation menu
pg = st.navigation(
    {
        "PetCare AI": [
            home_page,
            assistant_page
        ]
    }
)

# Run selected page
pg.run()
