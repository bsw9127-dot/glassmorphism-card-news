from pathlib import Path

from PIL import Image

from glass_effect import GLASS_ASPECT_RATIOS, center_card_region, create_glass_card
from image_search import crop_to_card, download_image, search_images
from text_renderer import FontResolver, render_text_on_card

PEXELS_KEY = "Fxi2P4TK4REvnbjCgs5JL1sQrvCmnKXUOs1eL8vriZSh8mlSeKGzDZ8R"
OUTPUT_DIR = Path(__file__).parent / "output"
CARD_SIZE = (1080, 1080)

POSTS = [
    {
        "name": "post1_safety",
        "bg_query": "driving car night road dark",
        "glass_preset": {
            "tint_color": (0, 0, 0),
            "tint_opacity": 70,
            "border_opacity": 50,
        },
        "cards": [
            {
                "title": "운전 중 스마트폰,\n아직도 만지세요?",
                "body": "한 눈 파는 3초,\n사고가 나는 건 1초면 충분합니다.",
                "cta": "",
                "title_color": (255, 255, 255),
                "cta_color": (255, 220, 100),
            },
            {
                "title": "이제 손 대신\n목소리가 해결합니다",
                "body": '일정 등록, 장소 검색, 전화 연결,\n주차장 찾기까지.\n"내일 3시 미팅 잡아줘" 한마디면 끝.',
                "cta": "",
                "title_color": (255, 255, 255),
                "cta_color": (100, 200, 255),
            },
            {
                "title": "운전이음",
                "body": "나만의 핸즈프리 AI 비서.\n더 안전하게, 더 생산적으로.",
                "cta": "앱스토어에서 다운로드 →",
                "title_color": (255, 255, 255),
                "cta_color": (255, 220, 100),
            },
        ],
    },
    {
        "name": "post2_salesperson",
        "bg_query": "business person car steering wheel",
        "glass_preset": {
            "tint_color": (255, 255, 255),
            "tint_opacity": 45,
            "border_opacity": 60,
        },
        "cards": [
            {
                "title": "하루 3시간 운전하는\n영업사원의 비밀무기",
                "body": "거래처 미팅 끝나고 차 타면\n바로 다음 일정을 말합니다.\n폰 꺼낼 필요 없이 캘린더에 딱.",
                "cta": "",
                "title_color": (30, 30, 30),
                "body_color": (60, 60, 60),
                "cta_color": (47, 107, 255),
            },
            {
                "title": '"신촌역 근처\n한식집 찾아줘"',
                "body": "영업 여부, 마감 시간까지 알려주고\n바로 전화 연결도 가능.\n운전 중에도 손 하나 안 대고.",
                "cta": "",
                "title_color": (30, 30, 30),
                "body_color": (60, 60, 60),
                "cta_color": (47, 107, 255),
            },
            {
                "title": "목소리 하나로\n일정 · 검색 · 전화 · 주차",
                "body": "삼성전자, EY한영, HD현대중공업\n현직자들이 먼저 선택한 앱.",
                "cta": "운전이음 시작하기 →",
                "title_color": (30, 30, 30),
                "body_color": (60, 60, 60),
                "cta_color": (47, 107, 255),
            },
        ],
    },
    {
        "name": "post3_features",
        "bg_query": "abstract gradient blue purple technology",
        "glass_preset": {
            "tint_color": (255, 255, 255),
            "tint_opacity": 35,
            "border_opacity": 55,
        },
        "cards": [
            {
                "title": "일정 관리",
                "body": '"내일 3시 미팅 잡아줘"\n한마디면 캘린더 등록 완료.\n수정, 삭제, 조회, 메모까지\n손 안 대고 전부 해결.',
                "cta": "01 / 03",
                "title_color": (30, 30, 50),
                "body_color": (50, 50, 70),
                "cta_color": (120, 80, 220),
            },
            {
                "title": "장소 검색 · 전화",
                "body": '"강남역 근처 이탈리안 찾아줘"\n영업 여부, 마감 시간 확인 후\n바로 전화 연결까지.',
                "cta": "02 / 03",
                "title_color": (30, 30, 50),
                "body_color": (50, 50, 70),
                "cta_color": (120, 80, 220),
            },
            {
                "title": "주차장 찾기",
                "body": '"다음 미팅 장소 근처 주차장"\n공공데이터 기반으로\n주차 가능 여부와 거리를\n실시간 안내.',
                "cta": "03 / 03  |  운전이음 다운로드 →",
                "title_color": (30, 30, 50),
                "body_color": (50, 50, 70),
                "cta_color": (120, 80, 220),
            },
        ],
    },
]


def generate_all() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    fonts = FontResolver(font_name="Pretendard")

    for post in POSTS:
        print(f"\n{'=' * 50}")
        print(f"Generating: {post['name']}")

        print(f'  Searching Pexels: "{post["bg_query"]}"...')
        photos = search_images(post["bg_query"], PEXELS_KEY, per_page=3)
        if not photos:
            print("  ❌ No images found, skipping")
            continue

        print(f"  Downloading background...")
        bg_original = download_image(photos[0], quality="large")
        bg = crop_to_card(bg_original, CARD_SIZE)

        preset = post["glass_preset"]
        aspect_ratio = (1, 1)

        for i, card_data in enumerate(post["cards"], 1):
            card_region = center_card_region(
                CARD_SIZE,
                card_width_ratio=0.84,
                aspect_ratio=aspect_ratio,
                vertical_offset=0.0,
            )

            glass_img = create_glass_card(
                bg,
                card_region,
                blur_radius=18,
                tint_color=preset["tint_color"],
                tint_opacity=preset["tint_opacity"],
                border_opacity=preset["border_opacity"],
                corner_radius=28,
            )

            result = render_text_on_card(
                glass_img,
                card_region,
                title=card_data["title"],
                body=card_data["body"],
                cta=card_data["cta"],
                title_color=card_data["title_color"],
                body_color=card_data.get("body_color", (240, 240, 240)),
                cta_color=card_data["cta_color"],
                title_size=54,
                body_size=30,
                padding=52,
                fonts=fonts,
            )

            filename = f"{post['name']}_card{i}.png"
            out_path = OUTPUT_DIR / filename
            result.convert("RGB").save(str(out_path), quality=95)
            print(f"  ✅ Card {i}: {out_path}")

    print(f"\n🎉 Done! All cards saved to {OUTPUT_DIR}")


if __name__ == "__main__":
    generate_all()
