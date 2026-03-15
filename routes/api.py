from flask import Blueprint, jsonify
from models import Idea, User, CollaborationRequest
api_bp = Blueprint('api', __name__)

@api_bp.route('/dashboard', methods=['GET'])
def dashboard():
    total_users = User.query.count()
    total_ideas = Idea.query.count()
    pending_requests = CollaborationRequest.query.filter_by(status='pending').count()
    return jsonify({'users': total_users, 'ideas': total_ideas, 'pending_requests': pending_requests}),200
