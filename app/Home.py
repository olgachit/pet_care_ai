import streamlit as st
from PIL import Image, ImageDraw
from pathlib import Path
import sys

# Get the project root directory
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Add project root to Python path
sys.path.insert(0, str(PROJECT_ROOT))

from app.components.icons import get_icon
from app.components.styles import apply_global_styles
from app.components.registration_dialog import show_registration_dialog
from app.components.login_dialog import show_login_dialog

# Page configuration
st.set_page_config(
    page_title="PetCare AI",
    page_icon="🐾",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Apply shared styling
apply_global_styles()

@st.cache_data
def load_hero_image(image_path):
    image = Image.open(image_path).convert("RGBA")

    # Resize large images to reduce processing
    image.thumbnail((1200, 1200))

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

    return image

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
                
        image_path = PROJECT_ROOT / "app" / "assets" / "pets-image.jpg"

        image = load_hero_image(str(image_path))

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
        f"""
            <div class="pet-card pet-card-yellow">
                <span class="available-badge">Available</span>
                <h3>{get_icon("chat", size=30, style="margin-right: 8px;")} AI Assistant</h3>
                <p>Get answers to your questions about pets and everyday care.</p>
                <a href="ai_assistant" target="_self" class="assistant-button">
                    {get_icon("chat", size=22, style="margin-right: 8px;")} Open AI Assistant →
                </a>
            </div>
            """,
            unsafe_allow_html=True
        )

        
        # Explore Breeds
        st.markdown(
            f"""
            <div class="pet-card pet-card-coming">
                <div class="card-content">
                    <h3>{get_icon("dog", size=30, style="margin-right: 8px;")} Explore Breeds</h3>
                    <p>
                        Discover dog and cat breeds and learn about
                        their characteristics.
                    </p>
                </div>
                <span class="coming-badge">
                    🔒 Coming Soon
                </span>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col2:
        # Find Your Pet
        st.markdown(
            f"""
            <div class="pet-card pet-card-blue">
                <div class="card-content">
                    <h3>{get_icon("heart", size=30, style="margin-right: 8px;")} Find Your Pet</h3>
                    <p>
                        Find a pet and breed that suit your lifestyle.
                    </p>
                    <a href="find_your_pet" target="_self" class="assistant-button">
                        Find Your Pet →
                    </a>
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

        # Care Checklists
        st.markdown(
            f"""
            <div class="pet-card pet-card-green pet-card-coming">
                <div class="card-content">
                    <h3>{get_icon("checklist", size=30, style="margin-right: 8px;")} Care Checklists</h3>
                    <p>
                        Find practical checklists for daily dog and cat care.
                    </p>
                </div>
                <span class="coming-badge">
                    🔒 Coming soon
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
    icon=":material/home_app_logo:",
    default=True
)

food_calculator_page = st.Page(
    "pages/food_calculator.py",
    title="Food Calculator",
    icon=":material/pet_supplies:"
)

explore_page = st.Page(
    "pages/explore_breeds.py",
    title="Explore Breeds",
    icon=":material/pets:"
)

find_pet_page = st.Page(
    "pages/find_your_pet.py",
    title="Find Your Pet",
    icon=":material/favorite:"
)

assistant_page = st.Page(
    "pages/ai_assistant.py",
    title="AI Assistant",
    icon=":material/forum:"
)

checklists_page = st.Page(
    "pages/care_checklists.py",
    title="Care Checklists",
    icon=":material/fact_check:"
)


# Navigation menu
pg = st.navigation(
    {
        "PetCare AI": [
            home_page,
            assistant_page,
            food_calculator_page,
            find_pet_page,
        ]
    }
)

with st.sidebar:
    st.markdown("**Recent conversations**")

    is_logged_in = st.session_state.get("user_id") is not None

    account_label = (
        f":material/account_circle: Logged in"
        if is_logged_in
        else "Guest Account"
    )

    with st.container(key="sidebar_account_menu"):
        with st.popover(account_label, use_container_width=True):
            if is_logged_in:
                if st.button(":material/logout: Log Out", key="sidebar_logout", type="tertiary", use_container_width=True):
                    st.session_state.pop("user_id", None)
                    st.rerun()
            else:
                if st.button(":material/person_add: Create Account", key="sidebar_create_account", type="tertiary", use_container_width=True):
                    show_registration_dialog()

                if st.button(":material/login: Log In", key="sidebar_login", type="tertiary", use_container_width=True):
                    show_login_dialog()


if st.session_state.pop("open_login_dialog", False):
    show_login_dialog()
elif st.session_state.pop("open_registration_dialog", False):
    show_registration_dialog()

# Run selected page
pg.run()
