"""AI Health Coach routes using Grok API (xAI)."""
from flask import Blueprint, request, jsonify
from datetime import datetime, timezone
from database import get_db
from utils.auth_helpers import token_required
from utils.health_calculator import calculate_bmi, calculate_health_score, get_health_category
import os

ai_bp = Blueprint('ai', __name__)


def get_grok_client():
    """Initialize and return the Groq client."""
    from openai import OpenAI
    return OpenAI(
        api_key=os.getenv('GROK_API_KEY'),
        base_url="https://api.groq.com/openai/v1"
    )


def build_health_prompt(profile, score, category, risks):
    """Build a detailed prompt from the user's health data."""
    bmi = calculate_bmi(profile.get('weight', 70), profile.get('height', 170))

    risk_text = ""
    for disease, info in risks.items():
        name = disease.replace('_', ' ').title()
        risk_text += f"  - {name}: {info['risk_percentage']}% ({info['risk_level']} risk)\n"

    prompt = f"""
Analyze this health profile and provide comprehensive, personalized health coaching:

PATIENT PROFILE:
- Age: {profile.get('age', 'N/A')} | Gender: {profile.get('gender', 'N/A')}
- Height: {profile.get('height', 'N/A')} cm | Weight: {profile.get('weight', 'N/A')} kg
- BMI: {bmi}

HEALTH METRICS:
- Health Score: {score}/100 ({category})
- Sleep: {profile.get('sleep_hours', 'N/A')} hours/night
- Exercise: {profile.get('exercise_frequency', 'N/A')}
- Water Intake: {profile.get('water_intake', 'N/A')} glasses/day
- Stress Level: {profile.get('stress_level', 'N/A')}/10
- Diet Type: {profile.get('diet_type', 'N/A')}
- Smoking: {profile.get('smoking_status', 'N/A')}
- Alcohol: {profile.get('alcohol_consumption', 'N/A')}

RISK PREDICTIONS:
{risk_text}

Please provide:
1. **Overall Health Assessment** — Brief analysis of current health status
2. **Personalized Diet Plan** — Daily meal suggestions based on profile
3. **Exercise Plan** — Weekly workout routine appropriate for fitness level
4. **Sleep Improvement Tips** — Specific actionable suggestions
5. **Stress Reduction Strategies** — Practical techniques
6. **Weekly Wellness Plan** — Day-by-day schedule
7. **Key Risk Mitigation** — Steps to reduce identified health risks
8. **3-Month Health Goals** — Achievable milestones

Format with clear headers and bullet points. Be specific, actionable, and encouraging.
"""
    return prompt


@ai_bp.route('/ai-coach', methods=['POST'])
@token_required
def ai_coach():
    """Get AI-powered health coaching recommendations from Grok."""
    db = get_db()

    # Get user's health profile
    profile = db.health_profiles.find_one({'user_id': request.user_id}, {'_id': 0})
    if not profile:
        return jsonify({'error': 'Please create a health profile first'}), 404

    # Check for API key
    api_key = os.getenv('GROK_API_KEY')
    if not api_key:
        return jsonify({'error': 'Grok API key not configured. Add GROK_API_KEY to .env file.'}), 500

    # Calculate current metrics
    score = calculate_health_score(profile)
    category = get_health_category(score)

    # Get latest risk predictions
    from ml.risk_predictor import risk_predictor
    risks = risk_predictor.predict(profile)

    # Build prompt
    prompt = build_health_prompt(profile, score, category, risks)

    # Optional custom question from user
    custom_question = request.get_json().get('question', '') if request.get_json() else ''
    if custom_question:
        prompt += f"\n\nAdditionally, the user asks: {custom_question}"

    try:
        client = get_grok_client()
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {
                    "role": "system",
                    "content": "You are a professional, empathetic health coach and wellness advisor. Provide evidence-based, personalized health recommendations. Be specific, actionable, and encouraging. Use clear formatting with headers and bullet points."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.7,
            max_tokens=2000
        )

        recommendation = response.choices[0].message.content

        # Save recommendation
        rec_record = {
            'user_id': request.user_id,
            'recommendation': recommendation,
            'health_score': score,
            'category': category,
            'custom_question': custom_question,
            'created_at': datetime.now(timezone.utc)
        }
        db.ai_recommendations.insert_one(rec_record)

        return jsonify({
            'recommendation': recommendation,
            'health_score': score,
            'category': category,
            'generated_at': datetime.now(timezone.utc).isoformat()
        })

    except Exception as e:
        return jsonify({'error': f'AI Coach error: {str(e)}'}), 500


@ai_bp.route('/ai-coach/quick', methods=['POST'])
@token_required
def ai_quick_tip():
    """Get a quick health tip based on a specific topic."""
    db = get_db()
    data = request.get_json()
    topic = data.get('topic', 'general wellness')

    profile = db.health_profiles.find_one({'user_id': request.user_id}, {'_id': 0})

    api_key = os.getenv('GROK_API_KEY')
    if not api_key:
        return jsonify({'error': 'Grok API key not configured'}), 500

    context = ""
    if profile:
        context = f"User is {profile.get('age')} years old, BMI {calculate_bmi(profile.get('weight', 70), profile.get('height', 170))}, exercises {profile.get('exercise_frequency', 'unknown')}, stress level {profile.get('stress_level', 5)}/10."

    try:
        client = get_grok_client()
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {
                    "role": "system",
                    "content": "You are a concise health advisor. Give brief, actionable tips in 3-5 bullet points."
                },
                {
                    "role": "user",
                    "content": f"Give me a quick health tip about: {topic}. {context}"
                }
            ],
            temperature=0.7,
            max_tokens=500
        )

        tip = response.choices[0].message.content
        return jsonify({'tip': tip, 'topic': topic})

    except Exception as e:
        return jsonify({'error': f'AI error: {str(e)}'}), 500
