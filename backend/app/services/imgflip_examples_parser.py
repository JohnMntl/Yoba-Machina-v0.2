"""
Imgflip Meme Examples Parser
Fetches example memes for each template to understand context and usage patterns.
"""

import httpx
import json
import asyncio
import re
from pathlib import Path
from typing import Optional
from dataclasses import dataclass, asdict, field
from datetime import datetime, timezone
from urllib.parse import quote


@dataclass
class MemeExample:
    """Represents a single meme example."""
    image_url: str
    alt_text: str  # Often contains the caption/context
    page_url: str
    views: Optional[int] = None
    upvotes: Optional[int] = None


@dataclass
class TemplateWithExamples:
    """Meme template with usage examples."""
    id: str
    name: str
    template_url: str
    slug: str
    width: int
    height: int
    box_count: int
    captions_count: int
    examples: list[MemeExample] = field(default_factory=list)


class ImgflipExamplesParser:
    """Parser for fetching meme templates with usage examples."""

    API_URL = "https://api.imgflip.com/get_memes"
    BASE_URL = "https://imgflip.com"

    def __init__(self, output_dir: Optional[Path] = None):
        if output_dir is None:
            output_dir = Path(__file__).parent.parent.parent.parent / "data" / "imgflip_memes"
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def _name_to_slug(self, name: str) -> str:
        """Convert meme name to URL slug."""
        # Remove special characters and replace spaces with hyphens
        slug = re.sub(r'[^\w\s-]', '', name)
        slug = re.sub(r'\s+', '-', slug)
        return slug

    async def fetch_templates(self) -> list[dict]:
        """Fetch meme templates from API."""
        async with httpx.AsyncClient() as client:
            response = await client.get(self.API_URL, timeout=30.0)
            response.raise_for_status()
            data = response.json()

            if not data.get("success"):
                raise Exception(f"API error: {data.get('error_message')}")

            return data["data"]["memes"]

    def _example_matches_template(self, alt_text: str, template_name: str) -> bool:
        """Check if an example's alt text indicates it belongs to the given template."""
        alt_lower = alt_text.lower()
        name_lower = template_name.lower()

        # Direct match
        if name_lower in alt_lower:
            return True

        # Check if most words from template name appear in alt text
        name_words = set(name_lower.split())
        alt_words = set(alt_lower.split())

        # Remove common words
        common_words = {'the', 'a', 'an', 'is', 'are', 'in', 'on', 'at', 'to', 'for', 'of', 'and', 'or'}
        name_words = name_words - common_words

        if len(name_words) > 0:
            matching_words = name_words & alt_words
            if len(matching_words) >= max(1, len(name_words) // 2):
                return True

        return False

    def _parse_examples_from_html(
        self,
        html: str,
        template_name: str,
        max_examples: int,
        filter_by_template: bool = True
    ) -> list[MemeExample]:
        """Parse meme examples from HTML content."""
        examples = []
        seen_ids = set()

        # Pattern: <img ... src="//i.imgflip.com/[optional/path/]xxxxx.jpg" alt="caption text" ...>
        img_pattern = r'<img[^>]*src=["\'](?:https?:)?//i\.imgflip\.com/(?:(\d+)/)?([a-zA-Z0-9]+)\.(jpg|png|gif)["\'][^>]*alt=["\']([^"\']*)["\']'
        img_pattern_alt = r'<img[^>]*alt=["\']([^"\']*)["\'][^>]*src=["\'](?:https?:)?//i\.imgflip\.com/(?:(\d+)/)?([a-zA-Z0-9]+)\.(jpg|png|gif)["\']'

        matches = re.findall(img_pattern, html, re.IGNORECASE)
        matches_alt = re.findall(img_pattern_alt, html, re.IGNORECASE)

        # Process matches (src before alt)
        for path_prefix, img_id, ext, alt_text in matches:
            if img_id in seen_ids or len(examples) >= max_examples:
                continue

            # Skip template image itself and tiny thumbnails
            if 'template' in alt_text.lower() or len(img_id) < 4:
                continue

            # Filter by template name if required
            if filter_by_template and not self._example_matches_template(alt_text, template_name):
                continue

            seen_ids.add(img_id)
            if path_prefix:
                image_url = f"https://i.imgflip.com/{path_prefix}/{img_id}.{ext}"
            else:
                image_url = f"https://i.imgflip.com/{img_id}.{ext}"

            examples.append(MemeExample(
                image_url=image_url,
                alt_text=alt_text.strip(),
                page_url=f"{self.BASE_URL}/i/{img_id}"
            ))

        # Process matches (alt before src)
        for alt_text, path_prefix, img_id, ext in matches_alt:
            if img_id in seen_ids or len(examples) >= max_examples:
                continue

            if 'template' in alt_text.lower() or len(img_id) < 4:
                continue

            if filter_by_template and not self._example_matches_template(alt_text, template_name):
                continue

            seen_ids.add(img_id)
            if path_prefix:
                image_url = f"https://i.imgflip.com/{path_prefix}/{img_id}.{ext}"
            else:
                image_url = f"https://i.imgflip.com/{img_id}.{ext}"

            examples.append(MemeExample(
                image_url=image_url,
                alt_text=alt_text.strip(),
                page_url=f"{self.BASE_URL}/i/{img_id}"
            ))

        return examples

    async def fetch_examples_for_template(
        self,
        template_name: str,
        template_id: str,
        max_examples: int = 20,
        client: Optional[httpx.AsyncClient] = None
    ) -> list[MemeExample]:
        """
        Fetch example memes for a specific template by parsing the HTML page.
        First tries the template page, then falls back to search if needed.

        Args:
            template_name: Name of the meme template
            template_id: Imgflip template ID
            max_examples: Maximum number of examples to fetch
            client: Optional httpx client to reuse
        """
        slug = self._name_to_slug(template_name)
        examples = []
        should_close = client is None

        if client is None:
            client = httpx.AsyncClient()

        try:
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
            }

            # Try template page first
            url = f"{self.BASE_URL}/meme/{slug}"
            response = await client.get(url, headers=headers, timeout=30.0, follow_redirects=True)

            if response.status_code == 200:
                examples = self._parse_examples_from_html(
                    response.text, template_name, max_examples, filter_by_template=True
                )

            # If not enough examples, try search
            if len(examples) < max_examples // 2:
                search_url = f"{self.BASE_URL}/memesearch?q={quote(template_name)}"
                await asyncio.sleep(0.2)  # Rate limiting
                response = await client.get(search_url, headers=headers, timeout=30.0, follow_redirects=True)

                if response.status_code == 200:
                    search_examples = self._parse_examples_from_html(
                        response.text, template_name, max_examples - len(examples), filter_by_template=True
                    )
                    # Add unique examples
                    existing_urls = {e.image_url for e in examples}
                    for ex in search_examples:
                        if ex.image_url not in existing_urls and len(examples) < max_examples:
                            examples.append(ex)
                            existing_urls.add(ex.image_url)

            # If still no examples, relax filtering and take any examples from template page
            # (for templates where naming doesn't match)
            if len(examples) == 0:
                url = f"{self.BASE_URL}/meme/{slug}"
                response = await client.get(url, headers=headers, timeout=30.0, follow_redirects=True)
                if response.status_code == 200:
                    examples = self._parse_examples_from_html(
                        response.text, template_name, max_examples, filter_by_template=False
                    )

        except Exception as e:
            print(f"  Error fetching examples for {template_name}: {e}")
        finally:
            if should_close:
                await client.aclose()

        return examples[:max_examples]

    async def parse_templates_with_examples(
        self,
        max_templates: int = 50,
        examples_per_template: int = 15,
        delay_between_requests: float = 0.5
    ) -> list[TemplateWithExamples]:
        """
        Fetch templates and their usage examples.

        Args:
            max_templates: Maximum number of templates to process
            examples_per_template: Number of examples per template
            delay_between_requests: Delay between requests to be respectful
        """
        print("Fetching template list from API...")
        templates_data = await self.fetch_templates()
        templates_data = templates_data[:max_templates]

        print(f"Processing {len(templates_data)} templates...")

        results = []

        async with httpx.AsyncClient() as client:
            for i, t in enumerate(templates_data, 1):
                name = t["name"]
                print(f"[{i}/{len(templates_data)}] {name}...")

                examples = await self.fetch_examples_for_template(
                    template_name=name,
                    template_id=str(t["id"]),
                    max_examples=examples_per_template,
                    client=client
                )

                template = TemplateWithExamples(
                    id=str(t["id"]),
                    name=name,
                    template_url=t["url"],
                    slug=self._name_to_slug(name),
                    width=t["width"],
                    height=t["height"],
                    box_count=t["box_count"],
                    captions_count=t.get("captions", 0),
                    examples=examples
                )

                results.append(template)
                print(f"  Found {len(examples)} examples")

                # Be respectful to the server
                if i < len(templates_data):
                    await asyncio.sleep(delay_between_requests)

        return results

    def save_to_json(
        self,
        templates: list[TemplateWithExamples],
        filename: str = "templates_with_examples.json"
    ) -> Path:
        """Save templates with examples to JSON."""
        output_path = self.output_dir / filename

        output_data = {
            "source": "imgflip.com",
            "fetched_at": datetime.now(timezone.utc).isoformat(),
            "total_templates": len(templates),
            "total_examples": sum(len(t.examples) for t in templates),
            "templates": [
                {
                    **{k: v for k, v in asdict(t).items() if k != "examples"},
                    "examples": [asdict(e) for e in t.examples]
                }
                for t in templates
            ]
        }

        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(output_data, f, indent=2, ensure_ascii=False)

        return output_path

    async def download_example_images(
        self,
        templates: list[TemplateWithExamples],
        max_per_template: int = 10
    ) -> dict[str, list[Path]]:
        """
        Download example images for each template.

        Returns:
            Dict mapping template ID to list of downloaded image paths
        """
        downloaded = {}

        async with httpx.AsyncClient() as client:
            for template in templates:
                template_dir = self.output_dir / "examples" / template.slug
                template_dir.mkdir(parents=True, exist_ok=True)

                downloaded[template.id] = []

                for i, example in enumerate(template.examples[:max_per_template]):
                    try:
                        response = await client.get(example.image_url, timeout=30.0)
                        response.raise_for_status()

                        ext = Path(example.image_url).suffix or ".jpg"
                        filename = f"example_{i+1:02d}{ext}"
                        filepath = template_dir / filename

                        with open(filepath, "wb") as f:
                            f.write(response.content)

                        downloaded[template.id].append(filepath)

                    except Exception as e:
                        print(f"Failed to download {example.image_url}: {e}")

                    await asyncio.sleep(0.2)  # Rate limiting

                print(f"Downloaded {len(downloaded[template.id])} images for {template.name}")

        return downloaded


