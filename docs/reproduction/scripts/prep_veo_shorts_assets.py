"""
Generate all 1:1-based Overlays, Slide Cards, and Master Timeline Config JSON
for Shorts S02 ~ S08 (both 9:16 [1:1 window] and pure 1:1 SNS formats).
"""
import json
import pathlib
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(r"C:\Users\고보민\.gemini\antigravity\scratch\suneung-reading-web")
OUT_DIR = ROOT / "work" / "veo_batch"
OV_DIR = OUT_DIR / "ov"
OV_DIR.mkdir(parents=True, exist_ok=True)
FONT_BD = r"C:\Windows\Fonts\malgunbd.ttf"

SHORTS_CFG = [
    {
        "id": "S02_ep02_comic_duck",
        "pid": "p011_logic_husserl",
        "start": 50.0,
        "dur": 46.0,
        "badge": "고등학생·예비고3 EBS 수능특강 1분 뽀개기",
        "badge_bg": [255, 36, 66, 255],
        "badge_fg": [255, 255, 255, 255],
        "title1": "오류 = 오리고기 + 우유?!",
        "title2": "한자 2글자로 끝내는 수능 논리학",
        "ep_tag": "듀공북스 미니미니  ·  2화 형식 논리학과 후설",
        "card_badge": "수능특강 핵심 한자 어휘 · 오류(誤謬)",
        "card_h1": "먹는 '오리+우유'가 아니라 '그릇될 오·그르칠 류'!",
        "card_b1": "핵심 포인트: 겉보기엔 그럴듯하지만",
        "card_b2": "추론 과정에 숨은 '논리적 결함'을 뜻한다!",
        "beats": [
            {"end": 8.45,  "type": "veo", "src": "work/veo_batch/s02_b009_60fps.mp4", "x0": 120, "x1": 280, "rate": 0.94},
            {"end": 14.09, "type": "veo", "src": "work/veo_batch/s02_b010_60fps.mp4", "x0": 380, "x1": 160, "rate": 1.00},
            {"end": 24.92, "type": "slide", "src": "media/webtoon/p011_logic_husserl/slides/SL03.webp"},
            {"end": 38.35, "type": "veo", "src": "work/veo_batch/s02_b012_60fps.mp4", "x0": 140, "x1": 360, "rate": 0.72},
            {"end": 46.00, "type": "img",   "src": "media/webtoon/p011_logic_husserl/acting/b013.webp", "x0": 260, "x1": 260},
        ],
    },
    {
        "id": "S03_ep05_parent_line9",
        "pid": "p017_current_density",
        "start": 400.0,
        "dur": 48.0,
        "badge": "예비고3 수능 학부모가 자녀에게 추천!",
        "badge_bg": [255, 230, 0, 255],
        "badge_fg": [5, 7, 14, 255],
        "title1": "스마트폰 발열 = 9호선 지옥철?!",
        "title2": "이과·문과 다 막히는 '표피 효과' 1초 암기",
        "ep_tag": "듀공북스 미니미니  ·  5화 전류 밀도와 표피 효과",
        "card_badge": "수능특강 과학 지문 핵심 · 표피 효과(Skin Effect)",
        "card_h1": "고주파 전류는 도선 껍데기로만 몰려든다!",
        "card_b1": "핵심 포인트: 유효 단면적이 확 좁아지니까",
        "card_b2": "출근길 9호선 급행처럼 저항↑ 발열↑ 폭발!",
        "beats": [
            {"end": 12.98, "type": "slide", "src": "media/webtoon/p017_current_density/slides/SL12.webp"},
            {"end": 31.20, "type": "slide", "src": "media/webtoon/p017_current_density/slides/SL13.webp"},
            {"end": 41.44, "type": "veo",   "src": "work/veo_batch/s03_b054_60fps.mp4", "x0": 180, "x1": 340, "rate": 0.78},
            {"end": 48.00, "type": "slide", "src": "media/webtoon/p017_current_density/slides/SL14.webp"},
        ],
    },
    {
        "id": "S04_ep05_comic_jeonha",
        "pid": "p017_current_density",
        "start": 62.0,
        "dur": 46.0,
        "badge": "고등학생·예비고3 EBS 수능특강 1분 뽀개기",
        "badge_bg": [255, 36, 66, 255],
        "badge_fg": [255, 255, 255, 255],
        "title1": "전하(電荷)가 왕 부르는 '전하'?!",
        "title2": "사극 찍다 끝내는 수능 과학 '전류 밀도'",
        "ep_tag": "듀공북스 미니미니  ·  5화 전류 밀도와 표피 효과",
        "card_badge": "수능특강 과학 어휘 · 전하(電荷) & 도선(導線)",
        "card_h1": "번개(電) 짐(荷)을 멘 입자가 전기를 이끈다!",
        "card_b1": "핵심 포인트: 과학 지문도 한자 뜻만 알면",
        "card_b2": "전하·전류·도선 개념이 1초 만에 꿰어진다!",
        "beats": [
            {"end": 12.23, "type": "slide", "src": "media/webtoon/p017_current_density/slides/SL03.webp"},
            {"end": 24.77, "type": "veo",   "src": "work/veo_batch/s04_b011_60fps.mp4", "x0": 260, "x1": 140, "rate": 0.72},
            {"end": 35.17, "type": "veo",   "src": "work/veo_batch/s04_b012_60fps.mp4", "x0": 140, "x1": 360, "rate": 0.77},
            {"end": 46.00, "type": "slide", "src": "media/webtoon/p017_current_density/slides/SL04.webp"},
        ],
    },
    {
        "id": "S05_ep03_parent_tears",
        "pid": "p013_fiction_walton",
        "start": 728.0,
        "dur": 48.0,
        "badge": "예비고3 수능 학부모가 자녀에게 추천!",
        "badge_bg": [255, 230, 0, 255],
        "badge_fg": [5, 7, 14, 255],
        "title1": "가짜 인물 죽음에 왜 오열할까?",
        "title2": "예비고3 철학 지문 '허구의 역설' 1분 컷",
        "ep_tag": "듀공북스 미니미니  ·  3화 허구 이야기와 월턴",
        "card_badge": "수능특강 철학 핵심 · 허구의 역설 & 불신의 유예",
        "card_h1": "내 눈물이 '가짜 감정'이라는 철학자의 반격!",
        "card_b1": "핵심 포인트: 대출 상환 유예처럼 의심을 잠시 미루고",
        "card_b2": "스스로 기꺼이 속아 넘어가며 푹 빠져드는 것!",
        "beats": [
            {"end": 19.30, "type": "slide", "src": "media/webtoon/p013_fiction_walton/slides/SL08.webp"},
            {"end": 25.22, "type": "img",   "src": "media/webtoon/p013_fiction_walton/acting/b064.webp", "x0": 260, "x1": 260},
            {"end": 37.22, "type": "veo",   "src": "work/veo_batch/s05_b065_60fps.mp4", "x0": 140, "x1": 340, "rate": 0.72},
            {"end": 48.00, "type": "veo",   "src": "work/veo_batch/s05_b066_60fps.mp4", "x0": 340, "x1": 180, "rate": 0.75},
        ],
    },
    {
        "id": "S06_ep03_comic_tiger",
        "pid": "p013_fiction_walton",
        "start": 468.0,
        "dur": 48.0,
        "badge": "고등학생·예비고3 EBS 수능특강 1분 뽀개기",
        "badge_bg": [255, 36, 66, 255],
        "badge_fg": [255, 255, 255, 255],
        "title1": "호랑이 빤스 = 넷플릭스 중독?!",
        "title2": "수능특강 '믿는 체하기 놀이' 충격 비유",
        "ep_tag": "듀공북스 미니미니  ·  3화 허구 이야기와 월턴",
        "card_badge": "수능특강 철학 핵심 · 월턴의 믿는 체하기 놀이",
        "card_h1": "소설 속 문장이 '거짓말'이 아닌 진짜 이유!",
        "card_b1": "핵심 포인트: 텍스트 그 자체가 상상을 돕는 '소품'",
        "card_b2": "약속된 놀이 규칙 안에서 즐기는 허구 세계!",
        "beats": [
            {"end": 24.13, "type": "veo", "src": "work/veo_batch/s06_b038_60fps.mp4", "x0": 120, "x1": 380, "rate": 0.75},
            {"end": 37.93, "type": "veo", "src": "work/veo_batch/s06_b039_60fps.mp4", "x0": 380, "x1": 140, "rate": 0.72},
            {"end": 44.79, "type": "veo", "src": "work/veo_batch/s06_b040_60fps.mp4", "x0": 180, "x1": 320, "rate": 1.00},
            {"end": 48.00, "type": "img", "src": "media/webtoon/p013_fiction_walton/acting/b041.webp", "x0": 260, "x1": 260},
        ],
    },
    {
        "id": "S07_ep04_parent_welcome",
        "pid": "l001_theater",
        "start": 755.0,
        "dur": 47.0,
        "badge": "예비고3 수능 학부모가 자녀에게 추천!",
        "badge_bg": [255, 230, 0, 255],
        "badge_fg": [5, 7, 14, 255],
        "title1": "환영(幻影)이 마트 웰컴이라고?!",
        "title2": "넷플릭스 시대에도 연극이 안 망하는 비밀",
        "ep_tag": "듀공북스 미니미니  ·  4화 만남의 예술로서 연극",
        "card_badge": "수능특강 예술 지문 핵심 · 연극적 환영(幻影)",
        "card_h1": "웰컴(歡迎)이 아니라 헛보일 환·그림자 영(幻影)!",
        "card_b1": "핵심 포인트: 텅 빈 무대가 배우와 관객의 만남으로",
        "card_b2": "1초 만에 중세 유럽 성으로 둔갑하는 마법!",
        "beats": [
            {"end": 20.86, "type": "slide", "src": "media/webtoon/l001_theater/slides/SL11.webp"},
            {"end": 40.38, "type": "veo",   "src": "work/veo_batch/s07_b056_60fps.mp4", "x0": 140, "x1": 360, "rate": 0.72},
            {"end": 47.00, "type": "veo",   "src": "work/veo_batch/s07_b057_60fps.mp4", "x0": 260, "x1": 260, "rate": 1.00},
        ],
    },
    {
        "id": "S08_ep04_comic_hologram",
        "pid": "l001_theater",
        "start": 1502.0,
        "dur": 48.0,
        "badge": "고등학생·예비고3 EBS 수능특강 1분 뽀개기",
        "badge_bg": [255, 36, 66, 255],
        "badge_fg": [255, 255, 255, 255],
        "title1": "3D 홀로그램 불곰이 배우 대체?!",
        "title2": "AI가 인간 배우를 절대 못 이기는 이유",
        "ep_tag": "듀공북스 미니미니  ·  4화 만남의 예술로서 연극",
        "card_badge": "수능특강 엮어 읽기 핵심 · 현대 기술 vs 인간 배우",
        "card_h1": "압도적 3D 홀로그램도 '살아 있는 만남'은 못 만든다!",
        "card_b1": "핵심 포인트: 기술이 압도적 환영을 제시해도",
        "card_b2": "관객과 호흡하는 현장성이 연극의 본질!",
        "beats": [
            {"end": 9.49,  "type": "slide", "src": "media/webtoon/l001_theater/slides/SL20.webp"},
            {"end": 42.94, "type": "veo",   "src": "work/veo_batch/s08_b091_60fps.mp4", "x0": 140, "x1": 380, "rate": 0.75},
            {"end": 48.00, "type": "veo",   "src": "work/veo_batch/s08_b113_60fps.mp4", "x0": 260, "x1": 260, "rate": 1.00},
        ],
    },
]


