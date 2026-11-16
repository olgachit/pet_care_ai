import streamlit as st
import extra_streamlit_components as stx
from PIL import Image, ImageDraw
from pathlib import Path
import sys

# Get the project root directory
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Add project root to Python path
sys.path.insert(0, str(PROJECT_ROOT))

from src.services.breed_cache import get_cached_breed_service, preload_breed_data
from app.components.icons import get_icon
from app.components.styles import apply_global_styles
from app.components.registration_dialog import show_registration_dialog
from app.components.login_dialog import show_login_dialog
from src.database.database_service import get_user_conversations, rename_conversation, delete_conversation
from src.agents.preloader import start_agent_preload
from src.auth.session_service import (
    AUTH_COOKIE_NAME,
    get_auth_session_user,
    revoke_auth_session,
)

# Page configuration
st.set_page_config(
    page_title="PetCare AI",
    page_icon="🐾",
    layout="wide",
    initial_sidebar_state="expanded"
)

cookie_manager = stx.CookieManager(key="petcare-auth-cookie")
if "user_id" not in st.session_state:
    auth_token = cookie_manager.get(AUTH_COOKIE_NAME)
    restored_user_id = get_auth_session_user(auth_token)
    if restored_user_id is not None:
        st.session_state["user_id"] = restored_user_id
    elif auth_token:
        revoke_auth_session(auth_token)
        cookie_manager.delete(
            AUTH_COOKIE_NAME,
            key=f"delete_auth_{auth_token[:8]}",
        )

if st.session_state.pop("auth_cookie_delete_pending", False):
    st.rerun()

# Apply shared styling
apply_global_styles()

