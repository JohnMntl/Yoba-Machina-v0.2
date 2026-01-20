"""
Generation history model
"""

from datetime import datetime
from app import db


class Generation(db.Model):
    """
    Tracks all meme generations for history and analytics
    """
    __tablename__ = "generations"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)
    template_id = db.Column(db.Integer, db.ForeignKey("meme_templates.id"), nullable=True)

    # Generation type
    generation_type = db.Column(db.String(20), default="template")
    # template - использован шаблон
    # ai_generated - полностью сгенерировано AI
    # hybrid - шаблон + AI доработка

    # Input data
    input_topic = db.Column(db.Text)  # Тема/новость для генерации
    input_context = db.Column(db.JSON)  # Дополнительный контекст (тренды, твиты)

    # Generated content
    generated_texts = db.Column(db.JSON)  # {"top": "text1", "bottom": "text2"}
    generated_image_prompt = db.Column(db.Text)  # Промпт для AI генерации картинки

    # Output
    output_image_path = db.Column(db.String(500))
    output_image_url = db.Column(db.String(500))

    # AI Provider info
    text_provider = db.Column(db.String(50))  # openai, anthropic, google
    text_model = db.Column(db.String(100))  # gpt-4, claude-3, gemini-pro
    image_provider = db.Column(db.String(50))  # openai, google
    image_model = db.Column(db.String(100))  # dall-e-3, imagen

    # Metadata
    processing_time_ms = db.Column(db.Integer)  # Время генерации
    tokens_used = db.Column(db.Integer)  # Использовано токенов
    cost_estimate = db.Column(db.Float)  # Примерная стоимость

    # User feedback
    rating = db.Column(db.Integer)  # 1-5 rating
    is_favorite = db.Column(db.Boolean, default=False)
    is_shared = db.Column(db.Boolean, default=False)

    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<Generation {self.id} - {self.generation_type}>"

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "template_id": self.template_id,
            "generation_type": self.generation_type,
            "input_topic": self.input_topic,
            "generated_texts": self.generated_texts,
            "output_image_url": self.output_image_url,
            "text_provider": self.text_provider,
            "image_provider": self.image_provider,
            "rating": self.rating,
            "is_favorite": self.is_favorite,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }
