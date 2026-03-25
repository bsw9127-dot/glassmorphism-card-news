"""
Pexels API image search and download module.

Searches for background images by keyword and returns PIL Images
ready for card news processing.
"""

from __future__ import annotations

import io
from typing import List, Optional, Tuple

import httpx
from PIL import Image


PEXELS_API_URL = "https://api.pexels.com/v1/search"


def search_images(
    query: str,
    api_key: str,
    *,
    per_page: int = 6,
    orientation: str = "landscape",
    size: str = "large",
) -> List[dict]:
    """
    Search Pexels for images matching a query.

    Args:
        query: Search keyword (e.g. "sunset cityscape").
        api_key: Pexels API key.
        per_page: Number of results (max 80).
        orientation: "landscape", "portrait", or "square".
        size: "large", "medium", or "small".

    Returns:
        List of photo dicts with keys: id, url, photographer, src.
    """
    headers = {"Authorization": api_key}
    params = {
        "query": query,
        "per_page": per_page,
        "orientation": orientation,
        "size": size,
    }

    with httpx.Client(timeout=15.0) as client:
        resp = client.get(PEXELS_API_URL, headers=headers, params=params)
        resp.raise_for_status()
        data = resp.json()

    photos = []
    for photo in data.get("photos", []):
        photos.append(
            {
                "id": photo["id"],
                "url": photo["url"],
                "photographer": photo["photographer"],
                "src": photo["src"],  # contains original, large2x, large, medium, etc.
                "alt": photo.get("alt", ""),
            }
        )
    return photos


def download_image(
    photo: dict,
    *,
    quality: str = "large2x",
) -> Image.Image:
    """
    Download a Pexels photo and return as PIL Image.

    Args:
        photo: Photo dict from search_images().
        quality: One of "original", "large2x", "large", "medium", "small".

    Returns:
        PIL Image in RGB mode.
    """
    url = photo["src"].get(quality) or photo["src"].get("large")
    with httpx.Client(timeout=30.0, follow_redirects=True) as client:
        resp = client.get(url)
        resp.raise_for_status()

    img = Image.open(io.BytesIO(resp.content))
    return img.convert("RGB")


def crop_to_card(
    image: Image.Image,
    target_size: Tuple[int, int] = (1080, 1080),
) -> Image.Image:
    """
    Center-crop an image to the target aspect ratio, then resize.

    Args:
        image: Source PIL Image.
        target_size: (width, height) of the output.

    Returns:
        Cropped and resized PIL Image.
    """
    src_w, src_h = image.size
    target_w, target_h = target_size
    target_ratio = target_w / target_h
    src_ratio = src_w / src_h

    if src_ratio > target_ratio:
        # Source is wider — crop sides
        new_w = int(src_h * target_ratio)
        left = (src_w - new_w) // 2
        box = (left, 0, left + new_w, src_h)
    else:
        # Source is taller — crop top/bottom
        new_h = int(src_w / target_ratio)
        top = (src_h - new_h) // 2
        box = (0, top, src_w, top + new_h)

    cropped = image.crop(box)
    return cropped.resize(target_size, Image.Resampling.LANCZOS)
