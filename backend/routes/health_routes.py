"""Health profile, dashboard, risk prediction, simulation, and history routes."""
from flask import Blueprint, request, jsonify, send_file
from datetime import datetime, timezone
from database import get_db
from utils.auth_helpers import token_required
from utils.health_calculator import (
    calculate_bmi, get_bmi_category, calculate_health_score,
    get_health_category, get_category_color, get_score_breakdown
)
from ml.risk_predictor import risk_predictor
import io

health_bp = Blueprint('health', __name__)


@health_bp.route('/health-profile', methods=['POST'])
@token_required
def save_health_profile():
    """Save or update user's health profile."""
    db = get_db()
    data = request.get_json()

    profile = {
        'user_id': request.user_id,
        'name': data.get('name', ''),
        'age': int(data.get('age', 25)),
        'gender': data.get('gender', 'other'),
        'height': float(data.get('height', 170)),
        'weight': float(data.get('weight', 70)),
        'sleep_hours': float(data.get('sleep_hours', 7)),
        'water_intake': int(data.get('water_intake', 6)),
        'exercise_frequency': data.get('exercise_frequency', 'none'),
        'stress_level': int(data.get('stress_level', 5)),
        'smoking_status': data.get('smoking_status', 'no'),
        'alcohol_consumption': data.get('alcohol_consumption', 'none'),
        'diet_type': data.get('diet_type', 'mixed'),
        'updated_at': datetime.now(timezone.utc)
    }

    # Upsert profile
    db.health_profiles.update_one(
        {'user_id': request.user_id},
        {'$set': profile, '$setOnInsert': {'created_at': datetime.now(timezone.utc)}},
        upsert=True
    )

    # Calculate and store health score
    score = calculate_health_score(profile)
    category = get_health_category(score)
    bmi = calculate_bmi(profile['weight'], profile['height'])

    score_record = {
        'user_id': request.user_id,
        'score': score,
        'category': category,
        'bmi': bmi,
        'bmi_category': get_bmi_category(bmi),
        'created_at': datetime.now(timezone.utc)
    }
    db.health_scores.insert_one(score_record)

    # Auto-predict risks
    risks = risk_predictor.predict(profile)
    risk_record = {
        'user_id': request.user_id,
        'predictions': risks,
        'created_at': datetime.now(timezone.utc)
    }
    db.risk_predictions.insert_one(risk_record)

    return jsonify({
        'message': 'Health profile saved successfully',
        'health_score': score,
        'category': category,
        'bmi': bmi,
        'bmi_category': get_bmi_category(bmi),
        'risks': risks
    })


@health_bp.route('/health-profile', methods=['GET'])
@token_required
def get_health_profile():
    """Get user's current health profile."""
    db = get_db()
    profile = db.health_profiles.find_one(
        {'user_id': request.user_id},
        {'_id': 0}
    )

    if not profile:
        return jsonify({'error': 'No health profile found. Please create one.'}), 404

    return jsonify({'profile': profile})


@health_bp.route('/dashboard', methods=['GET'])
@token_required
def get_dashboard():
    """Get comprehensive dashboard data."""
    db = get_db()

    profile = db.health_profiles.find_one({'user_id': request.user_id}, {'_id': 0})
    if not profile:
        return jsonify({'error': 'No health profile found', 'has_profile': False}), 404

    # Latest health score
    latest_score = db.health_scores.find_one(
        {'user_id': request.user_id},
        sort=[('created_at', -1)]
    )

    # Latest risk predictions
    latest_risks = db.risk_predictions.find_one(
        {'user_id': request.user_id},
        sort=[('created_at', -1)]
    )

    # Score history (last 10)
    score_history = list(db.health_scores.find(
        {'user_id': request.user_id},
        {'_id': 0, 'score': 1, 'bmi': 1, 'created_at': 1}
    ).sort('created_at', -1).limit(10))

    for item in score_history:
        if item.get('created_at'):
            item['created_at'] = item['created_at'].isoformat()

    # Latest AI recommendation
    latest_rec = db.ai_recommendations.find_one(
        {'user_id': request.user_id},
        sort=[('created_at', -1)]
    )

    bmi = calculate_bmi(profile['weight'], profile['height'])
    score = calculate_health_score(profile)
    category = get_health_category(score)
    breakdown = get_score_breakdown(profile)

    dashboard = {
        'has_profile': True,
        'profile': profile,
        'health_score': {
            'score': score,
            'category': category,
            'color': get_category_color(category),
            'breakdown': breakdown
        },
        'bmi': {
            'value': bmi,
            'category': get_bmi_category(bmi)
        },
        'risks': latest_risks.get('predictions', {}) if latest_risks else {},
        'score_history': list(reversed(score_history)),
        'latest_recommendation': latest_rec.get('recommendation', None) if latest_rec else None
    }

    return jsonify(dashboard)


