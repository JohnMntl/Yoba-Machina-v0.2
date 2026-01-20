"""
Meme Generator Application
AI-powered meme generation with multi-provider support
"""

from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS

db = SQLAlchemy()


def create_app(config_name: str = "development"):
    """Application factory pattern"""
    app = Flask(__name__)

    # Load config
    from app.config import config
    app.config.from_object(config[config_name])

    # Initialize extensions
    db.init_app(app)
    CORS(app)

    # Register blueprints
    from app.api.routes import api_bp
    app.register_blueprint(api_bp, url_prefix="/api/v1")

    # Create tables
    with app.app_context():
        db.create_all()

    return app
