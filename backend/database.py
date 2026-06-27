"""Database module for MongoDB connection management."""
from pymongo import MongoClient
import os

_client = None
_db = None


def get_db():
    """Get the MongoDB database instance. Creates connection on first call."""
    global _client, _db
    if _db is None:
        uri = os.getenv('MONGODB_URI', 'mongodb://localhost:27017/ai_health_twin')
        _client = MongoClient(uri, serverSelectionTimeoutMS=5000)
        try:
            _db = _client.get_default_database()
        except Exception:
            _db = _client['ai_health_twin']
        if _db is None:
            _db = _client['ai_health_twin']
        # Create indexes
        _db.users.create_index('email', unique=True)
        _db.health_profiles.create_index('user_id')
        _db.health_scores.create_index([('user_id', 1), ('created_at', -1)])
        _db.risk_predictions.create_index([('user_id', 1), ('created_at', -1)])
        _db.simulations.create_index([('user_id', 1), ('created_at', -1)])
        _db.ai_recommendations.create_index([('user_id', 1), ('created_at', -1)])
    return _db


def close_db():
    """Close the MongoDB connection."""
    global _client, _db
    if _client:
        _client.close()
        _client = None
        _db = None
