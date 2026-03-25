from __future__ import annotations

from pathlib import Path
from typing import List, Optional, Tuple

from PIL import Image, ImageDraw, ImageFont
from pilmoji import Pilmoji

_FONTS_DIR = Path(__file__).parent / "fonts"

FONT_CATALOG: dict[str, dict[str, Path]] = {}


def _register(display_name: str, filename: str, weight: str) -> None:
    path = _FONTS_DIR / filename
    if not path.exists():
        return
    FONT_CATALOG.setdefault(display_name, {})[weight] = path


def _init_catalog() -> None:
    _weight_map = {
        "Pretendard": [
            ("Thin", "Pretendard-Thin.otf"),
            ("ExtraLight", "Pretendard-ExtraLight.otf"),
            ("Light", "Pretendard-Light.otf"),
            ("Regular", "Pretendard-Regular.otf"),
            ("Medium", "Pretendard-Medium.otf"),
            ("SemiBold", "Pretendard-SemiBold.otf"),
            ("Bold", "Pretendard-Bold.otf"),
            ("ExtraBold", "Pretendard-ExtraBold.otf"),
            ("Black", "Pretendard-Black.otf"),
        ],
        "Noto Sans KR": [
            ("Light", "NotoSansKR-Light.otf"),
            ("Regular", "NotoSansKR-Regular.otf"),
            ("Medium", "NotoSansKR-Medium.otf"),
            ("Bold", "NotoSansKR-Bold.otf"),
        ],
        "Noto Serif KR": [
            ("Light", "NotoSerifKR-Light.otf"),
            ("Regular", "NotoSerifKR-Regular.otf"),
            ("Bold", "NotoSerifKR-Bold.otf"),
        ],
        "Nanum Gothic": [
            ("Regular", "NanumGothic-Regular.ttf"),
            ("Bold", "NanumGothic-Bold.ttf"),
        ],
        "Nanum Myeongjo": [
            ("Regular", "NanumMyeongjo-Regular.ttf"),
            ("Bold", "NanumMyeongjo-Bold.ttf"),
        ],
        "Spoqa Han Sans Neo": [
            ("Regular", "SpoqaHanSansNeo-Regular.otf"),
            ("Medium", "SpoqaHanSansNeo-Medium.otf"),
            ("Bold", "SpoqaHanSansNeo-Bold.otf"),
        ],
        "IBM Plex Sans KR": [
            ("Light", "IBMPlexSansKR-Light.ttf"),
            ("Regular", "IBMPlexSansKR-Regular.ttf"),
            ("Bold", "IBMPlexSansKR-Bold.ttf"),
        ],
        "Cafe24 Ssurround": [
            ("Bold", "Cafe24Ssurround.ttf"),
        ],
        "Cafe24 Ssurround Air": [
            ("Light", "Cafe24SsurroundAir.ttf"),
        ],
        "RIDI Batang": [
            ("Regular", "RIDIBatang.otf"),
        ],
        "Black Han Sans": [
            ("Regular", "BlackHanSans-Regular.ttf"),
        ],
        "Do Hyeon": [
            ("Regular", "DoHyeon-Regular.ttf"),
        ],
        "Gaegu": [
            ("Regular", "Gaegu-Regular.ttf"),
            ("Bold", "Gaegu-Bold.ttf"),
        ],
        "Nanum Pen": [
            ("Regular", "NanumPenScript-Regular.ttf"),
        ],
    }

    for family, weights in _weight_map.items():
        for weight, filename in weights:
            _register(family, filename, weight)


_init_catalog()

DEFAULT_FONT = "Pretendard"
DEFAULT_TITLE_WEIGHT = "Bold"
DEFAULT_BODY_WEIGHT = "Regular"


def available_fonts() -> dict[str, List[str]]:
    return {
        name: sorted(weights.keys(), key=_weight_sort_key)
        for name, weights in FONT_CATALOG.items()
        if weights
    }


def _weight_sort_key(w: str) -> int:
    order = [
        "Thin",
        "ExtraLight",
        "Light",
        "Regular",
        "Medium",
        "SemiBold",
        "Bold",
        "ExtraBold",
        "Black",
    ]
    return order.index(w) if w in order else 99


def load_font(family: str, weight: str, size: int) -> ImageFont.FreeTypeFont:
    entry = FONT_CATALOG.get(family, {})
    path = entry.get(weight)
    if path and path.exists():
        try:
            return ImageFont.truetype(str(path), size)
        except Exception:
            pass
    return ImageFont.load_default(size=size)


def wrap_text(
    draw: ImageDraw.ImageDraw,
    text: str,
    font: ImageFont.FreeTypeFont,
    max_width: int,
) -> List[str]:
    """Wrap text to fit within max_width pixels."""
    lines: List[str] = []
    for paragraph in text.split("\n"):
        if not paragraph.strip():
            lines.append("")
            continue

        current_line = ""
        for char in paragraph:
            test = current_line + char
            if draw.textlength(test, font=font) <= max_width:
                current_line = test
            else:
                if current_line:
                    lines.append(current_line)
                current_line = char
        if current_line:
            lines.append(current_line)
    return lines


