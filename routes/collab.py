from flask import Blueprint, request, jsonify
from extensions import db
from models import CollaborationRequest, Idea
from flask_jwt_extended import jwt_required, get_jwt_identity

collab_bp = Blueprint('collab', __name__)

@collab_bp.route('/request', methods=['POST'])
@jwt_required()
def request_collab():
    user_id = get_jwt_identity()
    data = request.get_json()
    idea_id = data.get('idea_id')
    idea = Idea.query.get(idea_id)
    if not idea:
        return jsonify({'message':'Idea not found'}), 404
    # create request
    req = CollaborationRequest(idea_id=idea_id, requester_id=int(user_id))
    db.session.add(req)
    db.session.commit()
    return jsonify({'message':'Request created','request':req.to_dict()}),201

@collab_bp.route('/requests/<int:idea_id>', methods=['GET'])
def get_requests(idea_id):
    reqs = CollaborationRequest.query.filter_by(idea_id=idea_id).all()
    return jsonify([r.to_dict() for r in reqs]), 200