@health_bp.route('/predict-risk', methods=['POST'])
@token_required
def predict_risk():
    """Predict disease risks based on current or custom profile."""
    db = get_db()
    data = request.get_json()

    if data and len(data) > 0:
        profile = data
    else:
        profile = db.health_profiles.find_one({'user_id': request.user_id}, {'_id': 0})
        if not profile:
            return jsonify({'error': 'No health profile found'}), 404

    risks = risk_predictor.predict(profile)

    risk_record = {
        'user_id': request.user_id,
        'predictions': risks,
        'created_at': datetime.now(timezone.utc)
    }
    db.risk_predictions.insert_one(risk_record)

    return jsonify({'risks': risks})


@health_bp.route('/simulate', methods=['POST'])
@token_required
def simulate():
    """Run what-if simulation comparing current vs modified lifestyle."""
    db = get_db()
    data = request.get_json()

    # Get current profile
    current_profile = db.health_profiles.find_one({'user_id': request.user_id}, {'_id': 0})
    if not current_profile:
        return jsonify({'error': 'No health profile found'}), 404

    # Create modified profile
    modified_profile = {**current_profile}
    changes = data.get('changes', {})
    for key, value in changes.items():
        if key in modified_profile:
            modified_profile[key] = value

    # Calculate scores
    current_score = calculate_health_score(current_profile)
    new_score = calculate_health_score(modified_profile)

    # Predict risks
    current_risks = risk_predictor.predict(current_profile)
    new_risks = risk_predictor.predict(modified_profile)

    # Build comparison
    comparison = {
        'current': {
            'score': current_score,
            'category': get_health_category(current_score),
            'risks': current_risks,
            'bmi': calculate_bmi(current_profile['weight'], current_profile['height'])
        },
        'simulated': {
            'score': new_score,
            'category': get_health_category(new_score),
            'risks': new_risks,
            'bmi': calculate_bmi(modified_profile.get('weight', current_profile['weight']),
                                 modified_profile.get('height', current_profile['height']))
        },
        'changes_applied': changes,
        'score_change': new_score - current_score
    }

    # Save simulation
    sim_record = {
        'user_id': request.user_id,
        'changes': changes,
        'comparison': comparison,
        'created_at': datetime.now(timezone.utc)
    }
    db.simulations.insert_one(sim_record)

    return jsonify(comparison)


@health_bp.route('/history', methods=['GET'])
@token_required
def get_history():
    """Get user's health history including scores, risks, and simulations."""
    db = get_db()

    scores = list(db.health_scores.find(
        {'user_id': request.user_id}, {'_id': 0}
    ).sort('created_at', -1).limit(20))

    risks = list(db.risk_predictions.find(
        {'user_id': request.user_id}, {'_id': 0}
    ).sort('created_at', -1).limit(20))

    simulations = list(db.simulations.find(
        {'user_id': request.user_id}, {'_id': 0}
    ).sort('created_at', -1).limit(10))

    recommendations = list(db.ai_recommendations.find(
        {'user_id': request.user_id}, {'_id': 0}
    ).sort('created_at', -1).limit(10))

    # Convert datetimes to ISO format
    for collection in [scores, risks, simulations, recommendations]:
        for item in collection:
            if item.get('created_at'):
                item['created_at'] = item['created_at'].isoformat()

    return jsonify({
        'scores': scores,
        'risks': risks,
        'simulations': simulations,
        'recommendations': recommendations
    })


