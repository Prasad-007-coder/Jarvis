from __future__ import annotations

from PIL import Image, ImageDraw


def make_icon(size: int = 64) -> Image.Image:
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.ellipse([4, 4, size - 4, size - 4], fill=(0, 180, 255, 255))
    draw.ellipse([size * 0.28, size * 0.28, size * 0.72, size * 0.72], fill=(15, 35, 55, 255))
    draw.rectangle([size * 0.42, size * 0.35, size * 0.58, size * 0.55], fill=(0, 220, 255, 255))
    return img
