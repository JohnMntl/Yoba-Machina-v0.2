"""
Flask API Routes
"""

import os
import base64
import asyncio
from functools import wraps
from pathlib import Path

from flask import Blueprint, request, jsonify, send_file, current_app
from pydantic import ValidationError

from app.api.schemas import (
    GenerateMemeRequest,
    GenerateMemeResponse,
    SuggestionsRequest,
    TemplateListResponse,
    ProvidersResponse,
    HealthResponse
)
from app.services.meme_generator import MemeGeneratorService, MemeGenerationRequest


api_bp = Blueprint("api", __name__)

# Global service instance (initialized on first request)
_meme_service: MemeGeneratorService = None


def get_meme_service() -> MemeGeneratorService:
    """Get or create meme generator service"""
    global _meme_service
    if _meme_service is None:
        providers_config = {
            "openai": {
                "api_key": os.getenv("OPENAI_API_KEY", "")
            },
            "anthropic": {
                "api_key": os.getenv("ANTHROPIC_API_KEY", "")
            },
            "google": {
                "api_key": os.getenv("GOOGLE_API_KEY", "")
            }
        }
        _meme_service = MemeGeneratorService(
            templates_dir=Path("data/meme_templates"),
            output_dir=Path("backend/uploads"),
            providers_config=providers_config
        )
    return _meme_service


def async_route(f):
    """Decorator to run async functions in Flask"""
    @wraps(f)
    def wrapper(*args, **kwargs):
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            return loop.run_until_complete(f(*args, **kwargs))
        finally:
            loop.close()
    return wrapper


# ============== Health & Info ==============

@api_bp.route("/health", methods=["GET"])
def health_check():
    """Health check endpoint"""
    providers_status = {
        "openai": bool(os.getenv("OPENAI_API_KEY")),
        "anthropic": bool(os.getenv("ANTHROPIC_API_KEY")),
        "google": bool(os.getenv("GOOGLE_API_KEY"))
    }

    response = HealthResponse(
        status="healthy",
        version="0.1.0",
        providers=providers_status
    )
    return jsonify(response.model_dump())


@api_bp.route("/providers", methods=["GET"])
def get_providers():
    """Get available AI providers"""
    text_providers = [
        {
            "name": "openai",
            "type": "both",
            "available_models": ["gpt-4o", "gpt-4o-mini", "gpt-4-turbo"],
            "default_model": "gpt-4o-mini"
        },
        {
            "name": "anthropic",
            "type": "text",
            "available_models": ["claude-3-5-sonnet-20241022", "claude-3-5-haiku-20241022", "claude-3-opus-20240229"],
            "default_model": "claude-3-5-haiku-20241022"
        },
        {
            "name": "google",
            "type": "both",
            "available_models": ["gemini-2.0-flash-exp", "gemini-1.5-pro", "gemini-1.5-flash"],
            "default_model": "gemini-2.0-flash-exp"
        }
    ]

    image_providers = [
        {
            "name": "openai",
            "type": "image",
            "available_models": ["dall-e-3", "dall-e-2", "gpt-image-1"],
            "default_model": "dall-e-3"
        },
        {
            "name": "google",
            "type": "image",
            "available_models": ["imagen-3.0-generate-001", "imagen-3.0-fast-generate-001"],
            "default_model": "imagen-3.0-fast-generate-001"
        }
    ]

    return jsonify({
        "text_providers": text_providers,
        "image_providers": image_providers
    })


# ============== Templates ==============

@api_bp.route("/templates", methods=["GET"])
def get_templates():
    """Get all available meme templates"""
    service = get_meme_service()
    templates = service.get_available_templates()

    return jsonify({
        "templates": templates,
        "total": len(templates)
    })


@api_bp.route("/templates/<slug>", methods=["GET"])
def get_template(slug: str):
    """Get specific template details"""
    service = get_meme_service()
    template = service.get_template(slug)

    if not template:
        return jsonify({"error": f"Template not found: {slug}"}), 404

    return jsonify(template)


