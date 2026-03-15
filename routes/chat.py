from flask import Blueprint, request, jsonify
from extensions import socketio, db
from models import Message, User
from flask_jwt_extended import decode_token
from flask_socketio import emit, join_room, leave_room
import datetime

chat_bp = Blueprint('chat', __name__)

# HTTP endpoint to get room history
@chat_bp.route('/history/<room>', methods=['GET'])
def history(room):
    msgs = Message.query.filter_by(room=room).order_by(Message.timestamp.asc()).all()
    return jsonify([m.to_dict() for m in msgs]),200

# SocketIO events handled below - set up in the main app context
@socketio.on('connect')
def on_connect(auth):
    # auth can include {'token': '...'} from client
    token = None
    if auth and isinstance(auth, dict):
        token = auth.get('token')
    if not token:
        # reject connection
        return False
    try:
        decoded = decode_token(token)
        user_id = decoded.get('sub') or decoded.get('identity') or decoded.get('user_id')
        # store user_id in session
        # flask-socketio stores session in 'request' context, but here we'll emit welcome
        emit('connected', {'user_id': user_id})
    except Exception as e:
        return False

@socketio.on('join')
def on_join(data):
    room = data.get('room')
    join_room(room)
    emit('status', {'msg': f'User joined room {room}'}, room=room)

@socketio.on('leave')
def on_leave(data):
    room = data.get('room')
    leave_room(room)
    emit('status', {'msg': f'User left room {room}'}, room=room)

@socketio.on('message')
def on_message(data):
    room = data.get('room')
    token = data.get('token')
    content = data.get('content')
    try:
        decoded = decode_token(token)
        user_id = int(decoded.get('sub'))
    except:
        user_id = None
    if not room or not content or not user_id:
        return
    msg = Message(room=room, sender_id=user_id, content=content)
    db.session.add(msg)
    db.session.commit()
    payload = {'room': room, 'sender_id': user_id, 'content': content, 'timestamp': msg.timestamp.isoformat()}
    emit('message', payload, room=room)
