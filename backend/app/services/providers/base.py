"""
Base classes for AI providers
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Optional, Dict, Any, List, Type
from enum import Enum


class ProviderType(Enum):
    TEXT = "text"
    IMAGE = "image"
    BOTH = "both"


@dataclass
class TextGenerationResult:
    """Result of text generation"""
    texts: Dict[str, str]  # {"top": "text", "bottom": "text"}
    raw_response: Optional[str] = None
    model_used: str = ""
    tokens_used: int = 0
    cost_estimate: float = 0.0
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ImageGenerationResult:
    """Result of image generation"""
    image_data: Optional[bytes] = None  # Raw image bytes
    image_url: Optional[str] = None  # URL if hosted
    image_path: Optional[str] = None  # Local path if saved
    prompt_used: str = ""
    model_used: str = ""
    cost_estimate: float = 0.0
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class MemeTemplate:
    """Template info for AI context"""
    name: str
    description: str
    template_type: str
    text_zones: List[Dict[str, Any]]
    ai_context: Optional[str] = None
    example_texts: List[Dict[str, str]] = field(default_factory=list)


class BaseTextProvider(ABC):
    """Abstract base class for text generation providers"""

    def __init__(self, api_key: str, **kwargs):
        self.api_key = api_key
        self.config = kwargs

    @property
    @abstractmethod
    def provider_name(self) -> str:
        """Return provider name"""
        pass

    @property
    @abstractmethod
    def available_models(self) -> List[str]:
        """Return list of available models"""
        pass

    @property
    @abstractmethod
    def default_model(self) -> str:
        """Return default model"""
        pass

    @abstractmethod
    async def generate_meme_text(
        self,
        topic: str,
        template: MemeTemplate,
        model: Optional[str] = None,
        style: Optional[str] = None,
        language: str = "en",
        **kwargs
    ) -> TextGenerationResult:
        """
        Generate meme text based on topic and template

        Args:
            topic: The news/trend topic to create meme about
            template: Meme template with text zones info
            model: Specific model to use
            style: Humor style (sarcastic, wholesome, dark, etc.)
            language: Output language

        Returns:
            TextGenerationResult with generated texts
        """
        pass

    @abstractmethod
    async def generate_meme_suggestions(
        self,
        topic: str,
        num_suggestions: int = 3,
        model: Optional[str] = None,
        **kwargs
    ) -> List[Dict[str, Any]]:
        """
        Generate multiple meme suggestions for a topic

        Returns list of suggestions with template recommendations
        """
        pass

    def _build_system_prompt(self, language: str = "en") -> str:
        """Build system prompt for meme generation"""
        return f"""You are a creative meme generator AI. Your task is to create funny,
relevant, and viral-worthy meme texts based on current topics and news.

Guidelines:
- Be witty and clever, not offensive
- Keep text short and punchy (max 10-15 words per zone)
- Match the humor style to the meme template type
- Reference current trends when relevant
- Output language: {language}

You will receive:
1. A topic/news item to make a meme about
2. Template information with text zones
3. Optional style preferences

Respond with JSON containing text for each zone."""


class BaseImageProvider(ABC):
    """Abstract base class for image generation providers"""

    def __init__(self, api_key: str, **kwargs):
        self.api_key = api_key
        self.config = kwargs

    @property
    @abstractmethod
    def provider_name(self) -> str:
        """Return provider name"""
        pass

    @property
    @abstractmethod
    def available_models(self) -> List[str]:
        """Return list of available models"""
        pass

    @property
    @abstractmethod
    def default_model(self) -> str:
        """Return default model"""
        pass

    @abstractmethod
    async def generate_image(
        self,
        prompt: str,
        model: Optional[str] = None,
        size: str = "1024x1024",
        style: Optional[str] = None,
        **kwargs
    ) -> ImageGenerationResult:
        """
        Generate an image from prompt

        Args:
            prompt: Image generation prompt
            model: Specific model to use
            size: Image dimensions
            style: Visual style

        Returns:
            ImageGenerationResult with image data/url
        """
        pass

    @abstractmethod
    async def generate_meme_image(
        self,
        topic: str,
        meme_style: str = "modern",
        include_text: bool = False,
        text_content: Optional[Dict[str, str]] = None,
        model: Optional[str] = None,
        **kwargs
    ) -> ImageGenerationResult:
        """
        Generate a complete meme image

        Args:
            topic: Topic for the meme
            meme_style: Visual style of the meme
            include_text: Whether to include text in image
            text_content: Text to include if include_text is True

        Returns:
            ImageGenerationResult with generated meme
        """
        pass


class ProviderRegistry:
    """Registry for managing AI providers"""

    def __init__(self):
        self._text_providers: Dict[str, Type[BaseTextProvider]] = {}
        self._image_providers: Dict[str, Type[BaseImageProvider]] = {}
        self._instances: Dict[str, Any] = {}

    def register_text_provider(self, name: str, provider_class: Type[BaseTextProvider]):
        """Register a text provider"""
        self._text_providers[name] = provider_class

    def register_image_provider(self, name: str, provider_class: Type[BaseImageProvider]):
        """Register an image provider"""
        self._image_providers[name] = provider_class

    def get_text_provider(self, name: str, api_key: str, **kwargs) -> BaseTextProvider:
        """Get or create a text provider instance"""
        cache_key = f"text_{name}_{api_key[:8]}"
        if cache_key not in self._instances:
            if name not in self._text_providers:
                raise ValueError(f"Unknown text provider: {name}")
            self._instances[cache_key] = self._text_providers[name](api_key, **kwargs)
        return self._instances[cache_key]

    def get_image_provider(self, name: str, api_key: str, **kwargs) -> BaseImageProvider:
        """Get or create an image provider instance"""
        cache_key = f"image_{name}_{api_key[:8]}"
        if cache_key not in self._instances:
            if name not in self._image_providers:
                raise ValueError(f"Unknown image provider: {name}")
            self._instances[cache_key] = self._image_providers[name](api_key, **kwargs)
        return self._instances[cache_key]

    def list_text_providers(self) -> List[str]:
        """List available text providers"""
        return list(self._text_providers.keys())

    def list_image_providers(self) -> List[str]:
        """List available image providers"""
        return list(self._image_providers.keys())