async def main():
    """Run the examples parser."""
    parser = ImgflipExamplesParser()

    # Parse templates with examples
    templates = await parser.parse_templates_with_examples(
        max_templates=100,  # All 100 templates
        examples_per_template=20,  # 20 examples each
        delay_between_requests=0.3
    )

    # Save to JSON
    json_path = parser.save_to_json(templates)

    print(f"\n{'='*50}")
    print(f"Done! Saved {len(templates)} templates with examples")
    print(f"Output: {json_path}")

    # Show summary
    total_examples = sum(len(t.examples) for t in templates)
    print(f"Total examples collected: {total_examples}")

    # Download example images
    print(f"\n{'='*50}")
    print("Downloading example images...")
    downloaded = await parser.download_example_images(templates, max_per_template=20)
    total_downloaded = sum(len(paths) for paths in downloaded.values())
    print(f"\nTotal images downloaded: {total_downloaded}")

    print("\nTop 5 templates:")
    for t in templates[:5]:
        print(f"  - {t.name}: {len(t.examples)} examples")
        if t.examples:
            print(f"    Example: \"{t.examples[0].alt_text[:60]}...\"" if len(t.examples[0].alt_text) > 60 else f"    Example: \"{t.examples[0].alt_text}\"")


if __name__ == "__main__":
    asyncio.run(main())
