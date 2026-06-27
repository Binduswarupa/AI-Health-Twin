"""
AI Health Twin — Main Flask Application
AI-Powered Digital Health Simulation Platform
"""
import os
from dotenv import load_dotenv
load_dotenv()

from flask import Flask, send_from_directory
from flask_cors import CORS

# Initialize Flask app
app = Flask(__name__, static_folder='../frontend', static_url_path='')
app.config['SECRET_KEY'] = os.getenv('FLASK_SECRET_KEY', 'dev-secret-key')
CORS(app, resources={r"/*": {"origins": "*"}})

# Register Blueprints
from routes.auth_routes import auth_bp
from routes.health_routes import health_bp
from routes.ai_routes import ai_bp

app.register_blueprint(auth_bp, url_prefix='/api')
app.register_blueprint(health_bp, url_prefix='/api')
app.register_blueprint(ai_bp, url_prefix='/api')


# ─── Serve Frontend Pages ───
@app.route('/')
def serve_index():
    return send_from_directory(app.static_folder, 'index.html')


@app.route('/<path:path>')
def serve_static(path):
    file_path = os.path.join(app.static_folder, path)
    if os.path.isfile(file_path):
        return send_from_directory(app.static_folder, path)
    return send_from_directory(app.static_folder, 'index.html')


# ─── Health Check ───
@app.route('/api/health', methods=['GET'])
def health_check():
    return {'status': 'healthy', 'service': 'AI Health Twin API'}


# ─── Error Handlers ───
@app.errorhandler(404)
def not_found(e):
    return {'error': 'Resource not found'}, 404


@app.errorhandler(500)
def server_error(e):
    return {'error': 'Internal server error'}, 500


if __name__ == '__main__':
    print("\n" + "="*50)
    print("  AI Health Twin — Server Starting")
    print("="*50)
    print(f"  Frontend: http://localhost:5000")
    print(f"  API Base: http://localhost:5000/api")
    print("="*50 + "\n")

    app.run(
        host='0.0.0.0',
        port=5000,
        debug=os.getenv('FLASK_DEBUG', 'True').lower() == 'true'
    )
