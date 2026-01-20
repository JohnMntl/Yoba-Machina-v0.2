"""
Anthropic Provider - Claude for text generation
"""

import json
import httpx
from typing import Optional, List, Dict, Any

from app.services.providers.base import (
    BaseTextProvider,
    TextGenerationResult,
    MemeTemplate
)


class AnthropicProvider(BaseTextProvider):
    """Anthropic provider for text generation using Claude"""

    API_BASE = "https://api.anthropic.com/v1"

    # Pricing per 1M tokens
    PRICING = {
        "claude-3-5-sonnet-20241022": {"input": 3.0, "output": 15.0},
        "claude-3-5-haiku-20241022": {"input": 0.8, "output": 4.0},
        "claude-3-opus-20240229": {"input": 15.0, "output": 75.0},
        "claude-3-sonnet-20240229": {"input": 3.0, "output": 15.0},
        "claude-3-haiku-20240307": {"input": 0.25, "output": 1.25},
    }

    def __init__(self, api_key: str, **kwargs):
        self.api_key = api_key
        self.config = kwargs
        self.client = httpx.AsyncClient(
            base_url=self.API_BASE,
            headers={
                "x-api-key": api_key,
                "Content-Type": "application/json",
                "anthropic-version": "2023-06-01"
            },
            timeout=60.0
        )

    @property
    def provider_name(self) -> str:
        return "anthropic"

    @property
    def available_models(self) -> List[str]:
        return [
            "claude-3-5-sonnet-20241022",
            "claude-3-5-haiku-20241022",
            "claude-3-opus-20240229",
            "claude-3-sonnet-20240229",
            "claude-3-haiku-20240307"
        ]

    @property
    def default_model(self) -> str:
        return "claude-3-5-haiku-20241022"

    async def generate_meme_text(
        self,
        topic: str,
        template: MemeTemplate,
        model: Optional[str] = None,
        style: Optional[str] = None,
        language: str = "en",
        **kwargs
    ) -> TextGenerationResult:
        """Generate meme text using Claude"""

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

IMPORTANT: Respond ONLY with a JSON object where keys are zone names and values are the text.
Example: {{"top": "When you...", "bottom": "But then..."}}

Keep each text short (max 50 characters) and punchy. Make it viral-worthy!"""

        try:
            response = await self.client.post(
                "/messages",
                json={
                    "model": model,
                    "max_tokens": 500,
                    "system": self._build_system_prompt(language),
                    "messages": [
                        {"role": "user", "content": user_prompt}
                    ]
                }
            )
            response.raise_for_status()
            data = response.json()

            # Parse response - Claude returns content array
            content = data["content"][0]["text"]

            # Try to extract JSON from response
            try:
                # Handle case where Claude wraps JSON in markdown code blocks
                if "```json" in content:
                    content = content.split("```json")[1].split("```")[0].strip()
                elif "```" in content:
                    content = content.split("```")[1].split("```")[0].strip()
                texts = json.loads(content)
            except json.JSONDecodeError:
                # Try to find JSON object in text
                import re
                json_match = re.search(r'\{[^{}]*\}', content)
                if json_match:
                    texts = json.loads(json_match.group())
                else:
                    texts = {"error": "Failed to parse response", "raw": content}

            # Calculate cost
            usage = data.get("usage", {})
            input_tokens = usage.get("input_tokens", 0)
            output_tokens = usage.get("output_tokens", 0)
            pricing = self.PRICING.get(model, self.PRICING["claude-3-5-haiku-20241022"])
            cost = (input_tokens * pricing["input"] + output_tokens * pricing["output"]) / 1_000_000

            return TextGenerationResult(
                texts=texts,
                raw_response=content,
                model_used=model,
                tokens_used=input_tokens + output_tokens,
                cost_estimate=cost,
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
        """Generate multiple meme suggestions using Claude"""

        model = model or self.default_model

        prompt = f"""Generate {num_suggestions} different meme ideas for the topic: "{topic}"

