"""
Main Meme Generator Service
Orchestrates AI providers and template engine
"""

import uuid
import time
import json
from pathlib import Path
from datetime import datetime
from typing import Optional, Dict, Any, List, Union
from dataclasses import dataclass, field

from PIL import Image

from app.services.template_engine import TemplateEngine, TextZoneConfig, TextStyle
from app.services.providers.base import (
    BaseTextProvider,
    BaseImageProvider,
    MemeTemplate as ProviderMemeTemplate,
    TextGenerationResult,
    ImageGenerationResult
)


@dataclass
class MemeGenerationRequest:
    """Request for meme generation"""
    topic: str
    template_slug: Optional[str] = None  # Use specific template
    generation_type: str = "template"  # template, ai_generated, hybrid

    # Provider preferences
    text_provider: str = "openai"
    text_model: Optional[str] = None
    image_provider: str = "openai"
    image_model: Optional[str] = None

    # Style options
    humor_style: str = "witty"  # witty, sarcastic, wholesome, dark, absurd
    language: str = "en"

    # Custom texts (if provided, skip AI text generation)
    custom_texts: Optional[Dict[str, str]] = None

    # Output options
    output_format: str = "png"
    add_watermark: bool = False

    # Context for AI
    context: Optional[Dict[str, Any]] = None  # trends, tweets, etc.
    user_profile: Optional[Dict[str, Any]] = None  # for personalization


@dataclass
class MemeGenerationResult:
    """Result of meme generation"""
    success: bool
    meme_id: str
    image_path: Optional[str] = None
    image_data: Optional[bytes] = None
    image_url: Optional[str] = None

    # Generation details
    template_used: Optional[str] = None
    generated_texts: Optional[Dict[str, str]] = None
    generation_type: str = "template"

    # Provider info
    text_provider: Optional[str] = None
    text_model: Optional[str] = None
    image_provider: Optional[str] = None
    image_model: Optional[str] = None

    # Costs and metrics
    processing_time_ms: int = 0
    tokens_used: int = 0
    cost_estimate: float = 0.0

    # Errors
    error: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


