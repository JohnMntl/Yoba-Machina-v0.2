"""
Imgflip Meme Parser
Fetches popular meme templates from Imgflip API and saves them locally.
"""

import httpx
import json
import asyncio
from pathlib import Path
from typing import Optional
from dataclasses import dataclass, asdict
from datetime import datetime, timezone


@dataclass
class ImgflipMeme:
    """Represents a meme template from Imgflip."""
    id: str
    name: str
    url: str
    width: int
    height: int
    box_count: int
    captions: int = 0  # Usage popularity metric


class ImgflipParser:
    """Parser for fetching memes from Imgflip API."""

    API_URL = "https://api.imgflip.com/get_memes"

    def __init__(self, output_dir: Optional[Path] = None):
        """
        Initialize the parser.

        Args:
            output_dir: Directory to save parsed memes. Defaults to data/imgflip_memes/
        """
        if output_dir is None:
            output_dir = Path(__file__).parent.parent.parent.parent / "data" / "imgflip_memes"
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    async def fetch_memes(self) -> list[ImgflipMeme]:
        """
        Fetch meme templates from Imgflip API.

        Returns:
            List of ImgflipMeme objects
        """
        async with httpx.AsyncClient() as client:
            response = await client.get(self.API_URL, timeout=30.0)
            response.raise_for_status()

            data = response.json()

            if not data.get("success"):
                raise Exception(f"Imgflip API error: {data.get('error_message', 'Unknown error')}")

            memes = []
            for meme_data in data["data"]["memes"]:
                meme = ImgflipMeme(
                    id=str(meme_data["id"]),
                    name=meme_data["name"],
                    url=meme_data["url"],
                    width=meme_data["width"],
                    height=meme_data["height"],
                    box_count=meme_data["box_count"],
                    captions=meme_data.get("captions", 0)
                )
                memes.append(meme)

            return memes

    def save_to_json(self, memes: list[ImgflipMeme], filename: str = "imgflip_memes.json") -> Path:
        """
        Save memes to a JSON file.

        Args:
            memes: List of ImgflipMeme objects
            filename: Output filename

        Returns:
            Path to the saved file
        """
        output_path = self.output_dir / filename

        output_data = {
            "source": "imgflip.com",
            "api_endpoint": self.API_URL,
            "fetched_at": datetime.now(timezone.utc).isoformat(),
            "total_count": len(memes),
            "memes": [asdict(meme) for meme in memes]
        }

        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(output_data, f, indent=2, ensure_ascii=False)

        return output_path

    async def download_images(self, memes: list[ImgflipMeme], max_concurrent: int = 5) -> dict[str, Path]:
        """
        Download meme images locally.

        Args:
            memes: List of memes to download
            max_concurrent: Maximum concurrent downloads

        Returns:
            Dict mapping meme ID to local file path
        """
        images_dir = self.output_dir / "images"
        images_dir.mkdir(exist_ok=True)

        downloaded = {}
        semaphore = asyncio.Semaphore(max_concurrent)

        async def download_one(meme: ImgflipMeme) -> tuple[str, Optional[Path]]:
            async with semaphore:
                try:
                    async with httpx.AsyncClient() as client:
                        response = await client.get(meme.url, timeout=30.0)
                        response.raise_for_status()

                        # Get extension from URL
                        ext = Path(meme.url).suffix or ".jpg"
                        filename = f"{meme.id}{ext}"
                        filepath = images_dir / filename

                        with open(filepath, "wb") as f:
                            f.write(response.content)

                        return meme.id, filepath
                except Exception as e:
                    print(f"Failed to download {meme.name}: {e}")
                    return meme.id, None

        tasks = [download_one(meme) for meme in memes]
        results = await asyncio.gather(*tasks)

        for meme_id, path in results:
            if path:
                downloaded[meme_id] = path

        return downloaded

    async def parse_and_save(self, download_images: bool = False) -> tuple[Path, int]:
        """
        Fetch memes from API and save to JSON.

        Args:
            download_images: Whether to also download meme images

        Returns:
            Tuple of (json_path, meme_count)
        """
        print("Fetching memes from Imgflip API...")
        memes = await self.fetch_memes()
        print(f"Fetched {len(memes)} memes")

        json_path = self.save_to_json(memes)
        print(f"Saved to {json_path}")

        if download_images:
            print("Downloading meme images...")
            downloaded = await self.download_images(memes)
            print(f"Downloaded {len(downloaded)} images")

        return json_path, len(memes)


async def main():
    """Run the parser."""
    parser = ImgflipParser()

    # Parse and save with downloading images
    json_path, count = await parser.parse_and_save(download_images=True)

    print(f"\nDone! Parsed {count} memes.")
    print(f"Output: {json_path}")

    # Show first 5 memes
    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    print("\nTop 5 memes by popularity:")
    for i, meme in enumerate(data["memes"][:5], 1):
        print(f"  {i}. {meme['name']} (ID: {meme['id']}, boxes: {meme['box_count']})")


if __name__ == "__main__":
    asyncio.run(main())