def fit_font(draw, text, start_size, max_width, stroke_width=0):
    sz = start_size
    while sz >= 18:
        f = ImageFont.truetype(FONT_BD, sz)
        bb = draw.textbbox((0, 0), text, font=f, stroke_width=stroke_width)
        if (bb[2] - bb[0]) <= max_width:
            return f, bb[2] - bb[0], bb[3] - bb[1]
        sz -= 2
    f = ImageFont.truetype(FONT_BD, 18)
    bb = draw.textbbox((0, 0), text, font=f, stroke_width=stroke_width)
    return f, bb[2] - bb[0], bb[3] - bb[1]


def draw_centered(draw, text, y, start_size, max_width, fill, stroke_fill=(0, 0, 0, 255), stroke_width=0):
    f, tw, th = fit_font(draw, text, start_size, max_width, stroke_width)
    x = (1080 - tw) // 2
    draw.text((x, y), text, font=f, fill=fill, stroke_width=stroke_width, stroke_fill=stroke_fill)
    return th


def build_assets(cfg):
    sid = cfg["id"]
    # 1. Slide Card BG (1080x1080)
    sc = Image.new("RGB", (1080, 1080), (10, 15, 30))
    d = ImageDraw.Draw(sc)
    d.rectangle([0, 230, 1080, 236], fill=(255, 220, 0))
    d.rectangle([0, 844, 1080, 850], fill=(255, 220, 0))
    fb, bw, bh = fit_font(d, cfg["card_badge"], 32, 940)
    px0, py0 = (1080 - bw) // 2 - 28, 42
    d.rounded_rectangle([px0, py0, (1080 + bw) // 2 + 28, py0 + bh + 22], radius=26, fill=(255, 220, 0))
    d.text(((1080 - bw) // 2, py0 + 9), cfg["card_badge"], font=fb, fill=(5, 7, 14))
    draw_centered(d, cfg["card_h1"], 136, 42, 980, (255, 255, 255))
    draw_centered(d, cfg["card_b1"], 896, 36, 980, (255, 238, 100))
    draw_centered(d, cfg["card_b2"], 956, 40, 980, (255, 255, 255))
    sc.save(OV_DIR / f"{sid}_slide_card.png", "PNG")

    # 2. 9:16 Overlay (1080x1920 w/ giant 1080x1080 viewport y=410..1490)
    o9 = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
    d = ImageDraw.Draw(o9)
    d.rectangle([0, 0, 1080, 410], fill=(5, 7, 14, 255))
    d.rectangle([0, 1490, 1080, 1920], fill=(5, 7, 14, 255))
    d.rectangle([0, 404, 1080, 410], fill=(255, 230, 0, 255))
    d.rectangle([0, 1490, 1080, 1496], fill=(255, 230, 0, 255))
    draw_centered(d, cfg["ep_tag"], 36, 28, 980, (203, 213, 225, 255))
    fb, bw, bh = fit_font(d, cfg["badge"], 36, 920)
    px0, py0 = (1080 - bw) // 2 - 32, 82
    d.rounded_rectangle([px0, py0, (1080 + bw) // 2 + 32, py0 + bh + 26], radius=32, fill=tuple(cfg["badge_bg"]), outline=(255, 255, 255, 255), width=4)
    d.text(((1080 - bw) // 2, py0 + 11), cfg["badge"], font=fb, fill=tuple(cfg["badge_fg"]))
    draw_centered(d, cfg["title1"], 178, 74, 980, (255, 238, 0, 255), stroke_width=8)
    draw_centered(d, cfg["title2"], 282, 58, 980, (255, 255, 255, 255), stroke_width=6)
    c_txt = "▼ 아래 [관련 동영상] 풀버전 바로 보기 ▼"
    fc, cw, ch = fit_font(d, c_txt, 40, 920)
    cx0, cy0 = (1080 - cw) // 2 - 36, 1528
    d.rounded_rectangle([cx0, cy0, (1080 + cw) // 2 + 36, cy0 + ch + 34], radius=38, fill=(255, 72, 0, 255), outline=(255, 255, 255, 255), width=5)
    d.text(((1080 - cw) // 2, cy0 + 14), c_txt, font=fc, fill=(255, 255, 255, 255))
    o9.save(OV_DIR / f"{sid}_9x16_sq.png", "PNG")

    # 3. Pure 1:1 Overlay (1080x1080)
    o1 = Image.new("RGBA", (1080, 1080), (0, 0, 0, 0))
    d = ImageDraw.Draw(o1)
    for y in range(170):
        alpha = 235 if y < 128 else int(235 * (1 - (y - 128) / 42.0))
        d.line([(0, y), (1080, y)], fill=(5, 7, 14, max(0, alpha)))
    btxt = f"{cfg['badge']}  ·  듀공북스 미니미니"
    fb, bw, bh = fit_font(d, btxt, 25, 980)
    px0, py0 = (1080 - bw) // 2 - 22, 16
    d.rounded_rectangle([px0, py0, (1080 + bw) // 2 + 22, py0 + bh + 16], radius=20, fill=tuple(cfg["badge_bg"]))
    d.text(((1080 - bw) // 2, py0 + 6), btxt, font=fb, fill=tuple(cfg["badge_fg"]))
    draw_centered(d, f"{cfg['title1']} ({cfg['title2']})", 74, 40, 1000, (255, 238, 0, 255), stroke_width=5)
    o1.save(OV_DIR / f"{sid}_pure_1x1.png", "PNG")


def main():
    out_map = {}
    for cfg in SHORTS_CFG:
        build_assets(cfg)
        out_map[cfg["id"]] = cfg
        print("Built assets for", cfg["id"])
    cfg_path = OUT_DIR / "shorts_config.json"
    cfg_path.write_text(json.dumps(out_map, ensure_ascii=False, indent=2), encoding="utf-8")
    print("Saved:", cfg_path)


if __name__ == "__main__":
    main()
