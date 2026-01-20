"""
OpenAI Provider - GPT-4 for text, DALL-E for images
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


class OpenAIProvider(BaseTextProvider, BaseImageProvider):
    """OpenAI provider for both text (GPT-4) and image (DALL-E) generation"""

    API_BASE = "https://api.openai.com/v1"

    # Pricing per 1K tokens (approximate)
    PRICING = {
        "gpt-4": {"input": 0.03, "output": 0.06},
        "gpt-4-turbo": {"input": 0.01, "output": 0.03},
        "gpt-4o": {"input": 0.005, "output": 0.015},
        "gpt-4o-mini": {"input": 0.00015, "output": 0.0006},
        "dall-e-3": {"1024x1024": 0.04, "1792x1024": 0.08, "1024x1792": 0.08},
        "dall-e-2": {"1024x1024": 0.02, "512x512": 0.018, "256x256": 0.016},
        "gpt-image-1": {"1024x1024": 0.04, "1536x1024": 0.08}  # ChatGPT Image
    }

    def __init__(self, api_key: str, **kwargs):
        self.api_key = api_key
        self.config = kwargs
        self.client = httpx.AsyncClient(
            base_url=self.API_BASE,
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            },
            timeout=60.0
        )

    @property
    def provider_name(self) -> str:
        return "openai"

    @property
    def available_models(self) -> List[str]:
        return ["gpt-4o", "gpt-4o-mini", "gpt-4-turbo", "gpt-4"]

    @property
    def available_image_models(self) -> List[str]:
        return ["dall-e-3", "dall-e-2", "gpt-image-1"]

    @property
    def default_model(self) -> str:
        return "gpt-4o-mini"

    @property
    def default_image_model(self) -> str:
        return "dall-e-3"

    async def generate_meme_text(
        self,
        topic: str,
        template: MemeTemplate,
        model: Optional[str] = None,
        style: Optional[str] = None,
        language: str = "en",
        **kwargs
    ) -> TextGenerationResult:
        """Generate meme text using GPT-4"""

        model = model or self.default_model
        style = style or "witty"

        # Build the prompt
        zone_descriptions = []
        for i, zone in enumerate(template.text_zones):
            zone_descriptions.append(f"- {zone.get('zone_name', f'zone_{i}')}: {zone.get('description', 'text area')}")

        examples_text = ""
        if template.example_texts:
            examples_text = "\n\nExamples of good texts for this template:\n"
            for ex in template.example_texts[:3]:
                examples_text += f"- {json.dumps(ex)}\n"

        user_prompt = f"""Create meme text for the following:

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

Respond with JSON object where keys are zone names and values are the text.
Example: {{"top": "When you...", "bottom": "But then..."}}

Keep each text short (max 50 characters) and punchy. Make it viral-worthy!"""

        try:
            response = await self.client.post(
                "/chat/completions",
                json={
                    "model": model,
                    "messages": [
                        {"role": "system", "content": self._build_system_prompt(language)},
                        {"role": "user", "content": user_prompt}
                    ],
                    "temperature": 0.8,
                    "max_tokens": 500,
                    "response_format": {"type": "json_object"}
                }
            )
            response.raise_for_status()
            data = response.json()

            # Parse response
            content = data["choices"][0]["message"]["content"]
            texts = json.loads(content)

            # Calculate cost
            usage = data.get("usage", {})
            input_tokens = usage.get("prompt_tokens", 0)
            output_tokens = usage.get("completion_tokens", 0)
            pricing = self.PRICING.get(model, self.PRICING["gpt-4o-mini"])
            cost = (input_tokens * pricing["input"] + output_tokens * pricing["output"]) / 1000

            return TextGenerationResult(
                texts=texts,
                raw_response=content,
                model_used=model,
                tokens_used=input_tokens + output_tokens,
                cost_estimate=cost,
                metadata={"usage": usage}
            )

        except Exception as e:
            # Return empty result with error info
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
        """Generate multiple meme suggestions"""

        model = model or self.default_model

        prompt = f"""Generate {num_suggestions} different meme ideas for the topic: "{topic}"

For each suggestion provide:
1. recommended_template: name of a classic meme template that would work well
2. template_type: one of [comparison, reaction, label, classic]
3. texts: object with text for each zone (top, bottom, left, right as applicable)
4. humor_style: the style of humor used (sarcastic, wholesome, absurd, etc.)
5. virality_score: 1-10 estimate of how viral this could be
6. explanation: brief explanation of why this is funny

Respond with JSON array of suggestions."""

        try:
            response = await self.client.post(
                "/chat/completions",
                json={
                    "model": model,
                    "messages": [
                        {"role": "system", "content": "You are a meme expert. Generate creative, viral meme ideas."},
                        {"role": "user", "content": prompt}
                    ],
                    "temperature": 0.9,
                    "max_tokens": 1500,
                    "response_format": {"type": "json_object"}
                }
            )
            response.raise_for_status()
            data = response.json()
            content = data["choices"][0]["message"]["content"]
            result = json.loads(content)

            # Handle both array and object with 'suggestions' key
            if isinstance(result, list):
                return result
            elif isinstance(result, dict) and "suggestions" in result:
                return result["suggestions"]
            else:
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
        """Generate image using DALL-E"""

        model = model or self.default_image_model

        try:
            request_body = {
                "model": model,
                "prompt": prompt,
                "n": 1,
                "size": size,
                "response_format": "b64_json"  # Get base64 data
            }

            # DALL-E 3 specific options
            if model == "dall-e-3":
                request_body["quality"] = kwargs.get("quality", "standard")
                if style:
                    request_body["style"] = style  # "vivid" or "natural"

            response = await self.client.post(
                "/images/generations",
                json=request_body
            )
            response.raise_for_status()
            data = response.json()

            image_data = base64.b64decode(data["data"][0]["b64_json"])
            revised_prompt = data["data"][0].get("revised_prompt", prompt)

            # Calculate cost
            pricing = self.PRICING.get(model, {})
            cost = pricing.get(size, 0.04)

            return ImageGenerationResult(
                image_data=image_data,
                prompt_used=revised_prompt,
                model_used=model,
                cost_estimate=cost,
                metadata={"size": size, "style": style}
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
        """Generate a complete meme image"""

        model = model or self.default_image_model

        # Build meme-specific prompt
        prompt_parts = [
            f"Create a meme image about: {topic}.",
            f"Style: {meme_style} internet meme aesthetic.",
            "Make it visually funny and shareable.",
            "Clean composition suitable for adding text overlays."
        ]

        if include_text and text_content:
            text_parts = [f'{k}: "{v}"' for k, v in text_content.items()]
            prompt_parts.append(f"Include the following text in the image: {', '.join(text_parts)}")
        else:
            prompt_parts.append("Do NOT include any text in the image - leave space for text to be added later.")

        prompt = " ".join(prompt_parts)

        return await self.generate_image(
            prompt=prompt,
            model=model,
            style="vivid" if meme_style in ["bold", "modern", "viral"] else "natural",
            **kwargs
        )

    async def close(self):
        """Close the HTTP client"""
        await self.client.aclose()