class FontResolver:
    def __init__(
        self,
        font_name: str = DEFAULT_FONT,
        custom_font_path: Optional[str] = None,
    ) -> None:
        self._custom = custom_font_path
        self._font_name = font_name

    def get(self, *, size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
        if self._custom and Path(self._custom).exists():
            try:
                return ImageFont.truetype(self._custom, size)
            except Exception:
                pass
        weight = "Bold" if bold else "Regular"
        return load_font(self._font_name, weight, size)

    @property
    def available(self) -> bool:
        return self._font_name in FONT_CATALOG or (
            self._custom is not None and Path(self._custom).exists()
        )


def render_text_on_card(
    image: Image.Image,
    card_region: Tuple[int, int, int, int],
    *,
    title: str = "",
    body: str = "",
    cta: str = "",
    title_color: Tuple[int, int, int] = (255, 255, 255),
    body_color: Tuple[int, int, int] = (240, 240, 240),
    cta_color: Tuple[int, int, int] = (255, 220, 100),
    title_size: int = 52,
    body_size: int = 28,
    cta_size: int = 26,
    padding: int = 48,
    line_spacing: float = 1.5,
    text_shadow: bool = False,
    text_shadow_offset: Tuple[int, int] = (2, 2),
    text_shadow_color: Tuple[int, int, int, int] = (0, 0, 0, 80),
    title_font_family: str = DEFAULT_FONT,
    title_font_weight: str = DEFAULT_TITLE_WEIGHT,
    body_font_family: str = DEFAULT_FONT,
    body_font_weight: str = DEFAULT_BODY_WEIGHT,
    fonts: Optional[FontResolver] = None,
) -> Image.Image:
    result = image.copy()
    draw = ImageDraw.Draw(result)

    x1, y1, x2, y2 = card_region
    content_x = x1 + padding
    content_max_w = (x2 - x1) - padding * 2
    cursor_y = y1 + padding

    with Pilmoji(result) as pmoji:
        # --- Title ---
        if title.strip():
            title_font = load_font(title_font_family, title_font_weight, title_size)
            title_lines = wrap_text(draw, title, title_font, content_max_w)
            title_line_h = int(title_size * line_spacing)

            for line in title_lines[:3]:
                if text_shadow:
                    sx, sy = text_shadow_offset
                    pmoji.text(
                        (content_x + sx, cursor_y + sy),
                        line,
                        font=title_font,
                        fill=text_shadow_color,
                    )
                pmoji.text(
                    (content_x, cursor_y),
                    line,
                    font=title_font,
                    fill=(*title_color, 255),
                )
                cursor_y += title_line_h

            cursor_y += int(title_size * 0.4)

        # --- Divider line ---
        if title.strip() and body.strip():
            divider_y = cursor_y
            draw.line(
                [
                    (content_x, divider_y),
                    (content_x + min(120, content_max_w // 3), divider_y),
                ],
                fill=(*title_color, 80),
                width=2,
            )
            cursor_y += int(body_size * 0.8)

        # --- Body ---
        if body.strip():
            body_font = load_font(body_font_family, body_font_weight, body_size)
            body_lines = wrap_text(draw, body, body_font, content_max_w)
            body_line_h = int(body_size * line_spacing)

            card_bottom = y2 - padding
            if cta.strip():
                card_bottom -= int(cta_size * 2.5)

            for line in body_lines:
                if cursor_y + body_line_h > card_bottom:
                    pmoji.text(
                        (content_x, cursor_y),
                        "...",
                        font=body_font,
                        fill=(*body_color, 200),
                    )
                    cursor_y += body_line_h
                    break
                if text_shadow:
                    sx, sy = text_shadow_offset
                    pmoji.text(
                        (content_x + sx, cursor_y + sy),
                        line,
                        font=body_font,
                        fill=text_shadow_color,
                    )
                pmoji.text(
                    (content_x, cursor_y),
                    line,
                    font=body_font,
                    fill=(*body_color, 255),
                )
                cursor_y += body_line_h

    # --- CTA ---
    if cta.strip():
        cta_font = load_font(title_font_family, title_font_weight, cta_size)
        cta_y = y2 - padding - int(cta_size * 1.4)
        cta_w = draw.textlength(cta, font=cta_font) + 32
        pill_x1 = content_x
        pill_y1 = cta_y - 6
        pill_x2 = content_x + cta_w
        pill_y2 = cta_y + int(cta_size * 1.2) + 6

        pill_layer = Image.new("RGBA", result.size, (0, 0, 0, 0))
        pd = ImageDraw.Draw(pill_layer)
        pd.rounded_rectangle(
            [(pill_x1, pill_y1), (pill_x2, pill_y2)],
            radius=int((pill_y2 - pill_y1) / 2),
            fill=(255, 255, 255, 30),
        )
        result = Image.alpha_composite(result, pill_layer)

        with Pilmoji(result) as pmoji_cta:
            pmoji_cta.text(
                (content_x + 16, cta_y),
                cta,
                font=cta_font,
                fill=(*cta_color, 255),
            )

    return result
