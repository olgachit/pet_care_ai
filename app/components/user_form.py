import streamlit as st

# Initialize Session State
if "step" not in st.session_state:
    st.session_state.step = 0
if "answers" not in st.session_state:
    st.session_state.answers = {}

def render_user_form():
    questions = [
        {
            "title": "Which pet are you open to?",
            "subtitle": "We will weigh dogs and cats against your answers.",
            "options": [
                {"label": "A dog", "desc": "Walks, training, company", "value": "dog"},
                {"label": "A cat", "desc": "Independent, quieter homes", "value": "cat"},
                {"label": "Either one", "desc": "Show me the best of both", "value": "either"},
            ]
        },
        {
            "title": "Where do you live?",
            "subtitle": "This helps us match pets suitable for your space.",
            "options": [
                {"label": "Apartment", "desc": "Limited outdoor space", "value": "apartment"},
                {"label": "Small house", "desc": "Small yard", "value": "small_house"},
                {"label": "Large house", "desc": "Big yard or outdoor space", "value": "large_house"},
            ]
        },
        {
            "title": "How much time can you give each day?",
            "subtitle": "Walks, play and training together.",
            "options": [
                {"label": "Under 30 minutes", "desc": "Prefer cozy indoor time", "value": "relaxed"},
                {"label": "30 to 60 minutes", "desc": "Regular daily walks", "value": "moderate"},
                {"label": "More than an hour", "desc": "Daily long runs or hikes", "value": "high"},
            ]
        },
        {
            "title": "How do you feel about grooming?",
            "subtitle": "Some pets need more grooming than others.",
            "options": [
                {"label": "Keep it minimal", "desc": "A quick brush now and then", "value": "low"},
                {"label": "Weekly is fine", "desc": None, "value": "moderate"},
                {"label": "I enjoy it", "desc": "Brushing, trims, coat care", "value": "high"},
            ]
        },
        {
            "title": "What size feels right?",
            "subtitle": "Some pets are better suited for small spaces.",
            "options": [
                {"label": "Small", "desc": None, "value": "small"},
                {"label": "Medium", "desc": None, "value": "medium"},
                {"label": "Large", "desc": None, "value": "large"},
                {"label": "No preference", "desc": None, "value": "no_preference"},
            ]
        },
        {
            "title": "Are there children under 10 at home?",
            "subtitle": "Some pets are better suited for families.",
            "options": [
                {"label": "Yes", "desc": None, "value": "true"},
                {"label": "No", "desc": None, "value": "false"},
            ]
        },
        {
            "title": "Are there other pets at home?",
            "subtitle": "Some pets are better suited for families.",
            "options": [
                {"label": "Yes", "desc": None, "value": "true"},
                {"label": "No", "desc": None, "value": "false"},
            ]
        }
    ]

    total_steps = len(questions)

    if st.session_state.step >= total_steps:
        st.success("Quiz Completed!")
        st.write("### Your Saved Answers:")
        st.json(st.session_state.answers)
        
        if st.button("Restart Quiz"):
            st.session_state.step = 0
            st.session_state.answers = {}
            st.rerun()

    else:
        current_idx = st.session_state.step
        q = questions[current_idx]

        st.markdown(f"""
                <div class="page-heading">
                    <div class="input-label">STEP {current_idx + 1} OF {total_steps}</div>
                    <h1>{q['title']}</h1>
                    <p>
                        {q['subtitle']}
                    </p>
                </div>
            """, unsafe_allow_html=True)

        # Dynamic Progress Bar
        progress_val = ((current_idx + 1) / total_steps) * 100

        st.markdown(f"""
        <div class="custom-progress-container">
            <div class="custom-progress-bar" style="width:{progress_val}%"></div>
        </div>
        """, unsafe_allow_html=True)
        st.markdown("---")

        # Option Buttons
        for i, opt in enumerate(q["options"]):
            button_text = f"**{opt['label']}**  \n*{opt['desc']}*"
            
            if st.button(button_text, key=f"q_{current_idx}_opt_{i}", use_container_width=True):
                st.session_state.answers[f"step_{current_idx + 1}"] = opt["value"]
                st.session_state.step += 1

                st.rerun()

        if current_idx > 0:
            with st.container(key="back_button_container"):
                if st.button("← Previous question", key="back_button"):
                    st.session_state.step -= 1
                    st.rerun()