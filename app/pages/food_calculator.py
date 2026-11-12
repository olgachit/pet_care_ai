import streamlit as st
from src.services.breed_service import BreedService
from components.calc_form import render_calc_form
from components.calc_result import render_recommendation_card

# Cache service instance in session state
if "breed_service" not in st.session_state:
    st.session_state.breed_service = BreedService()

def load_food_calculator_styles():
    st.markdown("""
        <style>
        .input-label {
            font-size: 13px;
            font-weight: 600;
            letter-spacing: 3px;
            color: #777777;
            text-transform: uppercase;
            margin-bottom: 12px;
        }
        
        /* input and result cards */
        
        .st-key-input_card,
        .st-key-result_card {
            background: #FFFFFF;
            border: 1px solid #E7E5E4;
            border-radius: 40px;
            overflow: hidden;
        }
        
        /* Input card */
        
        .st-key-input_card {
            padding: 30px 36px;
            min-height: 500px;
        }
        
        /* Result card */
        
        .st-key-result_card {
            padding: 0;
            min-height: 500px;
        }

        /* result header */
        
        .hero-header {
            background: #FBECEB;
            padding: 36px 24px 32px;
            text-align: center;
            margin: 0;
        }
        
        .hero-label {
            font-size: 15px;
            letter-spacing: 3px;
            color: #777777;
            font-weight: 500;
        }
        
        .hero-stat {
            font-size: 68px;
            font-weight: 800;
            line-height: 1.2;
            letter-spacing: -3px;
            color: #333333;
            margin: 8px 0;
        }
        
        .hero-unit {
            font-size: 22px;
            font-weight: 400;
            color: #777777;
            letter-spacing: 0;
        }
        
        .hero-subtitle {
            font-size: 16px;
            color: #858585;
        }
        
        
        /* metrics */
        
        .metric-grid {
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            background: #FFFFFF;
            border-bottom: 1px solid #E7E5E4;
        }
        
        .metric-item {
            text-align: center;
            padding: 25px 8px;
        }
        
        .metric-item + .metric-item {
            border-left: 1px solid #E7E5E4;
        }
        
        .metric-value {
            font-size: 26px;
            font-weight: 750;
            color: #333333;
        }
        
        .metric-value span {
            font-size: 17px;
            font-weight: 400;
            color: #858585;
        }
        
        .metric-label {
            font-size: 13px;
            color: #858585;
            margin-top: 7px;
            letter-spacing: 0.3px;
        }
        
        /* food recommendation */
        
        .recommendation-details {
            padding: 22px 32px 28px;
        }
        
        .guidance-list {
            list-style: none;
            padding: 0;
            margin: 12px 0 28px;
        }
        
        .guidance-list li {
            position: relative;
            padding-left: 36px;
            margin-bottom: 16px;
            font-size: 15px;
            line-height: 1.8;
            color: #777777;
        }
        
        .guidance-list li::before {
            content: "✓";
            position: absolute;
            left: 0;
            color: #9AB9AE;
            font-size: 20px;
            font-weight: 600;
        }

        /* layout */
        
        @media (max-width: 768px) {
            .block-container {
                padding: 1rem;
            }
            .page-heading h1 {
                font-size: 30px;
            }
            .st-key-input_card {
                padding: 22px;
            }
            .hero-stat {
                font-size: 52px;
            }
            .recommendation-details {
                padding: 20px;
            }
            .metric-value {
                font-size: 19px;
            }
        }
        
        .empty-result {
            min-height: 300px;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            text-align: center;
            padding: 30px;
        }
        
        .empty-icon {
            background: #FBE1DF;
            width: 66px;
            height: 66px;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 28px;
            margin-bottom: 15px;
        }
        
        .empty-result p {
            color: #858585;
            max-width: 330px;
            font-size: 15px;
            line-height: 1.6;
        }
        </style>
    """, unsafe_allow_html=True)

def show_food_calculator():
    load_food_calculator_styles()
    st.markdown("""
        <div class="page-heading">
            <div class="page-heading-label">FOOD CALCULATOR</div>
            <h1>How much should they eat?</h1>
            <p>
                A daily starting point built from weight, age and activity —
                the same numbers a feeding chart is based on, tailored to
                your pet instead of a bag.
            </p>
        </div>
    """, unsafe_allow_html=True)

    # Application Layout
    left_col, right_col = st.columns([1, 1], gap="large")

    with left_col:
        with st.container(key="input_card"):
            form_data = render_calc_form(st.session_state.breed_service)

    with right_col:
        with st.container(key="result_card"):
            render_recommendation_card(form_data)

show_food_calculator()