@api_bp.route("/templates/<slug>/preview", methods=["GET"])
def get_template_preview(slug: str):
    """Get template preview image"""
    service = get_meme_service()
    template = service.get_template(slug)

    if not template:
        return jsonify({"error": f"Template not found: {slug}"}), 404

    image_file = template.get("image_file", f"{slug}.png")
    image_path = service.templates_dir / image_file

    if not image_path.exists():
        return jsonify({"error": "Template image not found"}), 404

    return send_file(image_path, mimetype="image/png")


# ============== Meme Generation ==============

@api_bp.route("/generate", methods=["POST"])
@async_route
async def generate_meme():
    """Generate a meme"""
    try:
        # Validate request
        data = request.get_json()
        req = GenerateMemeRequest(**data)
    except ValidationError as e:
        return jsonify({"error": "Validation error", "details": e.errors()}), 400
    except Exception as e:
        return jsonify({"error": f"Invalid request: {str(e)}"}), 400

    service = get_meme_service()

    # Convert to internal request format
    gen_request = MemeGenerationRequest(
        topic=req.topic,
        template_slug=req.template_slug,
        generation_type=req.generation_type,
        text_provider=req.text_provider,
        text_model=req.text_model,
        image_provider=req.image_provider,
        image_model=req.image_model,
        humor_style=req.humor_style,
        language=req.language,
        custom_texts=req.custom_texts,
        output_format=req.output_format,
        add_watermark=req.add_watermark,
        context=req.context
    )

    # Generate meme
    result = await service.generate_meme(gen_request)

    # Build response
    response = GenerateMemeResponse(
        success=result.success,
        meme_id=result.meme_id,
        image_url=f"/api/v1/memes/{result.meme_id}" if result.success else None,
        image_base64=base64.b64encode(result.image_data).decode() if result.image_data else None,
        template_used=result.template_used,
        generated_texts=result.generated_texts,
        generation_type=result.generation_type,
        text_provider=result.text_provider,
        text_model=result.text_model,
        image_provider=result.image_provider,
        image_model=result.image_model,
        processing_time_ms=result.processing_time_ms,
        tokens_used=result.tokens_used,
        cost_estimate=result.cost_estimate,
        error=result.error
    )

    status_code = 200 if result.success else 500
    return jsonify(response.model_dump()), status_code


@api_bp.route("/generate/quick", methods=["POST"])
@async_route
async def quick_generate():
    """Quick meme generation with minimal parameters"""
    data = request.get_json()
    topic = data.get("topic")

    if not topic:
        return jsonify({"error": "Topic is required"}), 400

    service = get_meme_service()

    gen_request = MemeGenerationRequest(
        topic=topic,
        generation_type=data.get("type", "hybrid"),
        text_provider=data.get("text_provider", "openai"),
        image_provider=data.get("image_provider", "openai"),
        humor_style=data.get("style", "witty"),
        language=data.get("language", "en")
    )

    result = await service.generate_meme(gen_request)

    if result.success:
        return jsonify({
            "success": True,
            "meme_id": result.meme_id,
            "image_url": f"/api/v1/memes/{result.meme_id}",
            "texts": result.generated_texts,
            "processing_time_ms": result.processing_time_ms
        })
    else:
        return jsonify({
            "success": False,
            "error": result.error
        }), 500


@api_bp.route("/memes/<meme_id>", methods=["GET"])
def get_meme_image(meme_id: str):
    """Get generated meme image"""
    # Look for the meme in uploads
    uploads_dir = Path("backend/uploads")

    for ext in ["png", "jpeg", "jpg", "webp"]:
        image_path = uploads_dir / f"meme_{meme_id}.{ext}"
        if image_path.exists():
            mime_type = f"image/{ext}" if ext != "jpg" else "image/jpeg"
            return send_file(image_path, mimetype=mime_type)

    return jsonify({"error": "Meme not found"}), 404


# ============== Suggestions ==============

