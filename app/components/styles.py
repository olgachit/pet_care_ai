import streamlit as st

def apply_global_styles():
    st.markdown("""
    <style>
        /* Main application */
        .stApp {
            background-color: #FFFDF9;
            color: #3F3F3F;
        }

        /* Main content layout */
        .block-container {
            margin-top: 25px;
            max-width: 1500px;
            padding: 2rem 2rem 4rem;
        }

        /* Sidebar */
        [data-testid="stSidebar"] {
            background-color: #F8DEC3;
        }

        /* Sidebar navigation labels */
        [data-testid="stSidebar"] [data-testid="stSidebarNav"] span {
            color: #493D32 !important;
        }

        /* Sidebar navigation icons */
        [data-testid="stSidebar"] [data-testid="stSidebarNav"] svg {
            color: #493D32 !important;
            fill: none !important;
        }

        /* Headings */
        h1, h2, h3 {
            color: #3F3F3F;
            font-family: sans-serif;
        }

        /* Buttons */
        .stButton > button {
            background-color: #F18B7E;
            color: white;
            border: none;
            border-radius: 12px;
            padding: 0.55rem 1.2rem;
            font-weight: 600;
        }

        .stButton > button:hover {
            background-color: #D48053;
            color: white;
            border: none;
        }

        /* Sidebar positioning context */
        [data-testid="stSidebar"] > div:first-child {
            position: relative;
            min-height: 100vh;
        }

        /* Keep account menu at the bottom of the sidebar */
        .st-key-sidebar_account_menu {
            position: absolute;
            bottom: 1rem;
            left: 1rem;
            right: 1rem;
            width: auto;
            z-index: 999;
            background: #F8DEC3;
            padding: 0.5rem 0 0.25rem;
        }

        /* ==========================================
        SIDEBAR ACCOUNT MENU
        ========================================== */

        /* Account menu buttons */
        .st-key-sidebar_create_account button,
        .st-key-sidebar_login button,
        .st-key-sidebar_logout button {
            width: 100% !important;
            background: #F8DEC3 !important;
            color: #6B5140 !important;
            border: none !important;
            box-shadow: none !important;
            border-radius: 6px !important;
            font-weight: 500 !important;
            text-align: left !important;
            justify-content: flex-start !important;
            padding: 0.55rem 0.5rem !important;
        }

        /* Streamlit's inner button layout */
        .st-key-sidebar_create_account button > div,
        .st-key-sidebar_login button > div,
        .st-key-sidebar_logout button > div {
            display: flex !important;
            width: 100% !important;
            justify-content: flex-start !important;
        }

        /* Text and icon alignment */
        .st-key-sidebar_create_account button [data-testid="stMarkdownContainer"],
        .st-key-sidebar_login button [data-testid="stMarkdownContainer"],
        .st-key-sidebar_logout button [data-testid="stMarkdownContainer"] {
            width: 100% !important;
            text-align: left !important;
        }

        .st-key-sidebar_create_account button p,
        .st-key-sidebar_login button p,
        .st-key-sidebar_logout button p {
            text-align: left !important;
            margin: 0 !important;
        }

        /* Hover */
        .st-key-sidebar_create_account button:hover,
        .st-key-sidebar_login button:hover,
        .st-key-sidebar_logout button:hover {
            background: #F5D2AE !important;
            color: #493D32 !important;
        }

        /* Shadow around the complete registration dialog */
        div[data-rac]:has(> section[role="dialog"]) {
            filter: drop-shadow(
                0 24px 52px rgba(45, 35, 25, 0.62)
            ) !important;
        }

        /* Warm background for the complete dialog */
        section[role="dialog"] {
            background: linear-gradient(
                145deg,
                #FFFCF8 0%,
                #FFF3E9 100%
            ) !important;
        }

        /* Registration dialog input fields */
        section[role="dialog"] [data-testid="stTextInputRootElement"] {
            background-color: #fffdf9 !important;
            border: 1px solid #E8CDB5 !important;
            border-radius: 10px !important;
            box-shadow: none !important;
        }

        /* Input text */
        section[role="dialog"] input[data-testid="stTextInputField"] {
            background-color: transparent !important;
            color: #493D32 !important;
        }

        /* Focused input */
        section[role="dialog"] [data-testid="stTextInputRootElement"]:focus-within {
            border-color: #3f3f3f !important;
            box-shadow: 0 0 0 2px rgba(212, 128, 83, 0.15) !important;
        }

        /* Create Account - primary button */
        .st-key-FormSubmitter-registration_form-Create-Account button {
            background-color: #97b8a5 !important;
            color: #1a2620  !important;
            border: 1px solid #83a893 !important;
            border-radius: 10px !important;
            font-weight: 700 !important;
            transition: background-color 0.2s ease;
        }

        .st-key-FormSubmitter-registration_form-Create-Account button p {
            font-weight: 700 !important;
        }

        .st-key-FormSubmitter-registration_form-Create-Account button:hover {
            background-color: #85AB96 !important;
            border-color: #85AB96 !important;
        }

        /* Cancel - secondary button */
        .st-key-FormSubmitter-registration_form-Cancel button {
            background-color: #f18b7e !important;
            color: #3f3f3f !important;
            border: 1px solid #F76B59 !important;
            border-radius: 10px !important;
            font-weight: 600 !important;
        }

        .st-key-FormSubmitter-registration_form-Cancel button:hover {
            background-color: #F76B59 !important;
            border-color: #F75540 !important;
        }

        /* Center the login/registration links */
        .st-key-registration_login_link [data-testid="stElementContainer"],
        .st-key-login_registration_link [data-testid="stElementContainer"] {
            width: 100% !important;
        }

        .st-key-registration_login_link [data-testid="stButton"],
        .st-key-login_registration_link [data-testid="stButton"] {
            width: 100% !important;
        }

        /* Registration and login dialog text links */
        .st-key-registration_login_link button,
        .st-key-login_registration_link button {
            background: transparent !important;
            border: none !important;
            box-shadow: none !important;
            color: #A66B4F !important;
            padding: 0.25rem 0 !important;
            font-size: 0.85rem !important;
            font-weight: 500 !important;
            justify-content: center !important;
            min-height: 0 !important;
            width: 100% !important;
        }

        /* Actual link text */
        .st-key-registration_login_link button p,
        .st-key-login_registration_link button p {
            color: #7A4026 !important;
            text-decoration: none !important;
        }

        .st-key-registration_login_link button [data-testid="stMarkdownContainer"],
        .st-key-login_registration_link button [data-testid="stMarkdownContainer"] {
            width: 100% !important;
            text-align: center !important;
        }

        /* Hover */
        .st-key-registration_login_link button:hover,
        .st-key-login_registration_link button:hover {
            background: transparent !important;
            border: none !important;
            color: #805038 !important;
            text-decoration: underline !important;
        }

        .st-key-registration_login_link button:hover p,
        .st-key-login_registration_link button:hover p {
            color: #805038 !important;
            text-decoration: underline !important;
        }

        /* Login button - primary */
        .st-key-FormSubmitter-login_form-Log-In button {
            background-color: #97b8a5 !important;
            color: #1a2620 !important;
            border: 1px solid #83a893 !important;
            border-radius: 10px !important;
            font-weight: 700 !important;
        }

        .st-key-FormSubmitter-login_form-Log-In button p {
            font-weight: 700 !important;
        }

        .st-key-FormSubmitter-login_form-Log-In button:hover {
            background-color: #85AB96 !important;
            border-color: #85AB96 !important;
        }

        /* Cancel button in login dialog */
        .st-key-FormSubmitter-login_form-Cancel button {
            background-color: #f18b7e !important;
            color: #3f3f3f !important;
            border: 1px solid #F76B59 !important;
            border-radius: 10px !important;
            font-weight: 600 !important;
        }

        .st-key-FormSubmitter-login_form-Cancel button:hover {
            background-color: #F76B59 !important;
            border-color: #F75540 !important;
        }

        /* Text inputs */
        .stTextInput input {
            border-radius: 10px;
        }

        /* Chat input outer border */
        .stChatInput > div {
            border: 1px solid #E8DED5 !important;
            border-radius: 12px;
        }

        /* Chat send button color */
        .stChatInput button {
            background-color: #24A0ED !important;
            color: white !important;
            border: none !important;
        }

        /* Send button hover */
        .stChatInput button:hover {
            background-color: #1C7EBB !important;
        }

        /* Feature cards */
        .pet-card {
            position: relative;
            background-color: #FFE4DD;
            padding: 1rem;
            border-radius: 16px;
            height: 185px;
            box-sizing: border-box;
            margin-bottom: 0.6rem;
            border: 1px solid rgba(0, 0, 0, 0.06);
            box-shadow: 0 4px 10px rgba(0, 0, 0, 0.09);
            transition: transform 0.2s ease, box-shadow 0.2s ease;
        }

        .pet-card:hover {
            transform: translateY(-3px);
            box-shadow: 0 8px 18px rgba(0, 0, 0, 0.12);
        }

        .pet-card-blue {
            background-color: #DEEAEC;
        }

        .pet-card-yellow {
            background-color: #FFF2CC;
        }

        .pet-card-green {
            background-color: #DDE4DE;
            margin-top: 15px;
        }

        .pet-card h3 {
            margin-top: 0;
            margin-bottom: 1px;
        }

        .pet-card p {
            margin-top: 0;
            margin-bottom: 6px;
        }


        /* AI Assistant button */
        .assistant-button {
            display: inline-flex;
            align-items: center;
            justify-content: center;
            gap: 6px;
            margin-top: 3px;
            background-color: #3f3f3f !important;
            color: white !important;
            border-radius: 10px;
            padding: 7px 14px;
            font-weight: 600;
            font-size: 0.85rem;
            text-decoration: none;
            box-shadow: 0 3px 6px rgba(241, 139, 126, 0.28);
            transition:
                transform 0.2s ease,
                box-shadow 0.2s ease,
                background-color 0.2s ease;
        }

        .assistant-button:hover {
            background-color: #D48053 !important;
            color: white !important;
            transform: translateY(-2px);
            box-shadow: 0 5px 10px rgba(241, 139, 126, 0.35);
        }

        .st-key-assistant_link a[data-testid="stPageLink-NavLink"] p {
            color: white !important;
        }

        /* Position native AI Assistant link visually inside the card */
        .st-key-assistant_link {
            margin-top: -3.8rem;
            margin-left: 1rem;
            position: relative;
            z-index: 2;
        }

        /* AI Assistant native page link */
        .st-key-assistant_link a[data-testid="stPageLink-NavLink"] {
            display: inline-flex;
            align-items: center;
            justify-content: center;
            background-color: #3f3f3f !important;
            color: white !important;
            border-radius: 10px;
            padding: 7px 14px;
            font-weight: 600;
            font-size: 0.85rem;
            text-decoration: none;
            box-shadow: 0 3px 6px rgba(241, 139, 126, 0.28);
            transition:
                transform 0.2s ease,
                box-shadow 0.2s ease,
                background-color 0.2s ease;
        }

        .st-key-assistant_link a[data-testid="stPageLink-NavLink"]:hover {
            background-color: #D48053 !important;
            color: white !important;
            transform: translateY(-2px);
            box-shadow: 0 5px 10px rgba(241, 139, 126, 0.35);
        }

        /* New Chat button */
        .st-key-new_chat_button button {
            width: auto !important;
            min-width: 0 !important;
            background:
                linear-gradient(#3f3f3f, #3f3f3f) padding-box,
                conic-gradient(
                    from 0deg,
                    #f3a995,
                    #d6b4f0,
                    #a9d9e5,
                    #f4d49b,
                    #f3a995
                ) border-box !important;
            color: white !important;
            border: 2px solid transparent !important;
            border-radius: 10px !important;
            padding: 7px 16px !important;
            box-shadow: 0 3px 6px rgba(241, 139, 126, 0.28);
            transition:
                transform 0.2s ease,
                box-shadow 0.2s ease,
                background-color 0.2s ease;
        }

        /* Button text and icon */
        .st-key-new_chat_button button p {
            color: white !important;
        }

        /* Hover effect */
        .st-key-new_chat_button button:hover {
            background-color: #D48053 !important;
            color: white !important;
            transform: translateY(-2px);
            box-shadow: 0 5px 10px rgba(241, 139, 126, 0.35);
        }

        /* Coming Soon cards */
        .pet-card-coming {
            position: relative;
            overflow: hidden;
        }

        .page-heading {
            position: relative;
            padding: 0 0 0.5rem;
        }

        .page-heading h1 {
            font-size: 42px;
            font-weight: 750;
            letter-spacing: -1.8px;
            color: #333333;
            margin: 6px 0;
        }

        .page-heading p {
            color: #858585;
            font-size: 17px;
            line-height: 1.7;
            max-width: 850px;
        }

        .page-heading-label {
            font-size: 13px;
            font-weight: 600;
            letter-spacing: 3px;
            color: #777777;
            text-transform: uppercase;
            margin-bottom: 12px;
        }

        /* Pill buttons */

        div[data-testid="stPills"] button {
            border-radius: 999px !important;
            padding: 8px 20px !important;
            border: 1px solid #E5E5E5 !important;
            background: #FFFFFF !important;
            color: #777777 !important;
            font-size: 15px !important;
        }

        /* Selected pill */

        div[data-testid="stPills"] button[aria-pressed="true"] {
            background: #333333 !important;
            color: #FFFFFF !important;
            border-color: #333333 !important;
        }

        div[data-testid="stSelectbox"] > div > div {
            border-radius: 14px;
        }

        div[data-testid="stSelectbox"] label {
            color: #777777;
            font-size: 14px;
        }

        .assistant-link {
            display: inline-block;
            font-size: 16px;
            color: #333333 !important;
            font-weight: 600;
            text-decoration: none;
            border-bottom: 2px solid #F29B91;
            padding-bottom: 4px;
            margin-bottom: 25px;
        }

        .assistant-link:hover,
        .assistant-link:visited,
        .assistant-link:active {
            color: #333333 !important;
            text-decoration: none !important;
        }

        .assistant-link span {
            margin-left: 8px;
            font-size: 20px;
        }

        a.assistant-link {
            display: inline-block;
            font-size: 16px;
            color: #3F3F3F;
            font-weight: 600;
            border-bottom: 2px solid #F29B91;
            padding-bottom: 1px;
            margin-bottom: 25px;
            text-decoration: none !important;
            transition: color 0.2s ease, transform 0.2s ease;
        }

        a.assistant-link:hover {
            color: #666666 !important;
            transform: translateY(-2px);
        }

        /* Model selector heading */
        .st-key-selected_ai_model [data-testid="stWidgetLabel"] p {
            font-size: 1rem !important;
            font-weight: 700 !important;
            color: #45404F !important;
            letter-spacing: 0.01em;
            margin-bottom: 0.55rem !important;
        }

        /* Radio group spacing */
        .st-key-selected_ai_model [data-testid="stRadioGroup"] {
            gap: 0.65rem !important;
        }

        /* Individual pill options */
        .st-key-selected_ai_model [data-testid="stRadioOption"] {
            border: 1px solid rgba(145, 130, 190, 0.30) !important;
            border-radius: 999px !important;
            padding: 0.5rem 1rem !important;
            background: rgba(145, 130, 190, 0.06) !important;
            transition: all 0.2s ease !important;
        }

        /* Hover */
        .st-key-selected_ai_model [data-testid="stRadioOption"]:hover {
            border-color: #a99bd5 !important;
            background: rgba(169, 155, 213, 0.15) !important;
            transform: translateY(-1px);
        }

        /* Selected option */
        .st-key-selected_ai_model [data-testid="stRadioGroup"]
        div[data-selected="true"] label {
            border-color: #9b89cc !important;
            background: rgba(169, 155, 213, 0.20) !important;
            box-shadow: 0 2px 8px rgba(120, 100, 170, 0.12);
        }

        /* Option text */
        .st-key-selected_ai_model [data-testid="stRadioOption"] p {
            font-weight: 600 !important;
            margin: 0 !important;
        }

        /* Keyboard focus */
        .st-key-selected_ai_model [data-testid="stRadioOption"]:focus-within {
            outline: 2px solid rgba(145, 125, 205, 0.45);
            outline-offset: 2px;
        }

        /* Put heading and radio options on one row */
        .st-key-selected_ai_model [data-testid="stRadio"] {
            display: flex;
            align-items: center;
            gap: 1rem;
        }

        /* Heading */
        .st-key-selected_ai_model [data-testid="stWidgetLabel"] {
            margin: 0 !important;
            flex-shrink: 0;
        }

        .st-key-selected_ai_model [data-testid="stWidgetLabel"] p {
            margin: 0 !important;
        }

        /* Radio group */
        .st-key-selected_ai_model [data-testid="stRadioGroup"] {
            flex: 0 0 auto;
        }

        /* Selected radio indicator: lavender */
        .st-key-selected_ai_model
        [data-testid="stRadioOption"]:has(input:checked)
        > div
        > div:first-child {
            background-color: #A795D2 !important;
            border-color: #A795D2 !important;
        }

        /* Inner indicator */
        .st-key-selected_ai_model
        [data-testid="stRadioOption"]:has(input:checked)
        > div
        > div:first-child
        > div {
            background-color: #A795D2 !important;
        }

        .disclaimer {
            border-top: 1px solid #E7E5E4;
            padding-top: 20px;
            color: #999999;
            font-size: 12px;
            line-height: 1.7;
        }

        /* Decorative background shapes */

        .stApp {
            background-image:
                radial-gradient(
                    circle at 8% 8%,
                    #f8dec3 0,
                    #f8dec3 85px,
                    transparent 130px
                ),
                radial-gradient(
                    circle at 48% 10%,
                    #F9E2E0 0,
                    #F9E2E0 100px,
                    transparent 136px
                ),
                radial-gradient(
                    circle at 96% 8%,
                    #FFE8A9 0,
                    #FFE8A9 85px,
                    transparent 120px
                ),
                radial-gradient(
                    circle at 90% 100%,
                    #D2DEDA 0,
                    #D2DEDA 100px,
                    transparent 120px
                );

            background-repeat: no-repeat;
            background-size: 100% 100%;
        }

        div.stButton > button[kind="primary"] {
            border-radius: 999px;
            padding: 10px 30px;
            color: #FFFFFF;
            border: none;
            font-weight: 600;
            min-height: 44px;
        }

        div.stButton > button[kind="tertiary"] {
            color: #3F3F3F;
            font-size: 15px;
            border: none;
            background: transparent;
        }
        
        div.stButton > button[kind="tertiary"]:hover {
            color: #383838;
            background: transparent;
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
            padding: 30px 36px;
            min-height: 200px;
        }

        /* Conversation title buttons */
        [data-testid="stSidebar"] [class*="st-key-recent_conversation"] button {
            background: transparent !important;
            color: #494949 !important;
            border: 1px solid transparent !important;
            border-radius: 8px !important;
            box-shadow: none !important;
            padding: 0.45rem 0.65rem !important;
            font-weight: 500 !important;

            justify-content: flex-start !important;
            text-align: left !important;
        }

        /* Align the button's inner content */
        [data-testid="stSidebar"]
        [class*="st-key-recent_conversation"] button > div {
            width: 100% !important;
            justify-content: flex-start !important;
        }

        /* Align the Markdown container and title text */
        [data-testid="stSidebar"]
        [class*="st-key-recent_conversation"] button
        [data-testid="stMarkdownContainer"] {
            width: 100% !important;
            text-align: left !important;
        }

        [data-testid="stSidebar"]
        [class*="st-key-recent_conversation"] button p {
            width: 100% !important;
            text-align: left !important;
        }

        /* Active conversation */
        [data-testid="stSidebar"]
        .st-key-recent_conversation button[kind="primary"] {
            background: #E8E5E1 !important;
            color: #383838 !important;
            border-color: #E0DCD7 !important;
        }

        /* Hover */
        [data-testid="stSidebar"]
        .st-key-recent_conversation button:hover {
            background: #EEEAE6 !important;
            color: #333333 !important;
        }

        /* Hide Streamlit's built-in popover arrow */
        [data-testid="stSidebar"]
        [data-testid="stPopoverButton"] > div > div[aria-hidden="true"] {
            display: none !important;
        }

        /* Three-dot menu button */
        [data-testid="stSidebar"] [data-testid="stPopover"] > button {
            background: transparent !important;
            color: #686868 !important;
            border: none !important;
            box-shadow: none !important;
            border-radius: 8px !important;
            padding: 0.35rem !important;
            min-height: 2.2rem !important;
        }

        /* Three-dot hover */
        [data-testid="stSidebar"] [data-testid="stPopover"] > button:hover {
            background: #E8E5E1 !important;
            color: #333333 !important;
        }

        /* ==========================================
        CONVERSATION CONTEXT MENU
        ========================================== */

        /* Popover container */
        [data-testid="stPopoverBody"] {
            width: 145px !important;
            min-width: 145px !important;
            max-width: 145px !important;

            background: #FFFDFA !important;
            border: 1px solid #E5E0DA !important;
            border-radius: 10px !important;
            box-shadow: 0 5px 18px rgba(0,0,0,0.10) !important;

            padding: 0.25rem !important;
        }

        /* Remove vertical gaps */
        [data-testid="stPopoverBody"] [data-testid="stVerticalBlock"] {
            gap: 0 !important;
        }

        /* Remove element container spacing */
        [data-testid="stPopoverBody"] [data-testid="stElementContainer"] {
            margin: 0 !important;
            padding: 0 !important;
        }

        /* Rename and Delete buttons */
        [data-testid="stPopoverBody"] .stButton > button {
            width: 100% !important;
            min-height: 2.1rem !important;

            background: transparent !important;
            color: #494949 !important;

            border: none !important;
            border-radius: 7px !important;
            box-shadow: none !important;

            text-align: left !important;
            justify-content: flex-start !important;

            padding: 0.35rem 0.55rem !important;
            font-size: 0.85rem !important;
            font-weight: 500 !important;
        }

        /* Menu button text */
        [data-testid="stPopoverBody"] .stButton > button p {
            color: #494949 !important;
            font-size: 0.85rem !important;
        }

        /* Hover */
        [data-testid="stPopoverBody"] .stButton > button:hover {
            background: #EEEAE6 !important;
            color: #333333 !important;
        }

        /* Hover text */
        [data-testid="stPopoverBody"] .stButton > button:hover p {
            color: #333333 !important;
        }

        /* ==========================================
        RENAME AND DELETE DIALOG BUTTONS
        ========================================== */

        /* Rename: Save — green */
        section[role="dialog"] [class*="st-key-rename_save"] button {
            background: #97B8A5 !important;
            color: #26352C !important;
            border: 1px solid #83A893 !important;
            border-radius: 9px !important;
        }

        /* Rename: Cancel — soft red */
        section[role="dialog"] [class*="st-key-rename_cancel"] button {
            background: #F5C5C1 !important;
            color: #713F3B !important;
            border: 1px solid #EAB0AB !important;
            border-radius: 9px !important;
        }

        /* Delete: Confirm — soft red */
        section[role="dialog"] [class*="st-key-delete_confirm"] button {
            background: #F5C5C1 !important;
            color: #713F3B !important;
            border: 1px solid #EAB0AB !important;
            border-radius: 9px !important;
        }

        /* Delete: Cancel — neutral grey */
        section[role="dialog"] [class*="st-key-delete_cancel"] button {
            background: #EEEAE6 !important;
            color: #494949 !important;
            border: 1px solid #DED9D3 !important;
            border-radius: 9px !important;
        }

        /* Hover effects */
        section[role="dialog"] [class*="st-key-rename_save"] button:hover {
            background: #85AB96 !important;
        }

        section[role="dialog"] [class*="st-key-rename_cancel"] button:hover,
        section[role="dialog"] [class*="st-key-delete_confirm"] button:hover {
            background: #EBAEAA !important;
        }

        section[role="dialog"] [class*="st-key-delete_cancel"] button:hover {
            background: #E2DDD7 !important;
        }

        /* Button text */
        section[role="dialog"] [class*="st-key-rename_save"] button p,
        section[role="dialog"] [class*="st-key-rename_cancel"] button p,
        section[role="dialog"] [class*="st-key-delete_confirm"] button p,
        section[role="dialog"] [class*="st-key-delete_cancel"] button p {
            color: inherit !important;
        }

        /* Raised account menu buttons */
        .st-key-sidebar_account_guest button,
        .st-key-sidebar_account_logged_in button {
            border: 1px solid #D5B69B !important;
            border-radius: 9px !important;
            box-shadow: 0 2px 4px rgba(73, 61, 50, 0.13) !important;
            font-weight: 600 !important;
            transition: all 0.2s ease !important;
        }

        /* Guest button */
        .st-key-sidebar_account_guest button {
            background: #F5F1D0 !important;
            border: 1px solid #E5DCA0 !important;
            color: #3F3F3F !important;
            border-radius: 10px !important;
            box-shadow: 0 3px 6px rgba(73, 61, 50, 0.10);
            transition: all 0.2s ease;
        }

        /* Logged-in button */
        .st-key-sidebar_account_logged_in button {
            background: #E2ECE4 !important;
            border: 1px solid #B8CEBE !important;
            color: #3F3F3F !important;
            border-radius: 10px !important;
            box-shadow: 0 3px 6px rgba(73, 61, 50, 0.10);
            transition: all 0.2s ease;
        }

        /* Guest hover */
        .st-key-sidebar_account_guest button:hover {
            background: #EEE8B9 !important;
            border-color: #D9CE82 !important;
            box-shadow: 0 5px 10px rgba(73, 61, 50, 0.16) !important;
            transform: translateY(-2px);
        }

        /* Logged-in hover */
        .st-key-sidebar_account_logged_in button:hover {
            background: #D3E3D7 !important;
            border-color: #A8C3AF !important;
            box-shadow: 0 5px 10px rgba(73, 61, 50, 0.16) !important;
            transform: translateY(-2px);
        }

        /* Keep button text readable */
        .st-key-sidebar_account_guest button p,
        .st-key-sidebar_account_logged_in button p {
            color: #3F3F3F !important;
        }

        .st-key-login-required-message [data-testid="stMarkdownContainer"] p {
            color: #2E1801 !important;
        }
        
        /* ==========================================
        AI PANELS
        ========================================== */
        .stVerticalBlock.st-key-direct_ai_card,
        .stVerticalBlock.st-key-concierge_ai_card {
            background:
                linear-gradient(rgba(38, 40, 42, 0.62), rgba(38, 40, 42, 0.62)) padding-box,
                conic-gradient(
                    from 180deg,
                    #B8C5CC,
                    #F0E4D2,
                    #9EADB6,
                    #B8C5CC
                ) border-box;

            border: 1.5px solid transparent !important;
            border-radius: 16px !important;
            padding: 10px 12px 8px !important;
            box-shadow:
                0 8px 24px rgba(35, 29, 25, 0.14),
                inset 0 1px 1px rgba(255, 255, 255, 0.16);
            transition: box-shadow 0.2s ease;
            backdrop-filter: blur(18px) saturate(140%);
            -webkit-backdrop-filter: blur(18px) saturate(140%);
        }

        /* Panel headings */
        .stVerticalBlock.st-key-direct_ai_card strong,
        .stVerticalBlock.st-key-concierge_ai_card strong {
            color: #FFFDF9 !important;
            font-size: 0.95rem;
            font-weight: 700;
        }

        /* Compact model buttons */
        .stVerticalBlock.st-key-direct_ai_card button,
        .stVerticalBlock.st-key-concierge_ai_card button {
            min-height: 36px !important;
            padding: 5px 7px !important;
            border-radius: 10px !important;
            font-size: 0.82rem !important;
            font-weight: 600 !important;
        }

        /* Selected model */
        .stVerticalBlock.st-key-direct_ai_card button[kind="primary"],
        .stVerticalBlock.st-key-concierge_ai_card button[kind="primary"] {
            background: #E1E5E8 !important;
            color: #25282A !important;
            border: 1.5px solid #FFFFFF !important;
            box-shadow: 0 2px 8px rgba(0, 0, 0, 0.22);
        }

        .stVerticalBlock.st-key-direct_ai_card button[kind="primary"] p,
        .stVerticalBlock.st-key-concierge_ai_card button[kind="primary"] p {
            color: #25282A !important;
            font-weight: 700 !important;
        }

        /* Unselected model */
        .stVerticalBlock.st-key-direct_ai_card button[kind="secondary"],
        .stVerticalBlock.st-key-concierge_ai_card button[kind="secondary"] {
            background: rgba(25, 27, 29, 0.55) !important;
            color: #FFFDF9 !important;
            border: 1px solid rgba(255, 255, 255, 0.28) !important;
            box-shadow: none;
        }

        .stVerticalBlock.st-key-direct_ai_card button[kind="secondary"] p,
        .stVerticalBlock.st-key-concierge_ai_card button[kind="secondary"] p {
            color: #FFFDF9 !important;
        }

        /* Smooth button movement */
        .stVerticalBlock.st-key-direct_ai_card button,
        .stVerticalBlock.st-key-concierge_ai_card button {
            transition:
                transform 0.18s ease,
                box-shadow 0.18s ease,
                background-color 0.18s ease,
                border-color 0.18s ease;
        }

        /* Lift on hover */
        .stVerticalBlock.st-key-direct_ai_card button:hover,
        .stVerticalBlock.st-key-concierge_ai_card button:hover {
            transform: translateY(-2px);
            box-shadow: 0 4px 10px rgba(0, 0, 0, 0.22);
        }

        /* Unselected hover */
        .stVerticalBlock.st-key-direct_ai_card button[kind="secondary"]:hover,
        .stVerticalBlock.st-key-concierge_ai_card button[kind="secondary"]:hover {
            background: rgba(255, 255, 255, 0.22) !important;
            border-color: #ebf21b !important;
        }

    </style>
    """, unsafe_allow_html=True)
