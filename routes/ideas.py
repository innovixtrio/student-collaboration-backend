from flask import Blueprint, request, jsonify
from extensions import db
from models import Idea, User
from flask_jwt_extended import jwt_required, get_jwt_identity

ideas_bp = Blueprint('ideas', __name__)

@ideas_bp.route('/', methods=['GET'])
def list_ideas():
    # optional skill filter ?skill=python
    skill = request.args.get('skill')
    if skill:
        ideas = Idea.query.filter(Idea.skills_required.ilike(f'%{skill}%')).all()
    else:
        ideas = Idea.query.order_by(Idea.created_at.desc()).all()
    return jsonify([i.to_dict() for i in ideas]), 200

@ideas_bp.route('/', methods=['POST'])
@jwt_required()
def create_idea():
    user_id = get_jwt_identity()
    data = request.get_json()
    if not data.get('title') or not data.get('description'):
        return jsonify({'message':'title and description required'}), 400
    idea = Idea(title=data['title'], description=data['description'], skills_required=data.get('skills_required'), team_size=data.get('team_size',1), user_id=int(user_id))
    db.session.add(idea)
    db.session.commit()
    return jsonify({'message':'Idea created', 'idea':idea.to_dict()}), 201

@ideas_bp.route('/<int:idea_id>', methods=['GET'])
def get_idea(idea_id):
    idea = Idea.query.get(idea_id)
    if not idea:
        return jsonify({'message':'Not found'}), 404
    return jsonify(idea.to_dict()), 200
