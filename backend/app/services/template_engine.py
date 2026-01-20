"""
Template Engine - Pillow-based meme image rendering
"""

import io
import os
import textwrap
from pathlib import Path
from typing import Optional, Dict, Any, List, Tuple, Union
from dataclasses import dataclass

from PIL import Image, ImageDraw, ImageFont, ImageFilter


@dataclass
class TextStyle:
    """Text styling options"""
    font_size: int = 32
    font_color: str = "#FFFFFF"
    font_family: str = "Impact"
    stroke_color: str = "#000000"
    stroke_width: int = 2
    align_horizontal: str = "center"  # left, center, right
    align_vertical: str = "center"    # top, center, bottom
    uppercase: bool = True
    max_chars: int = 100
    line_spacing: int = 4
    shadow: bool = False
    shadow_offset: Tuple[int, int] = (2, 2)
    shadow_color: str = "#000000"


@dataclass
class TextZoneConfig:
    """Configuration for a text zone on the template"""
    zone_name: str
    x: float
    y: float
    width: float
    height: float
    is_relative: bool = True
    style: Optional[TextStyle] = None


class TemplateEngine:
    """
    Engine for rendering text onto meme templates using Pillow
    """

    # Common fonts for memes
    FONT_PATHS = {
        "Impact": [
            "/usr/share/fonts/truetype/msttcorefonts/Impact.ttf",
            "/Library/Fonts/Impact.ttf",
            "C:\\Windows\\Fonts\\impact.ttf",
            "impact.ttf"
        ],
        "Arial": [
            "/usr/share/fonts/truetype/msttcorefonts/Arial.ttf",
            "/Library/Fonts/Arial.ttf",
            "C:\\Windows\\Fonts\\arial.ttf",
            "arial.ttf"
        ],
        "Comic Sans": [
            "/usr/share/fonts/truetype/msttcorefonts/Comic_Sans_MS.ttf",
            "/Library/Fonts/Comic Sans MS.ttf",
            "C:\\Windows\\Fonts\\comic.ttf",
            "comic.ttf"
        ]
    }

    def __init__(self, templates_dir: Optional[Path] = None, fonts_dir: Optional[Path] = None):
        self.templates_dir = templates_dir or Path("data/meme_templates")
        self.fonts_dir = fonts_dir or Path("fonts")
        self._font_cache: Dict[str, ImageFont.FreeTypeFont] = {}

    def _get_font(self, font_family: str, font_size: int) -> ImageFont.FreeTypeFont:
        """Get or cache a font"""
        cache_key = f"{font_family}_{font_size}"
        if cache_key in self._font_cache:
            return self._font_cache[cache_key]

        font = None

        # Try known paths for this font family
        if font_family in self.FONT_PATHS:
            for path in self.FONT_PATHS[font_family]:
                try:
                    font = ImageFont.truetype(path, font_size)
                    break
                except (OSError, IOError):
                    continue

        # Try fonts directory
        if font is None and self.fonts_dir.exists():
            for ext in [".ttf", ".otf"]:
                font_path = self.fonts_dir / f"{font_family}{ext}"
                if font_path.exists():
                    try:
                        font = ImageFont.truetype(str(font_path), font_size)
                        break
                    except (OSError, IOError):
                        continue

        # Fallback to default
        if font is None:
            try:
                font = ImageFont.truetype("arial.ttf", font_size)
            except (OSError, IOError):
                font = ImageFont.load_default()

        self._font_cache[cache_key] = font
        return font

    def _parse_color(self, color: str) -> Tuple[int, int, int, int]:
        """Parse color string to RGBA tuple"""
        if color.startswith("#"):
            color = color[1:]
            if len(color) == 6:
                return tuple(int(color[i:i+2], 16) for i in (0, 2, 4)) + (255,)
            elif len(color) == 8:
                return tuple(int(color[i:i+2], 16) for i in (0, 2, 4, 6))
        elif color.startswith("rgb"):
            # Handle rgb(r, g, b) or rgba(r, g, b, a)
            import re
            values = re.findall(r'\d+', color)
            if len(values) >= 3:
                r, g, b = int(values[0]), int(values[1]), int(values[2])
                a = int(values[3]) if len(values) > 3 else 255
                return (r, g, b, a)
        return (255, 255, 255, 255)

    def _wrap_text(self, text: str, font: ImageFont.FreeTypeFont, max_width: int) -> List[str]:
        """Wrap text to fit within max_width pixels"""
        words = text.split()
        lines = []
        current_line = []

        for word in words:
            test_line = ' '.join(current_line + [word])
            bbox = font.getbbox(test_line)
            text_width = bbox[2] - bbox[0]

            if text_width <= max_width:
                current_line.append(word)
            else:
                if current_line:
                    lines.append(' '.join(current_line))
                current_line = [word]

        if current_line:
            lines.append(' '.join(current_line))

        return lines if lines else [text]

    def _calculate_text_position(
        self,
        lines: List[str],
        font: ImageFont.FreeTypeFont,
        zone_x: int,
        zone_y: int,
        zone_width: int,
        zone_height: int,
        align_h: str,
        align_v: str,
        line_spacing: int
    ) -> List[Tuple[int, int, str]]:
        """Calculate position for each line of text"""
        positions = []

        # Calculate total text block height
        line_heights = []
        for line in lines:
            bbox = font.getbbox(line)
            line_heights.append(bbox[3] - bbox[1])

        total_height = sum(line_heights) + line_spacing * (len(lines) - 1)

        # Vertical alignment
        if align_v == "top":
            current_y = zone_y
        elif align_v == "bottom":
            current_y = zone_y + zone_height - total_height
        else:  # center
            current_y = zone_y + (zone_height - total_height) // 2

        # Position each line
        for i, line in enumerate(lines):
            bbox = font.getbbox(line)
            line_width = bbox[2] - bbox[0]
            line_height = line_heights[i]

            # Horizontal alignment
            if align_h == "left":
                x = zone_x
            elif align_h == "right":
                x = zone_x + zone_width - line_width
            else:  # center
                x = zone_x + (zone_width - line_width) // 2

            positions.append((x, current_y, line))
            current_y += line_height + line_spacing

        return positions

    def _draw_text_with_outline(
        self,
        draw: ImageDraw.ImageDraw,
        x: int,
        y: int,
        text: str,
        font: ImageFont.FreeTypeFont,
        fill_color: Tuple,
        stroke_color: Tuple,
        stroke_width: int,
        shadow: bool = False,
        shadow_offset: Tuple[int, int] = (2, 2),
        shadow_color: str = "#000000"
    ):
        """Draw text with outline and optional shadow"""
        # Draw shadow
        if shadow:
            shadow_rgba = self._parse_color(shadow_color)
            draw.text(
                (x + shadow_offset[0], y + shadow_offset[1]),
                text,
                font=font,
                fill=shadow_rgba
            )

        # Draw outline
        if stroke_width > 0:
            for dx in range(-stroke_width, stroke_width + 1):
                for dy in range(-stroke_width, stroke_width + 1):
                    if dx != 0 or dy != 0:
                        draw.text((x + dx, y + dy), text, font=font, fill=stroke_color)

        # Draw main text
        draw.text((x, y), text, font=font, fill=fill_color)

    def render_text_on_image(
        self,
        image: Union[Image.Image, bytes, str, Path],
        texts: Dict[str, str],
        zones: List[TextZoneConfig],
        default_style: Optional[TextStyle] = None
    ) -> Image.Image:
        """
        Render text onto an image based on zone configurations

        Args:
            image: PIL Image, bytes, or path to image file
            texts: Dict mapping zone names to text content
            zones: List of TextZoneConfig for each text zone
            default_style: Default style to use if zone doesn't specify one

        Returns:
            PIL Image with text rendered
        """
        # Load image
        if isinstance(image, (str, Path)):
            img = Image.open(image).convert("RGBA")
        elif isinstance(image, bytes):
            img = Image.open(io.BytesIO(image)).convert("RGBA")
        else:
            img = image.convert("RGBA")

        # Create drawing context
        draw = ImageDraw.Draw(img)
        img_width, img_height = img.size

        default_style = default_style or TextStyle()

        for zone in zones:
            text = texts.get(zone.zone_name, "")
            if not text:
                continue

            style = zone.style or default_style

            # Apply uppercase if needed
            if style.uppercase:
                text = text.upper()

            # Truncate if needed
            if len(text) > style.max_chars:
                text = text[:style.max_chars - 3] + "..."

            # Calculate absolute positions
            if zone.is_relative:
                abs_x = int(zone.x * img_width)
                abs_y = int(zone.y * img_height)
                abs_width = int(zone.width * img_width)
                abs_height = int(zone.height * img_height)
            else:
                abs_x = int(zone.x)
                abs_y = int(zone.y)
                abs_width = int(zone.width)
                abs_height = int(zone.height)

            # Get font
            font = self._get_font(style.font_family, style.font_size)

            # Wrap text
            lines = self._wrap_text(text, font, abs_width)

            # Calculate positions
            positions = self._calculate_text_position(
                lines, font,
                abs_x, abs_y, abs_width, abs_height,
                style.align_horizontal, style.align_vertical,
                style.line_spacing
            )

            # Parse colors
            fill_color = self._parse_color(style.font_color)
            stroke_color = self._parse_color(style.stroke_color)

            # Draw each line
            for x, y, line in positions:
                self._draw_text_with_outline(
                    draw, x, y, line, font,
                    fill_color, stroke_color, style.stroke_width,
                    style.shadow, style.shadow_offset, style.shadow_color
                )

        return img

    def render_classic_meme(
        self,
        image: Union[Image.Image, bytes, str, Path],
        top_text: Optional[str] = None,
        bottom_text: Optional[str] = None,
        style: Optional[TextStyle] = None
    ) -> Image.Image:
        """
        Render a classic meme with top and bottom text

        Convenience method for the most common meme format
        """
        style = style or TextStyle(
            font_size=48,
            font_color="#FFFFFF",
            stroke_color="#000000",
            stroke_width=3,
            uppercase=True
        )

        texts = {}
        if top_text:
            texts["top"] = top_text
        if bottom_text:
            texts["bottom"] = bottom_text

        zones = [
            TextZoneConfig(
                zone_name="top",
                x=0.05, y=0.02,
                width=0.9, height=0.2,
                is_relative=True,
                style=TextStyle(
                    **{**style.__dict__, "align_vertical": "top"}
                )
            ),
            TextZoneConfig(
                zone_name="bottom",
                x=0.05, y=0.78,
                width=0.9, height=0.2,
                is_relative=True,
                style=TextStyle(
                    **{**style.__dict__, "align_vertical": "bottom"}
                )
            )
        ]

        return self.render_text_on_image(image, texts, zones, style)

    def render_comparison_meme(
        self,
        image: Union[Image.Image, bytes, str, Path],
        left_text: Optional[str] = None,
        right_text: Optional[str] = None,
        top_text: Optional[str] = None,
        style: Optional[TextStyle] = None
    ) -> Image.Image:
        """
        Render a comparison meme (like Distracted Boyfriend)
        """
        style = style or TextStyle(font_size=28, stroke_width=2)

        texts = {}
        if left_text:
            texts["left"] = left_text
        if right_text:
            texts["right"] = right_text
        if top_text:
            texts["top"] = top_text

        zones = [
            TextZoneConfig(
                zone_name="top",
                x=0.1, y=0.02,
                width=0.8, height=0.15,
                style=style
            ),
            TextZoneConfig(
                zone_name="left",
                x=0.02, y=0.4,
                width=0.3, height=0.2,
                style=style
            ),
            TextZoneConfig(
                zone_name="right",
                x=0.68, y=0.4,
                width=0.3, height=0.2,
                style=style
            )
        ]

        return self.render_text_on_image(image, texts, zones, style)

    def save_image(
        self,
        image: Image.Image,
        output_path: Union[str, Path],
        format: str = "PNG",
        quality: int = 95
    ) -> str:
        """Save image to file"""
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        if format.upper() == "JPEG":
            # Convert RGBA to RGB for JPEG
            if image.mode == "RGBA":
                background = Image.new("RGB", image.size, (255, 255, 255))
                background.paste(image, mask=image.split()[3])
                image = background
            image.save(output_path, format="JPEG", quality=quality)
        else:
            image.save(output_path, format=format)

        return str(output_path)

    def to_bytes(self, image: Image.Image, format: str = "PNG") -> bytes:
        """Convert image to bytes"""
        buffer = io.BytesIO()
        if format.upper() == "JPEG" and image.mode == "RGBA":
            background = Image.new("RGB", image.size, (255, 255, 255))
            background.paste(image, mask=image.split()[3])
            background.save(buffer, format="JPEG", quality=95)
        else:
            image.save(buffer, format=format)
        return buffer.getvalue()

    def resize_image(
        self,
        image: Image.Image,
        max_size: Tuple[int, int] = (1024, 1024),
        maintain_aspect: bool = True
    ) -> Image.Image:
        """Resize image while maintaining aspect ratio"""
        if maintain_aspect:
            image.thumbnail(max_size, Image.Resampling.LANCZOS)
            return image
        else:
            return image.resize(max_size, Image.Resampling.LANCZOS)

    def add_watermark(
        self,
        image: Image.Image,
        watermark_text: str = "Generated by MemeGen AI",
        position: str = "bottom-right",
        opacity: float = 0.5
    ) -> Image.Image:
        """Add a subtle watermark to the image"""
        img = image.convert("RGBA")
        watermark = Image.new("RGBA", img.size, (0, 0, 0, 0))
        draw = ImageDraw.Draw(watermark)

        font = self._get_font("Arial", 14)
        bbox = font.getbbox(watermark_text)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]

        # Calculate position
        padding = 10
        if position == "bottom-right":
            x = img.width - text_width - padding
            y = img.height - text_height - padding
        elif position == "bottom-left":
            x = padding
            y = img.height - text_height - padding
        elif position == "top-right":
            x = img.width - text_width - padding
            y = padding
        else:  # top-left
            x = padding
            y = padding

        # Draw watermark
        alpha = int(255 * opacity)
        draw.text((x, y), watermark_text, font=font, fill=(255, 255, 255, alpha))

        return Image.alpha_composite(img, watermark)