For each suggestion provide:
1. recommended_template: name of a classic meme template that would work well (e.g., "Drake", "Distracted Boyfriend", "This is Fine", "Two Buttons", etc.)
2. template_type: one of [comparison, reaction, label, classic]
3. texts: object with text for each zone (top, bottom, left, right as applicable)
4. humor_style: the style of humor used (sarcastic, wholesome, absurd, ironic, dark, etc.)
5. virality_score: 1-10 estimate of how viral this could be
6. explanation: brief explanation of why this is funny

IMPORTANT: Respond ONLY with a JSON object containing a "suggestions" array.
Example format:
{{"suggestions": [
  {{
    "recommended_template": "Drake",
    "template_type": "comparison",
    "texts": {{"top": "Text 1", "bottom": "Text 2"}},
    "humor_style": "sarcastic",
    "virality_score": 8,
    "explanation": "Why it's funny"
  }}
]}}"""

        try:
            response = await self.client.post(
                "/messages",
                json={
                    "model": model,
                    "max_tokens": 2000,
                    "system": "You are a meme expert and viral content creator. Generate creative, funny, and shareable meme ideas. Always respond with valid JSON.",
                    "messages": [
                        {"role": "user", "content": prompt}
                    ]
                }
            )
            response.raise_for_status()
            data = response.json()
            content = data["content"][0]["text"]

            # Parse JSON from response
            try:
                if "```json" in content:
                    content = content.split("```json")[1].split("```")[0].strip()
                elif "```" in content:
                    content = content.split("```")[1].split("```")[0].strip()
                result = json.loads(content)
            except json.JSONDecodeError:
                import re
                json_match = re.search(r'\{[\s\S]*\}', content)
                if json_match:
                    result = json.loads(json_match.group())
                else:
                    return [{"error": "Failed to parse response"}]

            if isinstance(result, list):
                return result
            elif isinstance(result, dict) and "suggestions" in result:
                return result["suggestions"]
            else:
                return [result]

        except Exception as e:
            return [{"error": str(e)}]

    async def analyze_meme_potential(
        self,
        topic: str,
        context: Optional[str] = None,
        model: Optional[str] = None
    ) -> Dict[str, Any]:
        """Analyze a topic's meme potential - Claude excels at this"""

        model = model or "claude-3-5-sonnet-20241022"  # Use Sonnet for analysis

        prompt = f"""Analyze the meme potential of this topic: "{topic}"
{f"Additional context: {context}" if context else ""}

Provide analysis including:
1. meme_potential_score: 1-10
2. best_angles: list of funny angles to approach this topic
3. recommended_formats: list of meme formats that would work
4. timing_relevance: how time-sensitive is this topic (evergreen, trending, urgent)
5. target_audiences: who would find memes about this funny
6. potential_risks: any risks of the topic being too sensitive
7. viral_factors: what elements could make memes about this go viral

Respond with JSON."""

        try:
            response = await self.client.post(
                "/messages",
                json={
                    "model": model,
                    "max_tokens": 1500,
                    "system": "You are an expert at analyzing viral content and meme culture. Provide insightful analysis.",
                    "messages": [
                        {"role": "user", "content": prompt}
                    ]
                }
            )
            response.raise_for_status()
            data = response.json()
            content = data["content"][0]["text"]

            # Parse JSON
            try:
                if "```json" in content:
                    content = content.split("```json")[1].split("```")[0].strip()
                elif "```" in content:
                    content = content.split("```")[1].split("```")[0].strip()
                return json.loads(content)
            except json.JSONDecodeError:
                import re
                json_match = re.search(r'\{[\s\S]*\}', content)
                if json_match:
                    return json.loads(json_match.group())
                return {"error": "Failed to parse", "raw": content}

        except Exception as e:
            return {"error": str(e)}

    async def close(self):
        """Close the HTTP client"""
        await self.client.aclose()
