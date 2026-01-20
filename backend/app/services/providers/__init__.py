"""
AI Providers for text and image generation
"""

from app.services.providers.base import (
    BaseTextProvider,
    BaseImageProvider,
    ProviderRegistry,
    TextGenerationResult,
    ImageGenerationResult
)
from app.services.providers.openai_provider import OpenAIProvider
from app.services.providers.anthropic_provider import AnthropicProvider
from app.services.providers.google_provider import GoogleProvider

# Initialize provider registry
provider_registry = ProviderRegistry()

# Register providers
provider_registry.register_text_provider("openai", OpenAIProvider)
provider_registry.register_text_provider("anthropic", AnthropicProvider)
provider_registry.register_text_provider("google", GoogleProvider)

provider_registry.register_image_provider("openai", OpenAIProvider)
provider_registry.register_image_provider("google", GoogleProvider)

__all__ = [
    "BaseTextProvider",
    "BaseImageProvider",
    "ProviderRegistry",
    "TextGenerationResult",
    "ImageGenerationResult",
    "OpenAIProvider",
    "AnthropicProvider",
    "GoogleProvider",
    "provider_registry"
]
