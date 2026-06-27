"""Authentication routes: Register, Login, Logout, Profile."""
from flask import Blueprint, request, jsonify
from datetime import datetime, timezone
from database import get_db
from utils.auth_helpers import hash_password, check_password, create_token, token_required

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/register', methods=['POST'])
def register():
    """Register a new user account."""
    db = get_db()
    data = request.get_json()

    required = ['name', 'email', 'password']
    for field in required:
        if not data.get(field):
            return jsonify({'error': f'{field} is required'}), 400

    if len(data['password']) < 6:
        return jsonify({'error': 'Password must be at least 6 characters'}), 400

    if db.users.find_one({'email': data['email'].lower()}):
        return jsonify({'error': 'Email already registered'}), 409

    user = {
        'name': data['name'].strip(),
        'email': data['email'].lower().strip(),
        'password': hash_password(data['password']),
        'created_at': datetime.now(timezone.utc),
        'is_admin': False
    }

    result = db.users.insert_one(user)
    token = create_token(str(result.inserted_id), user['email'])

    return jsonify({
        'message': 'Registration successful',
        'token': token,
        'user': {
            'id': str(result.inserted_id),
            'name': user['name'],
            'email': user['email']
        }
    }), 201


@auth_bp.route('/login', methods=['POST'])
def login():
    """Authenticate user and return JWT token."""
    db = get_db()
    data = request.get_json()

    if not data.get('email') or not data.get('password'):
        return jsonify({'error': 'Email and password are required'}), 400

    user = db.users.find_one({'email': data['email'].lower().strip()})

    if not user or not check_password(data['password'], user['password']):
        return jsonify({'error': 'Invalid email or password'}), 401

    token = create_token(str(user['_id']), user['email'])

    return jsonify({
        'message': 'Login successful',
        'token': token,
        'user': {
            'id': str(user['_id']),
            'name': user['name'],
            'email': user['email']
        }
    })


@auth_bp.route('/me', methods=['GET'])
@token_required
def get_current_user():
    """Get current authenticated user's info."""
    db = get_db()
    from bson import ObjectId
    user = db.users.find_one({'_id': ObjectId(request.user_id)})

    if not user:
        return jsonify({'error': 'User not found'}), 404

    return jsonify({
        'user': {
            'id': str(user['_id']),
            'name': user['name'],
            'email': user['email'],
            'created_at': user.get('created_at', '').isoformat() if user.get('created_at') else None
        }
    })