@health_bp.route('/download-report', methods=['GET'])
@token_required
def download_report():
    """Generate and download a PDF health report."""
    db = get_db()

    profile = db.health_profiles.find_one({'user_id': request.user_id}, {'_id': 0})
    if not profile:
        return jsonify({'error': 'No health profile found'}), 404

    score = calculate_health_score(profile)
    category = get_health_category(score)
    bmi = calculate_bmi(profile['weight'], profile['height'])
    risks = risk_predictor.predict(profile)

    try:
        from fpdf import FPDF

        pdf = FPDF()
        pdf.add_page()
        pdf.set_auto_page_break(auto=True, margin=15)

        # Title
        pdf.set_font('Helvetica', 'B', 24)
        pdf.set_text_color(0, 120, 120)
        pdf.cell(0, 15, 'AI Health Twin', ln=True, align='C')
        pdf.set_font('Helvetica', '', 12)
        pdf.set_text_color(100, 100, 100)
        pdf.cell(0, 8, 'Digital Health Report', ln=True, align='C')
        pdf.cell(0, 8, f'Generated: {datetime.now().strftime("%B %d, %Y")}', ln=True, align='C')
        pdf.ln(10)

        # Profile
        pdf.set_font('Helvetica', 'B', 16)
        pdf.set_text_color(0, 0, 0)
        pdf.cell(0, 10, 'Health Profile', ln=True)
        pdf.set_font('Helvetica', '', 11)
        pdf.cell(0, 7, f'Name: {profile.get("name", "N/A")}', ln=True)
        pdf.cell(0, 7, f'Age: {profile.get("age", "N/A")} | Gender: {profile.get("gender", "N/A")}', ln=True)
        pdf.cell(0, 7, f'Height: {profile.get("height")} cm | Weight: {profile.get("weight")} kg', ln=True)
        pdf.cell(0, 7, f'BMI: {bmi} ({get_bmi_category(bmi)})', ln=True)
        pdf.ln(5)

        # Health Score
        pdf.set_font('Helvetica', 'B', 16)
        pdf.cell(0, 10, f'Health Score: {score}/100 ({category})', ln=True)
        pdf.ln(5)

        # Risk Predictions
        pdf.set_font('Helvetica', 'B', 16)
        pdf.cell(0, 10, 'Risk Predictions', ln=True)
        pdf.set_font('Helvetica', '', 11)
        for disease, info in risks.items():
            name = disease.replace('_', ' ').title()
            pdf.cell(0, 7, f'{name}: {info["risk_percentage"]}% ({info["risk_level"]})', ln=True)
        pdf.ln(5)

        # Lifestyle
        pdf.set_font('Helvetica', 'B', 16)
        pdf.cell(0, 10, 'Lifestyle Summary', ln=True)
        pdf.set_font('Helvetica', '', 11)
        pdf.cell(0, 7, f'Sleep: {profile.get("sleep_hours")} hours', ln=True)
        pdf.cell(0, 7, f'Exercise: {profile.get("exercise_frequency")}', ln=True)
        pdf.cell(0, 7, f'Water Intake: {profile.get("water_intake")} glasses/day', ln=True)
        pdf.cell(0, 7, f'Diet: {profile.get("diet_type")}', ln=True)
        pdf.cell(0, 7, f'Stress Level: {profile.get("stress_level")}/10', ln=True)
        pdf.cell(0, 7, f'Smoking: {profile.get("smoking_status")}', ln=True)
        pdf.cell(0, 7, f'Alcohol: {profile.get("alcohol_consumption")}', ln=True)

        pdf_bytes = pdf.output()
        buffer = io.BytesIO(pdf_bytes)
        buffer.seek(0)

        return send_file(
            buffer,
            mimetype='application/pdf',
            as_attachment=True,
            download_name=f'health_report_{datetime.now().strftime("%Y%m%d")}.pdf'
        )
    except Exception as e:
        return jsonify({'error': f'Failed to generate PDF: {str(e)}'}), 500
