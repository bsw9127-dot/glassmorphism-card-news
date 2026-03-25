"""
Glassmorphism overlay effect using Pillow.

Creates a frosted glass card on top of a background image:
  1. Crop the card region from background
  2. Apply gaussian blur (backdrop-filter equivalent)
  3. Overlay a semi-transparent tinted layer
  4. Draw rounded border with subtle white stroke
  5. Add soft drop shadow for depth
"""

from __future__ import annotations

from PIL import Image, ImageDraw, ImageFilter
from typing import Optional, Tuple


def _rounded_mask(size: Tuple[int, int], radius: int) -> Image.Image:
    """Create a rounded rectangle mask (L mode)."""
    mask = Image.new("L", size, 0)
    draw = ImageDraw.Draw(mask)
    draw.rounded_rectangle(
        [(0, 0), (size[0] - 1, size[1] - 1)], radius=radius, fill=255
    )
    return mask


def create_glass_card(
    background: Image.Image,
    card_region: Tuple[int, int, int, int],
    *,
    blur_radius: int = 16,
    tint_color: Tuple[int, int, int] = (255, 255, 255),
    tint_opacity: int = 40,
    border_color: Tuple[int, int, int] = (255, 255, 255),
    border_opacity: int = 60,
    border_width: int = 2,
    corner_radius: int = 24,
    shadow_blur: int = 20,
    shadow_opacity: int = 50,
    shadow_offset: Tuple[int, int] = (0, 8),
    noise_amount: float = 0.04,
) -> Image.Image:
    """
    Apply glassmorphism overlay on a background image.

    Args:
        background: Source image (RGB or RGBA).
        card_region: (x1, y1, x2, y2) where the glass card sits.
        blur_radius: Gaussian blur sigma (CSS backdrop-filter: blur).
        tint_color: Color of the translucent overlay (default white).
        tint_opacity: 0-255 alpha of the tint layer.
        border_color: Color of the card border.
        border_opacity: 0-255 alpha of the border.
        border_width: Border stroke width in pixels.
        corner_radius: Border radius for rounded corners.
        shadow_blur: Blur radius for the drop shadow.
        shadow_opacity: 0-255 alpha of the shadow.
        shadow_offset: (dx, dy) pixel offset of the shadow.
        noise_amount: Noise texture intensity (0.0–1.0). 0 = no noise.

    Returns:
        New image (RGBA) with the glass card composited.
    """
    bg = background.convert("RGBA")
    x1, y1, x2, y2 = card_region
    card_w = x2 - x1
    card_h = y2 - y1

    if card_w <= 0 or card_h <= 0:
        return bg

    result = bg.copy()

    # --- 1. Drop shadow ---
    if shadow_opacity > 0 and shadow_blur > 0:
        shadow_layer = Image.new("RGBA", bg.size, (0, 0, 0, 0))
        sd = ImageDraw.Draw(shadow_layer)
        sx1 = x1 + shadow_offset[0]
        sy1 = y1 + shadow_offset[1]
        sx2 = x2 + shadow_offset[0]
        sy2 = y2 + shadow_offset[1]
        sd.rounded_rectangle(
            [(sx1, sy1), (sx2, sy2)],
            radius=corner_radius,
            fill=(0, 0, 0, shadow_opacity),
        )
        shadow_layer = shadow_layer.filter(ImageFilter.GaussianBlur(shadow_blur))
        result = Image.alpha_composite(result, shadow_layer)

    # --- 2. Blurred background region ---
    cropped = bg.crop(card_region)
    blurred = cropped.filter(ImageFilter.GaussianBlur(blur_radius))

    # --- 3. Semi-transparent tint overlay ---
    tint = Image.new("RGBA", (card_w, card_h), (*tint_color, tint_opacity))
    blurred = Image.alpha_composite(blurred, tint)

    # --- 4. Noise texture (subtle grain for acrylic feel) ---
    if noise_amount > 0:
        noise = Image.effect_noise((card_w, card_h), 25).convert("L")
        noise_rgba = Image.new("RGBA", (card_w, card_h), (0, 0, 0, 0))
        noise_layer = Image.merge(
            "RGBA",
            (noise, noise, noise, noise.point(lambda p: int(p * noise_amount))),
        )
        blurred = Image.alpha_composite(blurred, noise_layer)

    # --- 5. Rounded corner mask ---
    mask = _rounded_mask((card_w, card_h), corner_radius)
    card_layer = Image.new("RGBA", bg.size, (0, 0, 0, 0))
    blurred.putalpha(mask)
    card_layer.paste(blurred, (x1, y1))
    result = Image.alpha_composite(result, card_layer)

    # --- 6. Border ---
    if border_width > 0 and border_opacity > 0:
        border_layer = Image.new("RGBA", bg.size, (0, 0, 0, 0))
        bd = ImageDraw.Draw(border_layer)
        bd.rounded_rectangle(
            [(x1, y1), (x2, y2)],
            radius=corner_radius,
            outline=(*border_color, border_opacity),
            width=border_width,
        )
        result = Image.alpha_composite(result, border_layer)

    return result


GLASS_ASPECT_RATIOS = {
    "1:1": (1, 1),
    "3:4": (3, 4),
    "4:5": (4, 5),
    "16:9": (16, 9),
    "9:16": (9, 16),
    "자유 비율": None,
}


def center_card_region(
    image_size: Tuple[int, int],
    card_width_ratio: float = 0.82,
    card_height_ratio: float = 0.55,
    vertical_offset: float = 0.05,
    aspect_ratio: Optional[Tuple[int, int]] = None,
) -> Tuple[int, int, int, int]:
    """
    Calculate a centered card region given image dimensions.

    Args:
        image_size: (width, height) of the image.
        card_width_ratio: Card width as a fraction of image width.
        card_height_ratio: Card height as a fraction of image height.
        vertical_offset: Shift the card down (positive) as a fraction of height.
        aspect_ratio: (w, h) tuple to enforce card aspect ratio.
                      When set, card_width_ratio controls size while
                      card_height_ratio is derived from the ratio.

    Returns:
        (x1, y1, x2, y2) tuple.
    """
    img_w, img_h = image_size

    if aspect_ratio is not None:
        ar_w, ar_h = aspect_ratio
        card_w = int(img_w * card_width_ratio)
        card_h = int(card_w * ar_h / ar_w)

        if card_h > int(img_h * 0.92):
            card_h = int(img_h * 0.92)
            card_w = int(card_h * ar_w / ar_h)
    else:
        card_w = int(img_w * card_width_ratio)
        card_h = int(img_h * card_height_ratio)

    x1 = (img_w - card_w) // 2
    y1 = (img_h - card_h) // 2 + int(img_h * vertical_offset)

    y1 = max(0, min(y1, img_h - card_h))

    return (x1, y1, x1 + card_w, y1 + card_h)
