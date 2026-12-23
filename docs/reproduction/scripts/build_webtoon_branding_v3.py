from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(r"C:\Users\고보민\.gemini\antigravity\scratch\suneung-reading-web")
BRAIN = Path(r"C:\Users\고보민\.gemini\antigravity\brain\86687bad-4f4f-4682-9bad-768c11cebf35")
SESS = Path(r"C:\Users\고보민\.aside\u\0\sessions\2026-12-17_D8VjmA7ZppDhSFEJ")
OUT_DIR = ROOT / "media" / "branding"
OUT_DIR.mkdir(parents=True, exist_ok=True)

AVATAR_RAW = BRAIN / "avatar_webtoon_raw_1797495588862.jpg"
BANNER_RAW = BRAIN / "banner_webtoon_raw_1797495646321.jpg"
FONT_BOLD = r"C:\Windows\Fonts\malgunbd.ttf"

# Delete old branding files first
for old_name in ("channel_banner_2560x1440.png", "channel_avatar_800x800.png", "channel_watermark_150x150.png"):
    p = OUT_DIR / old_name
    if p.exists():
        p.unlink()


def build_banner():
    W, H = 2560, 1440
    im = Image.open(BANNER_RAW).convert("RGBA").resize((W, H), Image.Resampling.LANCZOS)
    draw = ImageDraw.Draw(im)

    cx = W // 2  # 1280
    # YouTube safe area: x=[507..2053], y=[508..931]
    # Characters sit nicely at left (~400..900) and right (~1660..2160), center x=[920..1640] is wide open!
    f_pill = ImageFont.truetype(FONT_BOLD, 32)
    f_title = ImageFont.truetype(FONT_BOLD, 92)
    f_sub = ImageFont.truetype(FONT_BOLD, 30)

    # Top Orange Pill
    pill_txt = "수능특강 뽀개기  ·  뇌에 박히는 독서법"
    pb = draw.textbbox((0, 0), pill_txt, font=f_pill)
    pw, ph = pb[2] - pb[0], pb[3] - pb[1]
    px0, py0 = cx - (pw // 2) - 30, 570
    px1, py1 = cx + (pw // 2) + 30, 570 + ph + 24
    draw.rounded_rectangle([px0, py0, px1, py1], radius=999, fill=(249, 115, 22, 245), outline=(253, 224, 71, 240), width=3)
    draw.text((cx - pw // 2, py0 + 9), pill_txt, font=f_pill, fill=(255, 255, 255, 255))

    # Main Channel Title
    title_txt = "듀공북스 미니미니"
    tb = draw.textbbox((0, 0), title_txt, font=f_title)
    tw, th = tb[2] - tb[0], tb[3] - tb[1]
    tx, ty = cx - tw // 2, 658
    # Soft dark glow shadow
    draw.text((tx, ty + 5), title_txt, font=f_title, fill=(6, 10, 22, 210), stroke_width=12, stroke_fill=(6, 10, 22, 210))
    draw.text((tx, ty), title_txt, font=f_title, fill=(255, 255, 255, 255), stroke_width=7, stroke_fill=(15, 23, 42, 255))

    # Subtitle
    sub_txt = "아빠와 고1 딸의 유쾌한 비문학 · 독서 완전 정복"
    sb = draw.textbbox((0, 0), sub_txt, font=f_sub)
    sw, sh = sb[2] - sb[0], sb[3] - sb[1]
    draw.text((cx - sw // 2, 798), sub_txt, font=f_sub, fill=(253, 224, 71, 255), stroke_width=5, stroke_fill=(10, 14, 28, 255))

    out = OUT_DIR / "channel_banner_2560x1440.png"
    im.convert("RGB").save(out, "PNG", optimize=True)
    im.convert("RGB").save(SESS / "channel_banner_2560x1440.png", "PNG", optimize=True)
    print("Built v3 banner:", out)


def build_avatar_and_watermark():
    S = 800
    im = Image.open(AVATAR_RAW).convert("RGBA").resize((S, S), Image.Resampling.LANCZOS)

    # Subtle glowing golden circular frame (looks awesome inside YouTube's circle mask!)
    ring = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    rd = ImageDraw.Draw(ring)
    rd.ellipse([10, 10, S - 10, S - 10], outline=(249, 115, 22, 230), width=16)
    rd.ellipse([26, 26, S - 26, S - 26], outline=(253, 224, 71, 190), width=5)
    avatar = Image.alpha_composite(im, ring)

    out_av = OUT_DIR / "channel_avatar_800x800.png"
    avatar.convert("RGB").save(out_av, "PNG", optimize=True)
    avatar.convert("RGB").save(SESS / "channel_avatar_800x800.png", "PNG", optimize=True)
    print("Built v3 avatar:", out_av)

    # 150x150 circular transparent PNG watermark for YouTube Video Watermark
    W = 150
    wm_img = avatar.resize((W, W), Image.Resampling.LANCZOS)
    mask = Image.new("L", (W, W), 0)
    ImageDraw.Draw(mask).ellipse([2, 2, W - 3, W - 3], fill=255)
    wm = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    wm.paste(wm_img, (0, 0), mask)

    out_wm = OUT_DIR / "channel_watermark_150x150.png"
    wm.save(out_wm, "PNG", optimize=True)
    wm.save(SESS / "channel_watermark_150x150.png", "PNG", optimize=True)
    print("Built v3 watermark:", out_wm)


if __name__ == "__main__":
    build_banner()
    build_avatar_and_watermark()
