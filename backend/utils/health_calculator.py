"""Health score calculation engine with weighted scoring across multiple dimensions."""


def calculate_bmi(weight_kg, height_cm):
    """Calculate BMI from weight (kg) and height (cm)."""
    if height_cm <= 0:
        return 0
    height_m = height_cm / 100
    return round(weight_kg / (height_m ** 2), 1)


def get_bmi_category(bmi):
    """Get BMI category label."""
    if bmi < 18.5:
        return 'Underweight'
    elif bmi < 25:
        return 'Normal'
    elif bmi < 30:
        return 'Overweight'
    else:
        return 'Obese'


def calculate_health_score(profile):
    """
    Calculate comprehensive health score (0-100) based on multiple lifestyle factors.
    
    Scoring breakdown:
    - BMI: 0-20 points
    - Sleep: 0-20 points
    - Exercise: 0-20 points
    - Hydration: 0-15 points
    - Diet: 0-15 points
    - Stress: 0-10 points
    - Deductions for smoking/alcohol
    """
    score = 0

    # --- BMI Score (0-20) ---
    bmi = calculate_bmi(profile.get('weight', 70), profile.get('height', 170))
    if 18.5 <= bmi <= 24.9:
        score += 20
    elif 25 <= bmi <= 29.9 or 17 <= bmi < 18.5:
        score += 12
    elif 30 <= bmi <= 34.9 or 16 <= bmi < 17:
        score += 6
    else:
        score += 2

    # --- Sleep Score (0-20) ---
    sleep = profile.get('sleep_hours', 6)
    if 7 <= sleep <= 9:
        score += 20
    elif 6 <= sleep < 7 or 9 < sleep <= 10:
        score += 14
    elif 5 <= sleep < 6:
        score += 8
    else:
        score += 3

    # --- Exercise Score (0-20) ---
    exercise = profile.get('exercise_frequency', 'none')
    exercise_scores = {
        'daily': 20,
        '4-6 times/week': 17,
        '2-3 times/week': 13,
        'once a week': 8,
        'rarely': 4,
        'none': 1
    }
    score += exercise_scores.get(exercise, 5)

    # --- Hydration Score (0-15) ---
    water = profile.get('water_intake', 4)
    if water >= 8:
        score += 15
    elif water >= 6:
        score += 12
    elif water >= 4:
        score += 8
    elif water >= 2:
        score += 5
    else:
        score += 2

    # --- Diet Score (0-15) ---
    diet = profile.get('diet_type', 'mixed').lower()
    diet_scores = {
        'balanced': 15, 'mediterranean': 15, 'vegetarian': 14,
        'vegan': 13, 'high protein': 11, 'keto': 10,
        'mixed': 9, 'irregular': 4, 'junk food': 3
    }
    score += diet_scores.get(diet, 8)

    # --- Stress Score (0-10) ---
    stress = profile.get('stress_level', 5)
    score += max(0, 10 - stress)

    # --- Deductions ---
    smoking = profile.get('smoking_status', 'no').lower()
    if smoking in ['yes', 'regular']:
        score -= 12
    elif smoking == 'occasional':
        score -= 6

    alcohol = profile.get('alcohol_consumption', 'none').lower()
    if alcohol in ['heavy', 'regular']:
        score -= 8
    elif alcohol in ['moderate', 'occasional']:
        score -= 3

    return max(0, min(100, round(score)))


def get_health_category(score):
    """Get health category based on score."""
    if score >= 80:
        return 'Excellent'
    elif score >= 60:
        return 'Good'
    elif score >= 40:
        return 'Average'
    else:
        return 'Poor'


def get_category_color(category):
    """Get color associated with health category."""
    return {
        'Excellent': '#22c55e',
        'Good': '#0ea5e9',
        'Average': '#f59e0b',
        'Poor': '#ef4444'
    }.get(category, '#6b7280')


def get_score_breakdown(profile):
    """Get detailed breakdown of health score components."""
    bmi = calculate_bmi(profile.get('weight', 70), profile.get('height', 170))
    
    breakdown = {
        'bmi': {'value': bmi, 'category': get_bmi_category(bmi), 'max_score': 20},
        'sleep': {'value': profile.get('sleep_hours', 6), 'unit': 'hours', 'max_score': 20},
        'exercise': {'value': profile.get('exercise_frequency', 'none'), 'max_score': 20},
        'hydration': {'value': profile.get('water_intake', 4), 'unit': 'glasses', 'max_score': 15},
        'diet': {'value': profile.get('diet_type', 'mixed'), 'max_score': 15},
        'stress': {'value': profile.get('stress_level', 5), 'scale': '1-10', 'max_score': 10},
    }
    return breakdown