@api_bp.route("/suggestions", methods=["POST"])
@async_route
async def get_suggestions():
    """Get AI-generated meme suggestions for a topic"""
    try:
        data = request.get_json()
        req = SuggestionsRequest(**data)
    except ValidationError as e:
        return jsonify({"error": "Validation error", "details": e.errors()}), 400

    service = get_meme_service()

    suggestions = await service.get_meme_suggestions(
        topic=req.topic,
        provider=req.provider,
        num_suggestions=req.num_suggestions
    )

    return jsonify({
        "suggestions": suggestions,
        "topic": req.topic,
        "provider": req.provider
    })


# ============== Batch Operations ==============

@api_bp.route("/generate/batch", methods=["POST"])
@async_route
async def batch_generate():
    """Generate multiple memes for a topic"""
    data = request.get_json()
    topic = data.get("topic")
    count = min(data.get("count", 3), 10)  # Max 10 at once

    if not topic:
        return jsonify({"error": "Topic is required"}), 400

    service = get_meme_service()

    # First get suggestions
    suggestions = await service.get_meme_suggestions(
        topic=topic,
        num_suggestions=count
    )

    # Generate memes for each suggestion
    results = []
    for suggestion in suggestions:
        if "error" in suggestion:
            continue

        gen_request = MemeGenerationRequest(
            topic=topic,
            generation_type="hybrid",
            custom_texts=suggestion.get("texts"),
            humor_style=suggestion.get("humor_style", "witty")
        )

        result = await service.generate_meme(gen_request)
        results.append({
            "meme_id": result.meme_id,
            "success": result.success,
            "image_url": f"/api/v1/memes/{result.meme_id}" if result.success else None,
            "texts": result.generated_texts,
            "suggestion": suggestion
        })

    return jsonify({
        "topic": topic,
        "count": len(results),
        "memes": results
    })


# ============== Custom Template Upload ==============

@api_bp.route("/templates/upload", methods=["POST"])
def upload_template():
    """Upload a custom meme template"""
    if "image" not in request.files:
        return jsonify({"error": "No image file provided"}), 400

    file = request.files["image"]
    if file.filename == "":
        return jsonify({"error": "No file selected"}), 400

    # Get metadata
    name = request.form.get("name", file.filename.rsplit(".", 1)[0])
    slug = request.form.get("slug", name.lower().replace(" ", "-"))
    description = request.form.get("description", "")
    template_type = request.form.get("template_type", "classic")

    # Save file
    templates_dir = Path("data/meme_templates")
    templates_dir.mkdir(parents=True, exist_ok=True)

    ext = file.filename.rsplit(".", 1)[-1].lower()
    filename = f"{slug}.{ext}"
    file_path = templates_dir / filename
    file.save(file_path)

    # Create template definition
    template_def = {
        "slug": slug,
        "name": name,
        "description": description,
        "template_type": template_type,
        "image_file": filename,
        "text_zones": [
            {
                "zone_name": "top",
                "position": {"x": 0.05, "y": 0.02, "width": 0.9, "height": 0.15, "is_relative": True},
                "style": {"font_size": 40, "uppercase": True}
            },
            {
                "zone_name": "bottom",
                "position": {"x": 0.05, "y": 0.83, "width": 0.9, "height": 0.15, "is_relative": True},
                "style": {"font_size": 40, "uppercase": True}
            }
        ]
    }

    # Save template JSON
    import json
    json_path = templates_dir / f"{slug}.json"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(template_def, f, indent=2)

    # Reload templates
    service = get_meme_service()
    service.template_definitions[slug] = template_def

    return jsonify({
        "success": True,
        "slug": slug,
        "message": f"Template '{name}' uploaded successfully"
    })


# ============== Error Handlers ==============

@api_bp.errorhandler(400)
def bad_request(e):
    return jsonify({"error": "Bad request", "message": str(e)}), 400


@api_bp.errorhandler(404)
def not_found(e):
    return jsonify({"error": "Not found", "message": str(e)}), 404


@api_bp.errorhandler(500)
def internal_error(e):
    return jsonify({"error": "Internal server error", "message": str(e)}), 500
