"""
Meme Template models
"""

from datetime import datetime, timezone
from app import db


class MemeTemplate(db.Model):
    """
    Represents a meme template with metadata about text positioning and AI context.
    Stores all information needed for AI to understand and generate memes.
    """
    __tablename__ = "meme_templates"

    id = db.Column(db.Integer, primary_key=True)

    # Basic info
    name = db.Column(db.String(100), nullable=False, unique=True)
    slug = db.Column(db.String(100), nullable=False, unique=True, index=True)
    description = db.Column(db.Text)

    # External references (e.g., Imgflip)
    external_id = db.Column(db.String(50), index=True)  # Imgflip ID
    external_url = db.Column(db.String(500))  # Original template URL

    # Image info
    image_path = db.Column(db.String(500), nullable=False)  # Local path
    image_url = db.Column(db.String(500))  # CDN/external URL
    width = db.Column(db.Integer, default=800)
    height = db.Column(db.Integer, default=600)
    box_count = db.Column(db.Integer, default=2)  # Number of text boxes

    # Categorization
    category = db.Column(db.String(50), index=True)  # comparison, reaction, progression, etc.
    template_type = db.Column(db.String(50), default="classic")  # classic, comparison, label, dialogue
    tags = db.Column(db.JSON, default=list)  # ["drake", "choice", "approval"]

    # Crypto-specific categorization
    crypto_tags = db.Column(db.JSON, default=list)  # ["trading", "hodl", "fomo", "degen"]
    sentiment = db.Column(db.JSON, default=list)  # ["bullish", "bearish", "neutral"]
    emotions = db.Column(db.JSON, default=list)  # ["sarcasm", "copium", "euphoria", "panic"]
    humor_type = db.Column(db.String(50))  # comparison, reaction, progression, revelation

    # AI Context - detailed descriptions for AI understanding
    ai_context = db.Column(db.Text)  # Full description of how the meme works
    usage_pattern = db.Column(db.Text)  # e.g., "top = bad choice, bottom = good choice"
    best_for = db.Column(db.JSON, default=list)  # ["comparing strategies", "showing bad vs good"]

    # Example content
    example_texts = db.Column(db.JSON, default=list)  # Generic examples
    crypto_examples = db.Column(db.JSON, default=list)  # Crypto-specific examples

    # Popularity metrics
    popularity_score = db.Column(db.Integer, default=0)
    captions_count = db.Column(db.Integer, default=0)  # From Imgflip
    usage_count = db.Column(db.Integer, default=0)  # Internal usage

    # Status
    is_active = db.Column(db.Boolean, default=True)
    is_featured = db.Column(db.Boolean, default=False)

    # Timestamps
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc),
                          onupdate=lambda: datetime.now(timezone.utc))

    # Relationships
    text_zones = db.relationship("TextZone", backref="template", lazy="dynamic", cascade="all, delete-orphan")
    generations = db.relationship("Generation", backref="template", lazy="dynamic")

    def __repr__(self):
        return f"<MemeTemplate {self.name}>"

    def to_dict(self, include_zones=True, include_examples=False):
        """Convert to dictionary for API responses."""
        data = {
            "id": self.id,
            "name": self.name,
            "slug": self.slug,
            "description": self.description,
            "external_id": self.external_id,
            "image_path": self.image_path,
            "image_url": self.image_url,
            "width": self.width,
            "height": self.height,
            "box_count": self.box_count,
            "category": self.category,
            "template_type": self.template_type,
            "tags": self.tags,
            "crypto_tags": self.crypto_tags,
            "sentiment": self.sentiment,
            "emotions": self.emotions,
            "humor_type": self.humor_type,
            "ai_context": self.ai_context,
            "usage_pattern": self.usage_pattern,
            "best_for": self.best_for,
            "popularity_score": self.popularity_score,
            "is_featured": self.is_featured,
        }

        if include_zones:
            data["text_zones"] = [zone.to_dict() for zone in self.text_zones]

        if include_examples:
            data["example_texts"] = self.example_texts
            data["crypto_examples"] = self.crypto_examples

        return data

    def to_ai_context(self):
        """Get context optimized for AI text generation."""
        return {
            "name": self.name,
            "description": self.description,
            "ai_context": self.ai_context,
            "usage_pattern": self.usage_pattern,
            "category": self.category,
            "emotions": self.emotions,
            "crypto_tags": self.crypto_tags,
            "best_for": self.best_for,
            "text_zones": [
                {"name": z.zone_name, "description": z.description}
                for z in self.text_zones
            ],
            "examples": self.crypto_examples or self.example_texts,
        }


class TextZone(db.Model):
    """
    Defines a text area within a meme template.
    Contains position, styling, and description for AI understanding.
    """
    __tablename__ = "text_zones"

    id = db.Column(db.Integer, primary_key=True)
    template_id = db.Column(db.Integer, db.ForeignKey("meme_templates.id"), nullable=False)

    # Zone identification
    zone_name = db.Column(db.String(50), nullable=False)  # e.g., "top", "bottom", "left", "right"
    zone_order = db.Column(db.Integer, default=0)  # Order for AI text generation
    description = db.Column(db.Text)  # AI hint: "The rejected/bad option", "The approved/good option"

    # Position (relative to image, 0-1 range or pixels)
    x = db.Column(db.Float, nullable=False)
    y = db.Column(db.Float, nullable=False)
    width = db.Column(db.Float, nullable=False)
    height = db.Column(db.Float, nullable=False)
    is_relative = db.Column(db.Boolean, default=True)  # True = 0-1 range, False = pixels

    # Text styling defaults
    font_size = db.Column(db.Integer, default=32)
    font_color = db.Column(db.String(20), default="#FFFFFF")
    font_family = db.Column(db.String(100), default="Impact")
    stroke_color = db.Column(db.String(20), default="#000000")
    stroke_width = db.Column(db.Integer, default=2)

    # Text alignment
    align_horizontal = db.Column(db.String(20), default="center")  # left, center, right
    align_vertical = db.Column(db.String(20), default="center")  # top, center, bottom

    # Text transformation
    uppercase = db.Column(db.Boolean, default=True)
    max_chars = db.Column(db.Integer, default=100)

    def __repr__(self):
        return f"<TextZone {self.zone_name} for template {self.template_id}>"

    def to_dict(self):
        return {
            "id": self.id,
            "zone_name": self.zone_name,
            "zone_order": self.zone_order,
            "description": self.description,
            "position": {
                "x": self.x,
                "y": self.y,
                "width": self.width,
                "height": self.height,
                "is_relative": self.is_relative
            },
            "style": {
                "font_size": self.font_size,
                "font_color": self.font_color,
                "font_family": self.font_family,
                "stroke_color": self.stroke_color,
                "stroke_width": self.stroke_width,
                "align_horizontal": self.align_horizontal,
                "align_vertical": self.align_vertical,
                "uppercase": self.uppercase,
                "max_chars": self.max_chars
            }
        }
