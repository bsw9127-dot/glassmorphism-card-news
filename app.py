from __future__ import annotations

import io
from typing import Optional

import streamlit as st
from PIL import Image

from glass_effect import GLASS_ASPECT_RATIOS, center_card_region, create_glass_card
from image_search import crop_to_card, download_image, search_images
from text_renderer import available_fonts, load_font, render_text_on_card

CARD_SIZES = {
    "Instagram 정방형 (1080×1080)": (1080, 1080),
    "Instagram 세로 (1080×1350)": (1080, 1350),
    "소홍서 3:4 (1080×1440)": (1080, 1440),
    "YouTube 썸네일 (1280×720)": (1280, 720),
}

DEFAULT_TINT_PRESETS = {
    "White Glass": {
        "tint_color": (255, 255, 255),
        "tint_opacity": 40,
        "border_opacity": 60,
    },
    "Dark Glass": {"tint_color": (0, 0, 0), "tint_opacity": 60, "border_opacity": 40},
    "Blue Glass": {
        "tint_color": (30, 60, 150),
        "tint_opacity": 50,
        "border_opacity": 50,
    },
    "Warm Glass": {
        "tint_color": (180, 100, 50),
        "tint_opacity": 45,
        "border_opacity": 50,
    },
}


def _image_to_bytes(img: Image.Image, fmt: str = "PNG") -> bytes:
    buf = io.BytesIO()
    img.convert("RGB").save(buf, format=fmt, quality=95)
    return buf.getvalue()


def _hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def _generate_card(
    background: Image.Image,
    card_size: tuple[int, int],
    title: str,
    body: str,
    cta: str,
    preset_name: str,
    blur_radius: int,
    corner_radius: int,
    card_width_ratio: float,
    glass_aspect_ratio: Optional[tuple[int, int]],
    title_color: tuple[int, int, int],
    body_color: tuple[int, int, int],
    cta_color: tuple[int, int, int],
    title_size: int,
    body_size: int,
    title_font_family: str,
    title_font_weight: str,
    body_font_family: str,
    body_font_weight: str,
    text_shadow: bool,
    text_shadow_offset: tuple[int, int],
    text_shadow_color: tuple[int, int, int, int],
) -> Image.Image:
    bg = crop_to_card(background, card_size)
    preset = DEFAULT_TINT_PRESETS[preset_name]

    card_region = center_card_region(
        card_size,
        card_width_ratio=card_width_ratio,
        aspect_ratio=glass_aspect_ratio,
        vertical_offset=0.0,
    )

    glass_img = create_glass_card(
        bg,
        card_region,
        blur_radius=blur_radius,
        tint_color=preset["tint_color"],
        tint_opacity=preset["tint_opacity"],
        border_opacity=preset["border_opacity"],
        corner_radius=corner_radius,
    )

    return render_text_on_card(
        glass_img,
        card_region,
        title=title,
        body=body,
        cta=cta,
        title_color=title_color,
        body_color=body_color,
        cta_color=cta_color,
        title_size=title_size,
        body_size=body_size,
        title_font_family=title_font_family,
        title_font_weight=title_font_weight,
        body_font_family=body_font_family,
        body_font_weight=body_font_weight,
        text_shadow=text_shadow,
        text_shadow_offset=text_shadow_offset,
        text_shadow_color=text_shadow_color,
    )


