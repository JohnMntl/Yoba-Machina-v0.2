"""
Google Provider - Gemini for text and Imagen for images
"""

import json
import base64
import httpx
from typing import Optional, List, Dict, Any

from app.services.providers.base import (
    BaseTextProvider,
    BaseImageProvider,
    TextGenerationResult,
    ImageGenerationResult,
    MemeTemplate
)


class GoogleProvider(BaseTextProvider, BaseImageProvider):
    """Google provider for Gemini (text) and Imagen (images)"""

    GEMINI_API_BASE = "https://generativelanguage.googleapis.com/v1beta"
    IMAGEN_API_BASE = "https://generativelanguage.googleapis.com/v1beta"

    # Pricing (approximate, per 1K characters for Gemini)
    PRICING = {
        "gemini-2.0-flash-exp": {"input": 0.0, "output": 0.0},  # Free tier
        "gemini-1.5-pro": {"input": 0.00125, "output": 0.005},
        "gemini-1.5-flash": {"input": 0.000075, "output": 0.0003},
        "gemini-1.5-flash-8b": {"input": 0.0000375, "output": 0.00015},
        "imagen-3.0-generate-001": {"per_image": 0.04},
        "imagen-3.0-fast-generate-001": {"per_image": 0.02},
    }

    def __init__(self, api_key: str, **kwargs):
        self.api_key = api_key
        self.config = kwargs
        self.client = httpx.AsyncClient(timeout=60.0)

    @property
    def provider_name(self) -> str:
        return "google"

    @property
    def available_models(self) -> List[str]:
        return [
            "gemini-2.0-flash-exp",
            "gemini-1.5-pro",
            "gemini-1.5-flash",
            "gemini-1.5-flash-8b"
        ]

    @property
    def available_image_models(self) -> List[str]:
        return [
            "imagen-3.0-generate-001",
            "imagen-3.0-fast-generate-001"
        ]

    @property
    def default_model(self) -> str:
        return "gemini-2.0-flash-exp"

    @property
    def default_image_model(self) -> str:
        return "imagen-3.0-fast-generate-001"

    async def generate_meme_text(
        self,
        topic: str,
        template: MemeTemplate,
        model: Optional[str] = None,
        style: Optional[str] = None,
        language: str = "en",
        **kwargs
    ) -> TextGenerationResult:
        """Generate meme text using Gemini"""

        model = model or self.default_model
        style = style or "witty"

        # Build zone descriptions
        zone_descriptions = []
        for i, zone in enumerate(template.text_zones):
            zone_descriptions.append(f"- {zone.get('zone_name', f'zone_{i}')}: {zone.get('description', 'text area')}")

        examples_text = ""
        if template.example_texts:
            examples_text = "\n\nExamples of good texts for this template:\n"
            for ex in template.example_texts[:3]:
                examples_text += f"- {json.dumps(ex)}\n"

        prompt = f"""{self._build_system_prompt(language)}

Create meme text for the following:

Topic/News: {topic}

Meme Template: {template.name}
Type: {template.template_type}
Description: {template.description}
{f"AI Context: {template.ai_context}" if template.ai_context else ""}

Text zones to fill:
{chr(10).join(zone_descriptions)}
{examples_text}

Style: {style}
Language: {language}

Respond ONLY with a JSON object where keys are zone names and values are the text.
Example: {{"top": "When you...", "bottom": "But then..."}}

Keep each text short (max 50 characters) and punchy. Make it viral-worthy!"""

        try:
            url = f"{self.GEMINI_API_BASE}/models/{model}:generateContent?key={self.api_key}"

            response = await self.client.post(
                url,
                json={
                    "contents": [{"parts": [{"text": prompt}]}],
                    "generationConfig": {
                        "temperature": 0.8,
                        "maxOutputTokens": 500,
                        "responseMimeType": "application/json"
                    }
                }
            )
            response.raise_for_status()
            data = response.json()

            # Parse response
            content = data["candidates"][0]["content"]["parts"][0]["text"]

            try:
                texts = json.loads(content)
            except json.JSONDecodeError:
                # Try to extract JSON
                if "```json" in content:
                    content = content.split("```json")[1].split("```")[0].strip()
                elif "```" in content:
                    content = content.split("```")[1].split("```")[0].strip()
                try:
                    texts = json.loads(content)
                except:
                    import re
                    json_match = re.search(r'\{[^{}]*\}', content)
                    if json_match:
                        texts = json.loads(json_match.group())
                    else:
                        texts = {"error": "Failed to parse", "raw": content}

            # Calculate tokens/cost
            usage = data.get("usageMetadata", {})
            input_tokens = usage.get("promptTokenCount", 0)
            output_tokens = usage.get("candidatesTokenCount", 0)

            return TextGenerationResult(
                texts=texts,
                raw_response=content,
                model_used=model,
                tokens_used=input_tokens + output_tokens,
                cost_estimate=0.0,  # Gemini flash is free
                metadata={"usage": usage}
            )

        except Exception as e:
            return TextGenerationResult(
                texts={},
                raw_response=str(e),
                model_used=model,
                metadata={"error": str(e)}
            )

    async def generate_meme_suggestions(
        self,
        topic: str,
        num_suggestions: int = 3,
        model: Optional[str] = None,
        **kwargs
    ) -> List[Dict[str, Any]]:
        """Generate meme suggestions using Gemini"""

        model = model or self.default_model

        prompt = f"""You are a meme expert. Generate {num_suggestions} different meme ideas for the topic: "{topic}"

For each suggestion provide:
1. recommended_template: name of a classic meme template
2. template_type: one of [comparison, reaction, label, classic]
3. texts: object with text for each zone
4. humor_style: the style of humor used
5. virality_score: 1-10 estimate
6. explanation: why this is funny

Respond with JSON object containing "suggestions" array."""

        try:
            url = f"{self.GEMINI_API_BASE}/models/{model}:generateContent?key={self.api_key}"

            response = await self.client.post(
                url,
                json={
                    "contents": [{"parts": [{"text": prompt}]}],
                    "generationConfig": {
                        "temperature": 0.9,
                        "maxOutputTokens": 2000,
                        "responseMimeType": "application/json"
                    }
                }
            )
            response.raise_for_status()
            data = response.json()
            content = data["candidates"][0]["content"]["parts"][0]["text"]

            try:
                result = json.loads(content)
            except json.JSONDecodeError:
                if "```json" in content:
                    content = content.split("```json")[1].split("```")[0].strip()
                result = json.loads(content)

            if isinstance(result, list):
                return result
            elif isinstance(result, dict) and "suggestions" in result:
                return result["suggestions"]
            return [result]

        except Exception as e:
            return [{"error": str(e)}]

    async def generate_image(
        self,
        prompt: str,
        model: Optional[str] = None,
        size: str = "1024x1024",
        style: Optional[str] = None,
        **kwargs
    ) -> ImageGenerationResult:
        """Generate image using Imagen"""

        model = model or self.default_image_model

        # Parse size
        width, height = map(int, size.split("x"))

        try:
            url = f"{self.IMAGEN_API_BASE}/models/{model}:predict?key={self.api_key}"

            request_body = {
                "instances": [{"prompt": prompt}],
                "parameters": {
                    "sampleCount": 1,
                    "aspectRatio": self._get_aspect_ratio(width, height),
                    "personGeneration": "allow_adult",
                    "safetyFilterLevel": "block_few"
                }
            }

            if style:
                request_body["parameters"]["style"] = style

            response = await self.client.post(url, json=request_body)
            response.raise_for_status()
            data = response.json()

            # Extract image
            predictions = data.get("predictions", [])
            if predictions and "bytesBase64Encoded" in predictions[0]:
                image_data = base64.b64decode(predictions[0]["bytesBase64Encoded"])
            else:
                image_data = None

            pricing = self.PRICING.get(model, {})
            cost = pricing.get("per_image", 0.02)

            return ImageGenerationResult(
                image_data=image_data,
                prompt_used=prompt,
                model_used=model,
                cost_estimate=cost,
                metadata={"size": size}
            )

        except Exception as e:
            return ImageGenerationResult(
                prompt_used=prompt,
                model_used=model,
                metadata={"error": str(e)}
            )

    async def generate_meme_image(
        self,
        topic: str,
        meme_style: str = "modern",
        include_text: bool = False,
        text_content: Optional[Dict[str, str]] = None,
        model: Optional[str] = None,
        **kwargs
    ) -> ImageGenerationResult:
        """Generate a meme image using Imagen"""

        model = model or self.default_image_model

        prompt_parts = [
            f"Create a meme image about: {topic}.",
            f"Style: {meme_style} internet meme, funny, shareable.",
            "High quality, clear composition."
        ]

        if include_text and text_content:
            text_parts = [f'{k}: "{v}"' for k, v in text_content.items()]
            prompt_parts.append(f"Include text: {', '.join(text_parts)}")
        else:
            prompt_parts.append("No text overlay, leave space for text to be added.")

        prompt = " ".join(prompt_parts)

        return await self.generate_image(
            prompt=prompt,
            model=model,
            **kwargs
        )

    def _get_aspect_ratio(self, width: int, height: int) -> str:
        """Convert dimensions to Imagen aspect ratio"""
        ratio = width / height
        if ratio > 1.5:
            return "16:9"
        elif ratio > 1.2:
            return "4:3"
        elif ratio < 0.7:
            return "9:16"
        elif ratio < 0.85:
            return "3:4"
        else:
            return "1:1"

    async def close(self):
        """Close the HTTP client"""
        await self.client.aclose()
