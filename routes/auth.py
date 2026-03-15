from flask import Blueprint, request, jsonify
from extensions import db
from models import User
from flask_jwt_extended import create_access_token
import datetime

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    if not data.get('email') or not data.get('password') or not data.get('name'):
        return jsonify({'message':'name, email, password required'}), 400
    if User.query.filter_by(email=data['email']).first():
        return jsonify({'message':'User already exists'}), 400

    user = User(name=data['name'], email=data['email'], college=data.get('college'), skills=data.get('skills'))
    user.set_password(data['password'])
    db.session.add(user)
    db.session.commit()
    return jsonify({'message':'registered', 'user':user.to_dict()}), 201

@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    user = User.query.filter_by(email=data.get('email')).first()
    if not user or not user.check_password(data.get('password')):
        return jsonify({'message':'Invalid credentials'}), 401
    access_token = create_access_token(identity=str(user.id), expires_delta=datetime.timedelta(days=7))
    return jsonify({'access_token':access_token, 'user':user.to_dict()}), 200
