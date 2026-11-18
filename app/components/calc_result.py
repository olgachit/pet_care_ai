import streamlit as st

def render_recommendation_card(form_data: dict):

    weight_kg = form_data.get("weight_kg")
    age = form_data.get("age", "Adult")
    activity = form_data.get("activity", "Moderate")
    species = form_data.get("species", "dog")

    if not weight_kg:
        st.markdown("""
            <div class="empty-result">
                <div class="empty-icon">♧</div>
                <p>
                    Pick a breed or enter your pet's weight
                    to see the daily recommendation.
                </p>
            </div>
        """, unsafe_allow_html=True)
        return

    elif not age or not activity or not species:
        missing = []
        if not species:
             missing.append("species")
        if not age:
            missing.append("age")
        if not activity:
            missing.append("activity level")

        if len(missing) > 2:
            missing[-1] = "and " + missing[-1]

        st.markdown(f"""
            <div class="empty-result">
                <div class="empty-icon">♧</div>
                <p>
                    Select your pet's {" , ".join(missing)}
                    to see the daily recommendation.
                </p>
            </div>
        """, unsafe_allow_html=True)
        return

    # Calculate caloric and portion requirements
    rer = 70 * (float(weight_kg) ** 0.75)

    if species == "cat":
        if age in ["Puppy", "Kitten"]:
            growth = {
                "Low": 2.0,
                "Moderate": 2.5,
                "High": 3.0
            }
            mult = growth[activity]
        elif age == "Senior":
            mult = 1.1
        else: # Adult 
            cat_activity = {"Low": 1.0, "Moderate": 1.2, "High": 1.4}
            mult = cat_activity.get(activity, 1.2)
    else: # Dog
        if age in ["Puppy", "Kitten"]:
            growth = {
                "Low": 2.0,
                "Moderate": 2.5,
                "High": 3.0
            }
            mult = growth[activity]
        elif age == "Senior":
            mult = 1.2
        else: # Adult dog
            dog_activity = {"Low": 1.3, "Moderate": 1.6, "High": 1.8}
            mult = dog_activity.get(activity, 1.6)

    # Calculate Daily Calories
    daily_kcal = round(rer * mult)
    
    # Portion Calculations
    if species == "cat":
        kcal_per_gram = 4.0
    else:
        kcal_per_gram = 3.6

    dry_food_grams = round(daily_kcal / kcal_per_gram)
    cups = round(dry_food_grams / 100, 1) # 1 cup = 100 grams
    per_meal = round(dry_food_grams / 2)

    # Big Kcal Display
    st.markdown(
        f"""
        <div class="hero-header">
            <div class="hero-label">DAILY RECOMMENDATION</div>
            <div class="hero-stat">
                {daily_kcal}
                <span class="hero-unit">kcal</span>
            </div>
            <div class="hero-subtitle">
                {weight_kg} kg · {age} · {activity.lower()} activity
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown(
        f"""
        <div class="metric-grid">
            <div class="metric-item">
                <div class="metric-value">{dry_food_grams} <span>g</span></div>
                <div class="metric-label">DRY FOOD</div>
            </div>
            <div class="metric-item">
                <div class="metric-value">{cups} <span>cups</span></div>
                <div class="metric-label">APPROX.</div>
            </div>
            <div class="metric-item">
                <div class="metric-value">{per_meal} <span>g</span></div>
                <div class="metric-label">× 2 MEALS</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    # Recommendation Details List

    # Dynamic guidance list based on species
    if species == "dog":
        guidance = [
            f"Resting need {round(rer)} kcal × {mult} for life stage and activity. Based on dry food at roughly {kcal_per_gram} kcal per gram.",
            "Two measured meals a day suit most adult dogs, with fresh water always available.",
            "If you mix wet food in, count its calories and take them off the dry portion.",
            "Weigh the portion instead of eyeballing it, and keep treats under a tenth of the daily calories."
        ]
    else:
        guidance = [
            f"Resting need {round(rer)} kcal × {mult} for life stage and activity. Based on dry food at roughly {kcal_per_gram} kcal per gram.",
            "Two meals a day suit most adult cats; cats graze better than dogs do, so keep portions measured.",
            "Wet food adds water and is worth mixing in — just remove its calories from the dry amount.",
            "Weigh the portion instead of eyeballing it, and keep treats under a tenth of the daily calories."
        ]

    guidance_html = "".join(
        f'<li>{item}</li>' for item in guidance
    )

    # Add prompt for AI assistant guidance (commented out for now)
    #prompt = (
    #    f"My pet is a {species}, weighs {weight_kg} kg, "
    #    f"is {age}, and has {activity} activity. "
    #    f"The recommendation is {daily_kcal} kcal "
    #    f"and {dry_food_grams} grams of food."
    #    f"How should I split it across meals and what should I watch?"
    #)

    # encoded = urllib.parse.urlencode({"prompt": prompt})

    st.markdown(
        f"""
        <div class="recommendation-details">
            <ul class="guidance-list">
                {guidance_html}
            </ul>
            <a href="ai_assistant" target="_self" class="assistant-link">
                Ask the assistant about this plan <span>→</span>
            </a>
            <div class="disclaimer">
                A starting point, not a prescription — adjust by about 10%
                every fortnight until the ribs are easy to feel but not see.
                Ask your vet for anything health-related.
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )