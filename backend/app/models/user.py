"""
User and Profile models
"""

from datetime import datetime
from app import db


class User(db.Model):
    """
    User account model
    """
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    username = db.Column(db.String(50), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255))

    # OAuth
    oauth_provider = db.Column(db.String(50))  # twitter, google, etc.
    oauth_id = db.Column(db.String(255))

    # Status
    is_active = db.Column(db.Boolean, default=True)
    is_premium = db.Column(db.Boolean, default=False)

    # Usage limits
    daily_generations = db.Column(db.Integer, default=0)
    total_generations = db.Column(db.Integer, default=0)

    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime)

    # Relationships
    profile = db.relationship("UserProfile", backref="user", uselist=False, cascade="all, delete-orphan")
    generations = db.relationship("Generation", backref="user", lazy="dynamic")

    def __repr__(self):
        return f"<User {self.username}>"

    def to_dict(self):
        return {
            "id": self.id,
            "username": self.username,
            "email": self.email,
            "is_premium": self.is_premium,
            "total_generations": self.total_generations,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }


class UserProfile(db.Model):
    """
    Extended user profile for RAG-based content personalization
    """
    __tablename__ = "user_profiles"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, unique=True)

    # Basic info
    display_name = db.Column(db.String(100))
    bio = db.Column(db.Text)
    avatar_url = db.Column(db.String(500))

    # Content preferences for RAG
    interests = db.Column(db.JSON, default=list)  # ["crypto", "gaming", "tech"]
    favorite_meme_styles = db.Column(db.JSON, default=list)  # ["sarcastic", "wholesome"]
    preferred_topics = db.Column(db.JSON, default=list)  # ["defi", "nft", "web3"]

    # Social profiles for repurposing
    twitter_handle = db.Column(db.String(100))
    twitter_bio = db.Column(db.Text)
    twitter_topics = db.Column(db.JSON, default=list)

    # Content style analysis (populated by AI)
    writing_style = db.Column(db.Text)  # AI-analyzed writing style
    humor_type = db.Column(db.String(50))  # sarcastic, wholesome, dark, absurd
    tone_keywords = db.Column(db.JSON, default=list)

    # Visual preferences
    preferred_colors = db.Column(db.JSON, default=list)
    preferred_fonts = db.Column(db.JSON, default=list)

    # RAG embeddings reference (for vector search)
    embedding_id = db.Column(db.String(255))  # Reference to vector DB

    # Timestamps
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f"<UserProfile for user {self.user_id}>"

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "display_name": self.display_name,
            "bio": self.bio,
            "interests": self.interests,
            "favorite_meme_styles": self.favorite_meme_styles,
            "preferred_topics": self.preferred_topics,
            "twitter_handle": self.twitter_handle,
            "humor_type": self.humor_type
        }