def main() -> None:
    st.set_page_config(
        page_title="Glassmorphism Card News Generator",
        page_icon="✨",
        layout="wide",
    )

    st.title("✨ 글래스모피즘 카드뉴스 생성기")

    col_input, col_preview = st.columns([1, 1], gap="large")

    with col_input:
        st.subheader("📝 콘텐츠 입력")
        st.caption("이모지 사용 가능 · `\\n` 입력 시 줄바꿈 · 본문은 Enter로 직접 개행")

        title = st.text_input(
            "제목", placeholder="예: 운전 중 스마트폰,\\n아직도 만지세요?"
        )
        body = st.text_area(
            "본문",
            placeholder="카드에 들어갈 본문 내용을 입력하세요\nEnter로 줄바꿈됩니다",
            height=120,
        )
        cta = st.text_input("CTA (Call-to-Action)", placeholder="예: 📲 다운로드 →")

        st.divider()
        st.subheader("🖼️ 배경 이미지")

        bg_source = st.radio(
            "배경 이미지 소스",
            ["Pexels 검색", "직접 업로드"],
            horizontal=True,
        )

        background_image: Optional[Image.Image] = None

        if bg_source == "Pexels 검색":
            pexels_key = st.text_input(
                "Pexels API Key",
                value="Fxi2P4TK4REvnbjCgs5JL1sQrvCmnKXUOs1eL8vriZSh8mlSeKGzDZ8R",
                type="password",
                help="https://www.pexels.com/api/ 에서 무료 발급",
            )
            search_query = st.text_input(
                "검색 키워드", placeholder="예: sunset city, nature abstract"
            )

            if pexels_key and search_query:
                if st.button("🔍 이미지 검색", use_container_width=True):
                    with st.spinner("Pexels에서 이미지 검색 중..."):
                        try:
                            photos = search_images(search_query, pexels_key, per_page=6)
                            st.session_state["pexels_photos"] = photos
                        except Exception as e:
                            st.error(f"검색 실패: {e}")

                if (
                    "pexels_photos" in st.session_state
                    and st.session_state["pexels_photos"]
                ):
                    photos = st.session_state["pexels_photos"]
                    cols = st.columns(3)
                    for i, photo in enumerate(photos):
                        with cols[i % 3]:
                            st.image(photo["src"]["medium"], use_container_width=True)
                            st.caption(f"📷 {photo['photographer']}")
                            if st.button(f"선택", key=f"select_{photo['id']}"):
                                with st.spinner("다운로드 중..."):
                                    img = download_image(photo, quality="large2x")
                                    st.session_state["selected_bg"] = img
                                    st.rerun()

                if "selected_bg" in st.session_state:
                    background_image = st.session_state["selected_bg"]
                    st.success("✅ 배경 이미지 선택됨")
        else:
            uploaded = st.file_uploader(
                "이미지 업로드", type=["jpg", "jpeg", "png", "webp"]
            )
            if uploaded:
                background_image = Image.open(uploaded).convert("RGB")
                st.session_state["selected_bg"] = background_image

        st.divider()
        st.subheader("⚙️ 스타일 설정")

        size_label = st.selectbox("카드 사이즈", list(CARD_SIZES.keys()))
        card_size = CARD_SIZES[size_label]

        preset_name = st.selectbox("글래스 스타일", list(DEFAULT_TINT_PRESETS.keys()))

        font_catalog = available_fonts()
        font_families = list(font_catalog.keys())

        st.markdown("**제목 폰트**")
        tc1, tc2 = st.columns(2)
        with tc1:
            title_font_family = st.selectbox(
                "패밀리", font_families, index=0, key="title_ff"
            )
        with tc2:
            title_font_weight = st.selectbox(
                "두께",
                font_catalog[title_font_family],
                index=min(
                    len(font_catalog[title_font_family]) - 1,
                    font_catalog[title_font_family].index("Bold")
                    if "Bold" in font_catalog[title_font_family]
                    else 0,
                ),
                key="title_fw",
            )

        st.markdown("**본문 폰트**")
        bc1, bc2 = st.columns(2)
        with bc1:
            body_font_family = st.selectbox(
                "패밀리", font_families, index=0, key="body_ff"
            )
        with bc2:
            body_font_weight = st.selectbox(
                "두께",
                font_catalog[body_font_family],
                index=font_catalog[body_font_family].index("Regular")
                if "Regular" in font_catalog[body_font_family]
                else 0,
                key="body_fw",
            )

        with st.expander("고급 설정"):
            glass_ratio_label = st.selectbox(
                "글래스 비율",
                list(GLASS_ASPECT_RATIOS.keys()),
                index=0,
            )
            glass_aspect_ratio = GLASS_ASPECT_RATIOS[glass_ratio_label]

            card_width_ratio = st.slider(
                "글래스 크기 (너비 비율)", 0.40, 0.95, 0.82, step=0.02
            )
            blur_radius = st.slider("블러 강도", 4, 40, 16)
            corner_radius = st.slider("모서리 둥글기", 0, 60, 24)
            title_size = st.slider("제목 크기", 24, 80, 52)
            body_size = st.slider("본문 크기", 16, 48, 28)

            title_color_hex = st.color_picker("제목 색상", "#FFFFFF")
            body_color_hex = st.color_picker("본문 색상", "#F0F0F0")
            cta_color_hex = st.color_picker("CTA 색상", "#FFDC64")

            st.markdown("---")
            text_shadow = st.toggle("텍스트 그림자", value=False)
            if text_shadow:
                shadow_offset = st.slider("그림자 거리", 1, 8, 2)
                shadow_opacity = st.slider("그림자 투명도", 10, 255, 80)
                shadow_color_hex = st.color_picker("그림자 색상", "#000000")
                sc = _hex_to_rgb(shadow_color_hex)
                text_shadow_offset = (shadow_offset, shadow_offset)
                text_shadow_color = (*sc, shadow_opacity)
            else:
                text_shadow_offset = (2, 2)
                text_shadow_color = (0, 0, 0, 80)

    with col_preview:
        st.subheader("👁️ 미리보기")

        if background_image is None and "selected_bg" in st.session_state:
            background_image = st.session_state["selected_bg"]

        can_generate = background_image is not None and (title.strip() or body.strip())

        if can_generate:
            if st.button("🎨 카드뉴스 생성", use_container_width=True, type="primary"):
                rendered_title = title.replace("\\n", "\n")
                rendered_cta = cta.replace("\\n", "\n")
                with st.spinner("글래스모피즘 카드 생성 중..."):
                    result = _generate_card(
                        background=background_image,
                        card_size=card_size,
                        title=rendered_title,
                        body=body,
                        cta=rendered_cta,
                        preset_name=preset_name,
                        blur_radius=blur_radius,
                        corner_radius=corner_radius,
                        card_width_ratio=card_width_ratio,
                        glass_aspect_ratio=glass_aspect_ratio,
                        title_color=_hex_to_rgb(title_color_hex),
                        body_color=_hex_to_rgb(body_color_hex),
                        cta_color=_hex_to_rgb(cta_color_hex),
                        title_size=title_size,
                        body_size=body_size,
                        title_font_family=title_font_family,
                        title_font_weight=title_font_weight,
                        body_font_family=body_font_family,
                        body_font_weight=body_font_weight,
                        text_shadow=text_shadow,
                        text_shadow_offset=text_shadow_offset,
                        text_shadow_color=text_shadow_color,
                    )
                    st.session_state["result_image"] = result

            if "result_image" in st.session_state:
                result = st.session_state["result_image"]
                st.image(result, use_container_width=True)

                png_bytes = _image_to_bytes(result, "PNG")
                jpg_bytes = _image_to_bytes(result, "JPEG")

                dl_col1, dl_col2 = st.columns(2)
                with dl_col1:
                    st.download_button(
                        "📥 PNG 다운로드",
                        data=png_bytes,
                        file_name="card_news.png",
                        mime="image/png",
                        use_container_width=True,
                    )
                with dl_col2:
                    st.download_button(
                        "📥 JPG 다운로드",
                        data=jpg_bytes,
                        file_name="card_news.jpg",
                        mime="image/jpeg",
                        use_container_width=True,
                    )

                st.caption(f"📐 {result.size[0]}×{result.size[1]}px")
        else:
            st.info(
                "👈 왼쪽에서 배경 이미지를 선택하고 텍스트를 입력하면 카드뉴스를 생성할 수 있습니다."
            )

            placeholder = Image.new("RGB", card_size, (40, 40, 50))
            card_region = center_card_region(card_size, aspect_ratio=(1, 1))
            preview = create_glass_card(
                placeholder,
                card_region,
                tint_color=(255, 255, 255),
                tint_opacity=20,
                blur_radius=8,
            )
            preview = render_text_on_card(
                preview,
                card_region,
                title="제목을 입력하세요",
                body="본문 내용이 여기에 표시됩니다.\n줄바꿈도 지원됩니다.",
                cta="CTA 문구 →",
            )
            st.image(preview, use_container_width=True, caption="미리보기 예시")


if __name__ == "__main__":
    main()
