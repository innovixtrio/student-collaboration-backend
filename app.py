from flask import Flask
from flask_cors import CORS
import os
from extensions import db, jwt, socketio

def create_app():
    app = Flask(__name__, static_folder=None)

    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key')
    app.config['JWT_SECRET_KEY'] = os.environ.get('JWT_SECRET_KEY', 'student_startup_collab_super_secure_jwt_secret_key_2026')
    app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///data.db')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    CORS(app)

    # init extensions
    db.init_app(app)
    jwt.init_app(app)
    socketio.init_app(app, manage_session=False)

    # import models so tables are created
    from models import User, Idea, CollaborationRequest, Message

    with app.app_context():
        db.create_all()

    # register blueprints
    from routes.auth import auth_bp
    from routes.ideas import ideas_bp
    from routes.collab import collab_bp
    from routes.api import api_bp
    from routes.chat import chat_bp

    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(ideas_bp, url_prefix='/api/ideas')
    app.register_blueprint(collab_bp, url_prefix='/api/collab')
    app.register_blueprint(api_bp, url_prefix='/api')
    app.register_blueprint(chat_bp, url_prefix='/api/chat')

    @app.route('/')
    def index():
        return {'message':'Student Startup Collaboration Backend'}, 200

    return app

if __name__ == '__main__':
    app = create_app()
    # run with socketio
    socketio.run(app, host='0.0.0.0', port=5000, debug=True)