class MemeGeneratorService:
    """
    Main service for generating memes
    Combines AI text/image generation with template rendering
    """

    def __init__(
        self,
        templates_dir: Optional[Path] = None,
        output_dir: Optional[Path] = None,
        providers_config: Optional[Dict[str, Any]] = None
    ):
        self.templates_dir = templates_dir or Path("data/meme_templates")
        self.output_dir = output_dir or Path("backend/uploads")
        self.output_dir.mkdir(parents=True, exist_ok=True)

        self.template_engine = TemplateEngine(templates_dir=self.templates_dir)
        self.providers_config = providers_config or {}

        # Load template definitions
        self.template_definitions = self._load_template_definitions()

        # Provider instances (lazy loaded)
        self._text_providers: Dict[str, BaseTextProvider] = {}
        self._image_providers: Dict[str, BaseImageProvider] = {}

    def _load_template_definitions(self) -> Dict[str, Dict[str, Any]]:
        """Load template definitions from JSON files"""
        definitions = {}
        templates_json = self.templates_dir / "templates.json"

        if templates_json.exists():
            with open(templates_json, "r", encoding="utf-8") as f:
                data = json.load(f)
                for template in data.get("templates", []):
                    definitions[template["slug"]] = template

        # Also load individual template files
        for json_file in self.templates_dir.glob("*.json"):
            if json_file.name != "templates.json":
                try:
                    with open(json_file, "r", encoding="utf-8") as f:
                        template = json.load(f)
                        if "slug" in template:
                            definitions[template["slug"]] = template
                except Exception:
                    continue

        return definitions

    def _get_text_provider(self, provider_name: str) -> BaseTextProvider:
        """Get or create text provider instance"""
        if provider_name not in self._text_providers:
            config = self.providers_config.get(provider_name, {})
            api_key = config.get("api_key", "")

            if provider_name == "openai":
                from app.services.providers.openai_provider import OpenAIProvider
                self._text_providers[provider_name] = OpenAIProvider(api_key, **config)
            elif provider_name == "anthropic":
                from app.services.providers.anthropic_provider import AnthropicProvider
                self._text_providers[provider_name] = AnthropicProvider(api_key, **config)
            elif provider_name == "google":
                from app.services.providers.google_provider import GoogleProvider
                self._text_providers[provider_name] = GoogleProvider(api_key, **config)
            else:
                raise ValueError(f"Unknown text provider: {provider_name}")

        return self._text_providers[provider_name]

    def _get_image_provider(self, provider_name: str) -> BaseImageProvider:
        """Get or create image provider instance"""
        if provider_name not in self._image_providers:
            config = self.providers_config.get(provider_name, {})
            api_key = config.get("api_key", "")

            if provider_name == "openai":
                from app.services.providers.openai_provider import OpenAIProvider
                self._image_providers[provider_name] = OpenAIProvider(api_key, **config)
            elif provider_name == "google":
                from app.services.providers.google_provider import GoogleProvider
                self._image_providers[provider_name] = GoogleProvider(api_key, **config)
            else:
                raise ValueError(f"Unknown image provider: {provider_name}")

        return self._image_providers[provider_name]

    def _template_to_provider_format(self, template_def: Dict[str, Any]) -> ProviderMemeTemplate:
        """Convert template definition to provider format"""
        return ProviderMemeTemplate(
            name=template_def.get("name", ""),
            description=template_def.get("description", ""),
            template_type=template_def.get("template_type", "classic"),
            text_zones=template_def.get("text_zones", []),
            ai_context=template_def.get("ai_context"),
            example_texts=template_def.get("example_texts", [])
        )

    def _find_template_image(self, template_def: Dict[str, Any], template_slug: str) -> Optional[Path]:
        """Find template image file, supporting multiple formats (jpg, png, webp)"""
        # First try the exact file specified in config
        image_file = template_def.get("image_file", f"{template_slug}.png")
        image_path = self.templates_dir / image_file
        if image_path.exists():
            return image_path

        # Try different extensions
        base_name = image_file.rsplit(".", 1)[0] if "." in image_file else image_file
        for ext in ["jpg", "jpeg", "png", "webp", "gif"]:
            candidate = self.templates_dir / f"{base_name}.{ext}"
            if candidate.exists():
                return candidate

        # Try with slug name
        for ext in ["jpg", "jpeg", "png", "webp", "gif"]:
            candidate = self.templates_dir / f"{template_slug}.{ext}"
            if candidate.exists():
                return candidate

        return None

    def _get_text_zones_config(self, template_def: Dict[str, Any]) -> List[TextZoneConfig]:
        """Convert template zones to TextZoneConfig objects"""
        zones = []
        for zone_def in template_def.get("text_zones", []):
            style_def = zone_def.get("style", {})
            style = TextStyle(
                font_size=style_def.get("font_size", 32),
                font_color=style_def.get("font_color", "#FFFFFF"),
                font_family=style_def.get("font_family", "Impact"),
                stroke_color=style_def.get("stroke_color", "#000000"),
                stroke_width=style_def.get("stroke_width", 2),
                align_horizontal=style_def.get("align_horizontal", "center"),
                align_vertical=style_def.get("align_vertical", "center"),
                uppercase=style_def.get("uppercase", True),
                max_chars=style_def.get("max_chars", 100)
            )

            pos = zone_def.get("position", zone_def)
            zones.append(TextZoneConfig(
                zone_name=zone_def.get("zone_name", "text"),
                x=pos.get("x", 0),
                y=pos.get("y", 0),
                width=pos.get("width", 1),
                height=pos.get("height", 0.2),
                is_relative=pos.get("is_relative", True),
                style=style
            ))

        return zones

    async def generate_meme(self, request: MemeGenerationRequest) -> MemeGenerationResult:
        """
        Main method to generate a meme

        Supports three modes:
        1. template - Use existing template with AI-generated or custom text
        2. ai_generated - Fully AI-generated image and text
        3. hybrid - Template selection by AI, then render
        """
        start_time = time.time()
        meme_id = str(uuid.uuid4())[:8]

        try:
            if request.generation_type == "template":
                return await self._generate_template_meme(request, meme_id, start_time)
            elif request.generation_type == "ai_generated":
                return await self._generate_ai_meme(request, meme_id, start_time)
            elif request.generation_type == "hybrid":
                return await self._generate_hybrid_meme(request, meme_id, start_time)
            else:
                return MemeGenerationResult(
                    success=False,
                    meme_id=meme_id,
                    error=f"Unknown generation type: {request.generation_type}"
                )

        except Exception as e:
            return MemeGenerationResult(
                success=False,
                meme_id=meme_id,
                error=str(e),
                processing_time_ms=int((time.time() - start_time) * 1000)
            )

    async def _generate_template_meme(
        self,
        request: MemeGenerationRequest,
        meme_id: str,
        start_time: float
    ) -> MemeGenerationResult:
        """Generate meme using a template"""

        # Get template
        if not request.template_slug:
            # Auto-select template based on topic
            template_slug = await self._select_template_for_topic(request)
        else:
            template_slug = request.template_slug

        if template_slug not in self.template_definitions:
            return MemeGenerationResult(
                success=False,
                meme_id=meme_id,
                error=f"Template not found: {template_slug}"
            )

        template_def = self.template_definitions[template_slug]
        template_image_path = self._find_template_image(template_def, template_slug)

        if not template_image_path:
            return MemeGenerationResult(
                success=False,
                meme_id=meme_id,
                error=f"Template image not found for: {template_slug}"
            )

        # Generate or use custom texts
        texts = request.custom_texts
        text_result = None
        tokens_used = 0
        cost = 0.0

        if not texts:
            # Generate text with AI
            text_provider = self._get_text_provider(request.text_provider)
            template_for_ai = self._template_to_provider_format(template_def)

            text_result = await text_provider.generate_meme_text(
                topic=request.topic,
                template=template_for_ai,
                model=request.text_model,
                style=request.humor_style,
                language=request.language
            )

            texts = text_result.texts
            tokens_used = text_result.tokens_used
            cost = text_result.cost_estimate

        # Render meme
        zones = self._get_text_zones_config(template_def)
        rendered_image = self.template_engine.render_text_on_image(
            image=template_image_path,
            texts=texts,
            zones=zones
        )

        # Add watermark if requested
        if request.add_watermark:
            rendered_image = self.template_engine.add_watermark(rendered_image)

        # Save image
        output_filename = f"meme_{meme_id}.{request.output_format}"
        output_path = self.output_dir / output_filename
        self.template_engine.save_image(
            rendered_image,
            output_path,
            format=request.output_format.upper()
        )

        processing_time = int((time.time() - start_time) * 1000)

        return MemeGenerationResult(
            success=True,
            meme_id=meme_id,
            image_path=str(output_path),
            image_data=self.template_engine.to_bytes(rendered_image, request.output_format.upper()),
            template_used=template_slug,
            generated_texts=texts,
            generation_type="template",
            text_provider=request.text_provider,
            text_model=text_result.model_used if text_result else None,
            processing_time_ms=processing_time,
            tokens_used=tokens_used,
            cost_estimate=cost
        )

    async def _generate_ai_meme(
        self,
        request: MemeGenerationRequest,
        meme_id: str,
        start_time: float
    ) -> MemeGenerationResult:
        """Generate fully AI-created meme"""

        total_cost = 0.0
        total_tokens = 0

        # Generate image with AI
        image_provider = self._get_image_provider(request.image_provider)

        # Build prompt based on topic and style
        image_result = await image_provider.generate_meme_image(
            topic=request.topic,
            meme_style=request.humor_style,
            include_text=request.custom_texts is not None,
            text_content=request.custom_texts,
            model=request.image_model
        )

        total_cost += image_result.cost_estimate

        if not image_result.image_data:
            return MemeGenerationResult(
                success=False,
                meme_id=meme_id,
                error="Failed to generate image",
                metadata=image_result.metadata
            )

        # If no custom texts, generate with AI
        texts = request.custom_texts
        text_result = None

        if not texts:
            text_provider = self._get_text_provider(request.text_provider)

            # Create a generic template info for text generation
            generic_template = ProviderMemeTemplate(
                name="AI Generated",
                description="AI-generated meme image",
                template_type="modern",
                text_zones=[
                    {"zone_name": "top", "description": "Top caption"},
                    {"zone_name": "bottom", "description": "Bottom caption"}
                ]
            )

            text_result = await text_provider.generate_meme_text(
                topic=request.topic,
                template=generic_template,
                model=request.text_model,
                style=request.humor_style,
                language=request.language
            )

            texts = text_result.texts
            total_tokens += text_result.tokens_used
            total_cost += text_result.cost_estimate

        # Overlay text on generated image
        image = Image.open(__import__("io").BytesIO(image_result.image_data))

        if texts:
            rendered_image = self.template_engine.render_classic_meme(
                image=image,
                top_text=texts.get("top"),
                bottom_text=texts.get("bottom")
            )
        else:
            rendered_image = image

        if request.add_watermark:
            rendered_image = self.template_engine.add_watermark(rendered_image)

        # Save
        output_filename = f"meme_{meme_id}.{request.output_format}"
        output_path = self.output_dir / output_filename
        self.template_engine.save_image(
            rendered_image,
            output_path,
            format=request.output_format.upper()
        )

        processing_time = int((time.time() - start_time) * 1000)

        return MemeGenerationResult(
            success=True,
            meme_id=meme_id,
            image_path=str(output_path),
            image_data=self.template_engine.to_bytes(rendered_image, request.output_format.upper()),
            generated_texts=texts,
            generation_type="ai_generated",
            text_provider=request.text_provider,
            text_model=text_result.model_used if text_result else None,
            image_provider=request.image_provider,
            image_model=image_result.model_used,
            processing_time_ms=processing_time,
            tokens_used=total_tokens,
            cost_estimate=total_cost
        )

    async def _generate_hybrid_meme(
        self,
        request: MemeGenerationRequest,
        meme_id: str,
        start_time: float
    ) -> MemeGenerationResult:
        """Generate hybrid meme - AI selects template and generates text"""

        # Get suggestions from AI
        text_provider = self._get_text_provider(request.text_provider)
        suggestions = await text_provider.generate_meme_suggestions(
            topic=request.topic,
            num_suggestions=1,
            model=request.text_model
        )

        if not suggestions or "error" in suggestions[0]:
            return MemeGenerationResult(
                success=False,
                meme_id=meme_id,
                error="Failed to get meme suggestions"
            )

        suggestion = suggestions[0]
        recommended_template = suggestion.get("recommended_template", "").lower().replace(" ", "-")

        # Try to find matching template
        template_slug = None
        for slug in self.template_definitions:
            if recommended_template in slug or slug in recommended_template:
                template_slug = slug
                break

        # If no matching template, use classic meme format with AI image
        if template_slug:
            request.template_slug = template_slug
            request.custom_texts = suggestion.get("texts")
            request.generation_type = "template"
            return await self._generate_template_meme(request, meme_id, start_time)
        else:
            # Generate with AI image
            request.custom_texts = suggestion.get("texts")
            request.generation_type = "ai_generated"
            return await self._generate_ai_meme(request, meme_id, start_time)

    async def _select_template_for_topic(self, request: MemeGenerationRequest) -> str:
        """Use AI to select best template for topic"""
        if not self.template_definitions:
            return "classic"

        # Get AI suggestion
        text_provider = self._get_text_provider(request.text_provider)
        suggestions = await text_provider.generate_meme_suggestions(
            topic=request.topic,
            num_suggestions=1
        )

        if suggestions and "recommended_template" in suggestions[0]:
            recommended = suggestions[0]["recommended_template"].lower().replace(" ", "-")
            for slug in self.template_definitions:
                if recommended in slug or slug in recommended:
                    return slug

        # Default to first available template
        return list(self.template_definitions.keys())[0] if self.template_definitions else "classic"

    def get_available_templates(self) -> List[Dict[str, Any]]:
        """Get list of available templates"""
        templates = []
        for slug, definition in self.template_definitions.items():
            templates.append({
                "slug": slug,
                "name": definition.get("name", slug),
                "description": definition.get("description", ""),
                "category": definition.get("category", "general"),
                "template_type": definition.get("template_type", "classic"),
                "tags": definition.get("tags", []),
                "preview_url": f"/api/v1/templates/{slug}/preview"
            })
        return templates

    def get_template(self, slug: str) -> Optional[Dict[str, Any]]:
        """Get specific template definition"""
        return self.template_definitions.get(slug)

    async def get_meme_suggestions(
        self,
        topic: str,
        provider: str = "openai",
        num_suggestions: int = 3
    ) -> List[Dict[str, Any]]:
        """Get AI suggestions for meme ideas"""
        text_provider = self._get_text_provider(provider)
        return await text_provider.generate_meme_suggestions(
            topic=topic,
            num_suggestions=num_suggestions
        )
