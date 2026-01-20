"""
Meme Template models
"""

from datetime import datetime
from app import db


class MemeTemplate(db.Model):
    """
    Represents a meme template with metadata about text positioning
    """
    __tablename__ = "meme_templates"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, unique=True)
    slug = db.Column(db.String(100), nullable=False, unique=True, index=True)
    description = db.Column(db.Text)

    # Image info
    image_path = db.Column(db.String(500), nullable=False)
    width = db.Column(db.Integer, default=800)
    height = db.Column(db.Integer, default=600)

    # Metadata
    category = db.Column(db.String(50))  # e.g., "reaction", "comparison", "label"
    tags = db.Column(db.JSON, default=list)  # ["funny", "drake", "choice"]
    popularity_score = db.Column(db.Integer, default=0)

    # Template type for AI context
    template_type = db.Column(db.String(50), default="classic")
    # classic - текст сверху/снизу
    # comparison - два варианта (Drake, Distracted Boyfriend)
    # label - подписи к объектам на картинке
    # reaction - реакция на ситуацию

    # AI prompt hints - подсказки для генерации текста
    ai_context = db.Column(db.Text)  # Описание мема для AI
    example_texts = db.Column(db.JSON, default=list)  # Примеры хороших текстов

    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    text_zones = db.relationship("TextZone", backref="template", lazy="dynamic", cascade="all, delete-orphan")
    generations = db.relationship("Generation", backref="template", lazy="dynamic")

    def __repr__(self):
        return f"<MemeTemplate {self.name}>"

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "slug": self.slug,
            "description": self.description,
            "image_path": self.image_path,
            "width": self.width,
            "height": self.height,
            "category": self.category,
            "tags": self.tags,
            "template_type": self.template_type,
            "text_zones": [zone.to_dict() for zone in self.text_zones],
            "popularity_score": self.popularity_score
        }


class TextZone(db.Model):
    """
    Defines a text area within a meme template
    """
    __tablename__ = "text_zones"

    id = db.Column(db.Integer, primary_key=True)
    template_id = db.Column(db.Integer, db.ForeignKey("meme_templates.id"), nullable=False)

    # Zone identification
    zone_name = db.Column(db.String(50), nullable=False)  # e.g., "top", "bottom", "left", "right"
    zone_order = db.Column(db.Integer, default=0)  # Order for AI text generation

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
