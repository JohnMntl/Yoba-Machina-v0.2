"""
Pydantic schemas for API validation
"""

from typing import Optional, Dict, Any, List
from pydantic import BaseModel, Field


class GenerateMemeRequest(BaseModel):
    """Request schema for meme generation"""
    topic: str = Field(..., min_length=1, max_length=500, description="Topic or news for the meme")
    template_slug: Optional[str] = Field(None, description="Specific template to use")
    generation_type: str = Field("template", description="template, ai_generated, or hybrid")

    # Provider preferences
    text_provider: str = Field("openai", description="AI provider for text: openai, anthropic, google")
    text_model: Optional[str] = Field(None, description="Specific model for text generation")
    image_provider: str = Field("openai", description="AI provider for images: openai, google")
    image_model: Optional[str] = Field(None, description="Specific model for image generation")

    # Style options
    humor_style: str = Field("witty", description="Humor style: witty, sarcastic, wholesome, dark, absurd")
    language: str = Field("en", description="Output language code")

    # Custom texts
    custom_texts: Optional[Dict[str, str]] = Field(None, description="Custom texts for zones")

    # Output options
    output_format: str = Field("png", description="Output format: png, jpeg, webp")
    add_watermark: bool = Field(False, description="Add watermark to output")

    # Context
    context: Optional[Dict[str, Any]] = Field(None, description="Additional context (trends, tweets)")

    class Config:
        json_schema_extra = {
            "example": {
                "topic": "Bitcoin hits $100k",
                "template_slug": "drake",
                "generation_type": "template",
                "text_provider": "openai",
                "humor_style": "sarcastic",
                "language": "en"
            }
        }


class GenerateMemeResponse(BaseModel):
    """Response schema for meme generation"""
    success: bool
    meme_id: str
    image_url: Optional[str] = None
    image_base64: Optional[str] = None

    template_used: Optional[str] = None
    generated_texts: Optional[Dict[str, str]] = None
    generation_type: str

    text_provider: Optional[str] = None
    text_model: Optional[str] = None
    image_provider: Optional[str] = None
    image_model: Optional[str] = None

    processing_time_ms: int = 0
    tokens_used: int = 0
    cost_estimate: float = 0.0

    error: Optional[str] = None


class TemplateInfo(BaseModel):
    """Template information schema"""
    slug: str
    name: str
    description: str
    category: str
    template_type: str
    tags: List[str]
    preview_url: str
    text_zones: Optional[List[Dict[str, Any]]] = None


class TemplateListResponse(BaseModel):
    """Response schema for template list"""
    templates: List[TemplateInfo]
    total: int


class SuggestionsRequest(BaseModel):
    """Request schema for meme suggestions"""
    topic: str = Field(..., min_length=1, max_length=500)
    provider: str = Field("openai", description="AI provider to use")
    num_suggestions: int = Field(3, ge=1, le=10, description="Number of suggestions")


class MemeSuggestion(BaseModel):
    """Single meme suggestion"""
    recommended_template: str
    template_type: str
    texts: Dict[str, str]
    humor_style: str
    virality_score: int
    explanation: str


class SuggestionsResponse(BaseModel):
    """Response schema for suggestions"""
    suggestions: List[MemeSuggestion]
    topic: str
    provider: str


class ProviderInfo(BaseModel):
    """Provider information"""
    name: str
    type: str  # text, image, both
    available_models: List[str]
    default_model: str


class ProvidersResponse(BaseModel):
    """Response schema for providers list"""
    text_providers: List[ProviderInfo]
    image_providers: List[ProviderInfo]


class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    version: str
    providers: Dict[str, bool]
