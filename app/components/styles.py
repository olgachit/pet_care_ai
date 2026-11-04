import streamlit as st

def apply_global_styles():
    st.markdown("""
    <style>
        /* Main application */
        .stApp {
            background-color: #FFFDF9;
            color: #3F3F3F;
        }

        /* Main content area */
        .block-container {
            padding-top: 2rem;
            padding-bottom: 3rem;
            max-width: 1200px;
        }

        /* Sidebar */
        [data-testid="stSidebar"] {
            background-color: #F8DEC3;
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
            height: 175px;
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
            background-color: #97b8a5;
        }

        .pet-card h3 {
            margin-top: 0;
            margin-bottom: 8px;
        }

        .pet-card p {
            margin-top: 0;
            margin-bottom: 6px;
        }

        /* Available badge */
        .available-badge {
            position: absolute;
            top: 14px;
            right: 14px;
            background-color: #D8F3DC;
            color: #237A3B;
            padding: 5px 10px;
            border-radius: 12px;
            font-size: 0.75rem;
            font-weight: 600;
        }

        /* AI Assistant button */
        .assistant-button {
            display: inline-flex;
            align-items: center;
            justify-content: center;
            gap: 6px;
            margin-top: 3px;
            background-color: #3f3f3f;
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
            background-color: #D48053;
            color: white !important;
            transform: translateY(-2px);
            box-shadow: 0 5px 10px rgba(241, 139, 126, 0.35);
        }

        /* Coming Soon cards */
        .pet-card-coming {
            position: relative;
            overflow: hidden;
        }

        /* Blur the card content */
        .pet-card-coming .card-content {
            filter: blur(3px);
            opacity: 0.65;
            user-select: none;
        }

        /* Translucent overlay */
        .pet-card-coming::after {
            content: "";
            position: absolute;
            inset: 0;
            background: rgba(255, 253, 249, 0.35);
            backdrop-filter: blur(1.5px);
            -webkit-backdrop-filter: blur(1.5px);
            pointer-events: none;
        }

        /* Keep the badge above the overlay */
        .pet-card-coming .coming-badge {
            position: absolute;
            z-index: 2;
            top: 50%;
            left: 50%;
            transform: translate(-50%, -50%);
            background-color: #F18B7E;
            color: white;
            padding: 7px 14px;
            border-radius: 12px;
            font-size: 0.8rem;
            font-weight: 600;
            white-space: nowrap;
            box-shadow: 0 2px 8px rgba(0,0,0,0.08);
        }

        /* Chat window boundary */
        .st-key-chat_window {
            background-color: #FFFFFF;
            border: 1px solid #E8DED5;
            border-radius: 16px;
            padding: 1.2rem;
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
        }

    </style>
    """, unsafe_allow_html=True)