# Preload breed data
preload_breed_data()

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

        st.image(image, width="stretch", caption=None, output_format="auto", alt="Two cute dogs and cats representing the PetCare AI companion")
         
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
            </div>
            """,
            unsafe_allow_html=True
        )

        with st.container(key="assistant_link"):
            st.page_link(
                "pages/ai_assistant.py",
                label=":material_chat: Open AI Assistant →",
                use_container_width=False
            )
            
        # Explore Breeds
        st.markdown(
            f"""
            <div class="pet-card pet-card-pink">
                <span class="available-badge">Available</span>
                <h3>{get_icon("dog", size=30, style="margin-right: 8px;")} Explore Breeds</h3>
                <p>
                    Discover dog and cat breeds and learn about
                    their characteristics.
                </p>
                <a href="explore_breeds" target="_self" class="assistant-link">
                    Open Explore Breeds ↗
                </a>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col2:
        # Find Your Pet
        st.markdown(
            f"""
            <div class="pet-card pet-card-blue">
                <span class="available-badge">Available</span>
                <h3>{get_icon("heart", size=30, style="margin-right: 8px;")} Find Your Pet</h3>
                <p>
                    Find a pet and breed that suit your lifestyle.
                </p>
                <a href="find_your_pet" target="_self" class="assistant-link">
                    Open Find Your Pet ↗
                </a>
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

start_agent_preload()

# Navigation menu
pg = st.navigation(
    {
        "PetCare AI": [
            home_page,
            assistant_page,
            food_calculator_page,
            find_pet_page,
            explore_page,
        ]
    }
)


@st.dialog("Rename conversation", width="small")
def show_rename_dialog(conversation_id, user_id, current_title):
    input_key = f"rename_dialog_input_{conversation_id}"

    new_title = st.text_input(
        "Conversation title",
        key=input_key
    )

    cancel_col, save_col = st.columns([1, 1], gap="small")

    with cancel_col:
        if st.button(
            "Cancel",
            key="rename_cancel",
            width="stretch",
            type="secondary"
        ):
            st.session_state.pop("conversation_dialog_request", None)
            st.rerun()

    with save_col:
        if st.button(
            "Save",
            key="rename_save",
            width="stretch",
            type="primary"
        ):
            new_title = new_title.strip()

            if not new_title:
                st.warning("Title cannot be empty.")
            else:
                success = rename_conversation(
                    conversation_id,
                    user_id,
                    new_title
                )

                if success:
                    st.session_state.pop("conversation_dialog_request", None)
                    st.rerun()
                else:
                    st.error("Unable to rename conversation.")


@st.dialog("Delete conversation?", width="small")
def show_delete_dialog(conversation_id, user_id, title):
    st.write(
        f'Are you sure you want to delete **"{title}"**?'
    )
    st.caption(
        "This conversation and its messages will be permanently deleted. "
        "This action cannot be undone."
    )

    cancel_col, delete_col = st.columns([1, 1], gap="small")

    with cancel_col:
        if st.button(
            "Cancel",
            key="delete_cancel",
            width="stretch",
            type="secondary"
        ):
            st.session_state.pop("conversation_dialog_request", None)
            st.rerun()

    with delete_col:
        if st.button(
            "Delete",
            key="delete_confirm",
            width="stretch",
            type="primary"
        ):
            success = delete_conversation(
                conversation_id,
                user_id
            )

            if success:
                # Reset the active chat if it was deleted
                if (
                    st.session_state.get("conversation_id")
                    == conversation_id
                ):
                    st.session_state.pop("conversation_id", None)
                    st.session_state.pop("chat_history", None)

                st.session_state.pop("conversation_dialog_request", None)
                st.rerun()
            else:
                st.error("Unable to delete conversation.")


with st.sidebar:
    is_logged_in = st.session_state.get("user_id") is not None

    
    if is_logged_in:
        st.markdown("**Recent conversations**")

        user_id = st.session_state.user_id
        conversations = get_user_conversations(user_id)

        if conversations:
            for conversation in conversations:
                conversation_id = conversation[0]
                title = conversation[1] or "Untitled conversation"

                is_active = (
                    st.session_state.get("conversation_id")
                    == conversation_id
                )

                # Conversation title and contextual menu
                title_col, menu_col = st.columns(
                    [0.88, 0.12],
                    vertical_alignment="center"
                )

                with title_col:
                    if st.button(
                        title,
                        key=f"recent_conversation_{conversation_id}",
                        width="stretch",
                        type="primary" if is_active else "tertiary"
                    ):
                        # Close any pending conversation menu state
                        st.session_state.pop("conversation_dialog_request", None)

                        from app.components.chat_component import load_conversation

                        if load_conversation(conversation_id):
                            st.switch_page("pages/ai_assistant.py")
                        else:
                            st.warning("Unable to load this conversation.")

                with menu_col:
                    with st.popover("⋮",
                                     type="tertiary",
                                    width="content"):
                        if st.button(
                            ":material/edit: Rename",
                            key=f"rename_action_{conversation_id}",
                            width="stretch"
                        ):
                            input_key = f"rename_dialog_input_{conversation_id}"

                            # Prepare the current title for the dialog
                            st.session_state[input_key] = title

                            st.session_state["conversation_dialog_request"] = {
                                "action": "rename",
                                "id": conversation_id,
                                "title": title
                            }

                            st.rerun()

                        if st.button(
                            ":material/delete: Delete",
                            key=f"delete_action_{conversation_id}",
                            width="stretch",
                            type="tertiary"
                        ):
                            st.session_state["conversation_dialog_request"] = {
                                "action": "delete",
                                "id": conversation_id,
                                "title": title
                            }

                            st.rerun()

        else:
            st.caption("No conversations yet.")

    account_label = (
        f":material/account_circle: Logged in"
        if is_logged_in
        else "Guest Account"
    )

    account_container_key = (
        "sidebar_account_logged_in"
        if is_logged_in
        else "sidebar_account_guest"
    )

    with st.container(key="sidebar_account_menu"):
        with st.container(key=account_container_key):
            with st.popover(account_label, width="stretch"):
                if is_logged_in:
                    if st.button(":material/logout: Log Out", key="sidebar_logout", type="tertiary", width="stretch"):
                        # Log out the registered user
                        auth_token = cookie_manager.get(AUTH_COOKIE_NAME)
                        if auth_token:
                            revoke_auth_session(auth_token)
                            cookie_manager.delete(
                                AUTH_COOKIE_NAME,
                                key=f"delete_auth_{auth_token[:8]}",
                            )
                            st.session_state["auth_cookie_delete_pending"] = True

                        st.session_state.pop("user_id", None)

                        # Reset the active conversation and chat history
                        st.session_state.pop("conversation_id", None)
                        st.session_state.pop("chat_history", None)

                        # Start a new guest session
                        st.session_state.pop("session_id", None)

                        st.session_state.pop("editing_conversation_id", None)

                        # Disable profile context for the guest
                        st.session_state["use_profile_context"] = False

                        if not auth_token:
                            st.rerun()
                else:
                    if st.button(":material/person_add: Create Account", key="sidebar_create_account", type="tertiary", width="stretch"):
                        show_registration_dialog()

                    if st.button(":material/login: Log In", key="sidebar_login", type="tertiary", width="stretch"):
                        show_login_dialog(cookie_manager)


if st.session_state.pop("open_login_dialog", False):
    show_login_dialog(cookie_manager)
elif st.session_state.pop("open_registration_dialog", False):
    show_registration_dialog()


# Display the requested conversation dialog
request = st.session_state.get("conversation_dialog_request")

if request:
    if request["action"] == "rename":
        show_rename_dialog(
            request["id"],
            st.session_state.user_id,
            request["title"]
        )

    elif request["action"] == "delete":
        show_delete_dialog(
            request["id"],
            st.session_state.user_id,
            request["title"]
        )


# Run selected page
pg.run()
