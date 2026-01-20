"""
Configuration settings for the Meme Generator
"""

import os
from pathlib import Path

# Base directory
BASE_DIR = Path(__file__).resolve().parent.parent


def get_database_url():
    """
    Get database URL with proper SSL settings for Neon.
    Neon requires SSL connections.
    """
    url = os.getenv("DATABASE_URL", "sqlite:///meme_generator_dev.db")

    # If it's a Neon URL and doesn't have sslmode, add it
    if "neon.tech" in url and "sslmode" not in url:
        separator = "&" if "?" in url else "?"
        url = f"{url}{separator}sslmode=require"

    return url


class Config:
    """Base configuration"""
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key-change-in-production")

    # Database (Neon Serverless PostgreSQL)
    SQLALCHEMY_DATABASE_URI = get_database_url()
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # SQLAlchemy engine options for Neon connection pooling
    SQLALCHEMY_ENGINE_OPTIONS = {
        "pool_pre_ping": True,  # Verify connections before using
        "pool_recycle": 300,    # Recycle connections after 5 minutes
    }

    # File uploads
    UPLOAD_FOLDER = BASE_DIR / "uploads"
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max
    ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "webp"}

    # Meme templates directory
    TEMPLATES_DIR = BASE_DIR.parent / "data" / "meme_templates"

    # AI Providers API Keys
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
    ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
    GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "")

    # Default providers
    DEFAULT_TEXT_PROVIDER = os.getenv("DEFAULT_TEXT_PROVIDER", "openai")
    DEFAULT_IMAGE_PROVIDER = os.getenv("DEFAULT_IMAGE_PROVIDER", "openai")

    # Generation settings
    MAX_MEME_TEXT_LENGTH = 200
    DEFAULT_IMAGE_SIZE = "1024x1024"


class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    # In dev, use DATABASE_URL from .env (Neon) or fallback to SQLite
    SQLALCHEMY_DATABASE_URI = get_database_url()


class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False


class TestingConfig(Config):
    """Testing configuration"""
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"


config = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "testing": TestingConfig,
    "default": DevelopmentConfig
}
