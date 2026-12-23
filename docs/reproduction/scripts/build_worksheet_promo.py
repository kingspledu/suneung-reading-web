"""
Build Viral Promotional Assets for Episode 1 (SQ3R) 26-page A4 Hanja Worksheet Free PDF:
  1) 4-Card 1080x1080 SNS Carousel (Instagram / Threads / X / LinkedIn / Facebook / Naver Blog)
  2) 30.5s 9:16 YouTube Shorts / TikTok / Reels Promo Video (1080x1920, 60fps, real Ep1 audio 592.0~622.5s + karaoke ASS!)
  3) 30.5s 1:1 Square SNS Feed Promo Video (1080x1080, 60fps)
  4) Verification contact sheets for all assets!
"""
import json
import pathlib
import subprocess
import time
import fitz
import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(r"C:\Users\고보민\.gemini\antigravity\scratch\suneung-reading-web")
FF = imageio_ffmpeg.get_ffmpeg_exe()
FONT_BD = r"C:\Windows\Fonts\malgunbd.ttf"

PDF_PATH = ROOT / "media" / "worksheets" / "ep01_p009_sq3r_hanja_worksheet.pdf"
AUDIO_OGG = ROOT / "media" / "audio" / "p009_sq3r_c300.ogg"
SUB_JSON = ROOT / "data" / "subtitles" / "p009_sq3r_c300.json"
AVATAR_JPG = ROOT / "media" / "branding" / "sns" / "avatar_sns_1080x1080.jpg"

PROMO_DIR = ROOT / "work" / "worksheet_promo"
SHORTS_DIR = ROOT / "media" / "youtube" / "shorts"
PROMO_DIR.mkdir(parents=True, exist_ok=True)
SHORTS_DIR.mkdir(parents=True, exist_ok=True)

START_SEC = 592.00
DUR_SEC = 30.50


def fit_font(draw, text, start_size, max_width, stroke_width=0):
    sz = start_size
    while sz >= 20:
        f = ImageFont.truetype(FONT_BD, sz)
        bb = draw.textbbox((0, 0), text, font=f, stroke_width=stroke_width)
        if (bb[2] - bb[0]) <= max_width:
            return f, bb[2] - bb[0], bb[3] - bb[1]
        sz -= 2
    f = ImageFont.truetype(FONT_BD, 20)
    bb = draw.textbbox((0, 0), text, font=f, stroke_width=stroke_width)
    return f, bb[2] - bb[0], bb[3] - bb[1]


def draw_centered(draw, text, y, start_size, max_width, fill, stroke_fill=(0, 0, 0, 255), stroke_width=0):
    f, tw, th = fit_font(draw, text, start_size, max_width, stroke_width)
    x = (1080 - tw) // 2
    draw.text((x, y), text, font=f, fill=fill, stroke_width=stroke_width, stroke_fill=stroke_fill)
    return th


def extract_pdf_pages():
    doc = fitz.open(str(PDF_PATH))
    pages = {}
    # 0=Cover, 2=방지(p03), 23=지향(p24), 24=통합(p25), 25=Review(p26)
    for idx, name in [(0, "cover"), (2, "bangji"), (23, "jihyang"), (24, "tonghap"), (25, "review")]:
        pix = doc[idx].get_pixmap(dpi=160)
        im = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
        pages[name] = im
    doc.close()
    return pages


def paste_card_page(canvas: Image.Image, page_im: Image.Image, box_y0: int, box_h: int):
    # Scale page cleanly to fit inside box_h with subtle shadow frame
    ratio = page_im.width / page_im.height
    nh = box_h
    nw = int(nh * ratio)
    if nw > 980:
        nw = 980
        nh = int(nw / ratio)
    resized = page_im.resize((nw, nh), Image.Resampling.LANCZOS)
    x0 = (1080 - nw) // 2
    y0 = box_y0 + (box_h - nh) // 2
    draw = ImageDraw.Draw(canvas)
    draw.rounded_rectangle([x0 - 8, y0 - 8, x0 + nw + 8, y0 + nh + 8], radius=16, fill=(255, 230, 0))
    canvas.paste(resized, (x0, y0))


def build_4_carousel_cards(pages: dict):
    specs = [
        (
            "card_01_hook.jpg",
            "예비고3 수능 학부모 무료 배포! (A4 26쪽 PDF)",
            "통합 = 통통한 핫도그 합세?!",
            "수능특강 한자어, 1페이지 1단어로 끝내기",
            pages["tonghap"],
            "1화 24개 한자어 · 획순+원문빈칸+거꾸로정답 100% 무료",
        ),
        (
            "card_02_stroke.jpg",
            "구몬식 4단계 스파이럴 암기 시스템",
            "1획→완성 정밀 획순 + 수능 원문 적용",
            "눈으로만 보지 않고 손으로 써서 뇌에 각인!",
            pages["bangji"],
            "유튜브 본편 QR코드 스캔 → 듀공북스×미니미니 해설 직결",
        ),
        (
            "card_03_cover.jpg",
            "2027 EBS 수능특강 독서 009~010쪽 완벽 반영",
            "1화 핵심 한자어 24개 총망라 목차",
            "발생·방지·개관·토대·개념·지향·통합까지!",
            pages["cover"],
            "가정용 프린터 A4 인쇄 & 아이패드 굿노트 필기 완벽 호환",
        ),
        (
            "card_04_cta.jpg",
            "마지막 26쪽 · 한 번에 끝내는 24어 총복습 테스트",
            "지금 바로 26쪽 A4 PDF 무료 다운로드!",
            "프로필 링크 · 고정댓글에서 1초 만에 받기 ▼",
            pages["review"],
            "유튜브 @dugongminimini · 수능특강 뽀개기 시리즈 계속 공개!",
        ),
    ]

    paths = []
    for fname, badge, t1, t2, pim, footer in specs:
        im = Image.new("RGB", (1080, 1080), (5, 7, 14))
        d = ImageDraw.Draw(im)

        # Top badge
        fb, bw, bh = fit_font(d, badge, 28, 960)
        px0, py0 = (1080 - bw) // 2 - 24, 24
        d.rounded_rectangle([px0, py0, (1080 + bw) // 2 + 24, py0 + bh + 18], radius=24, fill=(255, 230, 0))
        d.text(((1080 - bw) // 2, py0 + 7), badge, font=fb, fill=(5, 7, 14))

        draw_centered(d, t1, 90, 52, 1000, (255, 238, 0), stroke_width=5)
        draw_centered(d, t2, 160, 34, 1000, (255, 255, 255))

        # Center A4 page preview
        paste_card_page(im, pim, 224, 756)

        # Bottom CTA strip
        d.rectangle([0, 1004, 1080, 1080], fill=(234, 88, 12))
        draw_centered(d, footer, 1022, 28, 1020, (255, 255, 255))

        out = PROMO_DIR / fname
        im.save(out, "JPEG", quality=93)
        paths.append(out)
        print("Saved carousel card:", out.name)

    # Save 2x2 verification grid for all 4 carousel cards
    g = Image.new("RGB", (1080, 1080), (5, 7, 14))
    for i, p in enumerate(paths):
        g.paste(Image.open(p).resize((540, 540), Image.Resampling.LANCZOS), ((i % 2) * 540, (i // 2) * 540))
    g.save(PROMO_DIR / "verify_carousel_4cards.jpg", quality=90)
    return paths


def fmt_ass_time(sec: float) -> str:
    sec = max(0.0, sec)
    h = int(sec // 3600)
    m = int((sec % 3600) // 60)
    s = int(sec % 60)
    cs = int(round((sec - int(sec)) * 100))
    if cs >= 100:
        s += 1
        cs = 0
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def build_promo_ass(ass_path: pathlib.Path, res_y: int, margin_v: int, font_size: int):
    d = json.loads(SUB_JSON.read_text(encoding="utf-8"))
    segs = d.get("segments", d)
    header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: {res_y}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Karaoke,Malgun Gothic,{font_size},&H0000EEFF,&H00FFFFFF,&H0005070E,&HD805070E,-1,0,0,0,100,100,0,0,3,14,0,2,42,42,{margin_v},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = [header]
    for seg in segs:
        st = float(seg["start"]) - START_SEC
        en = float(seg["end"]) - START_SEC
        if en <= 0.0 or st >= DUR_SEC:
            continue
        st = max(0.0, st)
        en = min(DUR_SEC, en)
        words = seg.get("words") or []
        if words:
            parts = []
            for w in words:
                wt = (w.get("w") or w.get("word") or "").strip()
                if not wt:
                    continue
                ws = float(w.get("s", w.get("start", 0))) - START_SEC
                we = float(w.get("e", w.get("end", 0))) - START_SEC
                dur_cs = max(8, int(round(max(0.08, we - ws) * 100)))
                parts.append(f"{{\\kf{dur_cs}}}{wt}")
            ktxt = " ".join(parts)
        else:
            ktxt = seg.get("text", "").strip()
        if ktxt:
            lines.append(f"Dialogue: 0,{fmt_ass_time(st)},{fmt_ass_time(en)},Karaoke,,0,0,0,,{ktxt}")
    ass_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def build_9x16_scene(page_im: Image.Image, step_badge: str, sub_note: str, out_path: pathlib.Path):
    """Build a crisp 1080x1920 broadcast frame with 1080x1080 central A4 preview."""
    im = Image.new("RGB", (1080, 1920), (5, 7, 14))
    d = ImageDraw.Draw(im)

    # Top Header (y=0..410)
    draw_centered(d, "듀공북스 미니미니  ·  EBS 수능특강 무료 한자 워크시트", 40, 28, 980, (203, 213, 225))
    fb, bw, bh = fit_font(d, "예비고3 수능 학부모가 자녀에게 추천! (26쪽 무료 PDF)", 34, 940)
    px0, py0 = (1080 - bw) // 2 - 28, 86
    d.rounded_rectangle([px0, py0, (1080 + bw) // 2 + 28, py0 + bh + 24], radius=30, fill=(255, 230, 0), outline=(255, 255, 255), width=4)
    d.text(((1080 - bw) // 2, py0 + 10), "예비고3 수능 학부모가 자녀에게 추천! (26쪽 무료 PDF)", font=fb, fill=(5, 7, 14))

    draw_centered(d, "통합 = 통통한 핫도그 합세?!", 180, 72, 980, (255, 238, 0), stroke_width=8)
    draw_centered(d, "수능특강 한자어 26쪽 PDF 무료 배포!", 282, 54, 980, (255, 255, 255), stroke_width=6)

    # Yellow frame bars
    d.rectangle([0, 404, 1080, 410], fill=(255, 230, 0))
    d.rectangle([0, 1490, 1080, 1496], fill=(255, 230, 0))

    # Central 1080x1080 Stage (y=410..1490)
    d.rectangle([0, 410, 1080, 1490], fill=(12, 22, 42))
    # Step pill at top of stage
    fs, sw, sh = fit_font(d, step_badge, 32, 940)
    sx0, sy0 = (1080 - sw) // 2 - 24, 428
    d.rounded_rectangle([sx0, sy0, (1080 + sw) // 2 + 24, sy0 + sh + 16], radius=20, fill=(2, 132, 199))
    d.text(((1080 - sw) // 2, sy0 + 6), step_badge, font=fs, fill=(255, 255, 255))

    # Crisp A4 page inside stage (y=495..1370 -> 875px tall!)
    paste_card_page(im, page_im, 495, 875)

    # Bottom CTA (y=1496..1660, clear of YouTube Shorts UI!)
    c_txt = sub_note
    fc, cw, ch = fit_font(d, c_txt, 38, 940)
    cx0, cy0 = (1080 - cw) // 2 - 34, 1528
    d.rounded_rectangle([cx0, cy0, (1080 + cw) // 2 + 34, cy0 + ch + 32], radius=36, fill=(255, 72, 0), outline=(255, 255, 255), width=5)
    d.text(((1080 - cw) // 2, cy0 + 13), c_txt, font=fc, fill=(255, 255, 255))

    im.save(out_path, "PNG")
    return out_path


def render_promo_videos(pages: dict, card_paths: list[pathlib.Path]):
    # Build 4 9:16 scene PNGs synced to the exact 30.5s audio story:
    # 0.0~7.8s  ("지향? 김지향? 통합? 통통한 핫도그?") -> P24 지향
    # 7.8~16.0s ("지향은 뜻 지 + 향할 향...") -> P25 통합
    # 16.0~23.5s ("통합은 거느릴 통 + 합할 합...") -> P03 방지 (stroke-order closeup!)
    # 23.5~30.5s ("우리 딸 국어 성적 올리려면 한자 어원부터!") -> P01 표지 + 26쪽 무료 PDF CTA!
    s1 = build_9x16_scene(pages["jihyang"], "1화 · P24 지향(志向) 실제 워크시트", "▼ 프로필·고정댓글에서 26쪽 무료 PDF 받기 ▼", PROMO_DIR / "_s1_916.png")
    s2 = build_9x16_scene(pages["tonghap"], "1화 · P25 통합(統合) 실제 워크시트", "▼ 프로필·고정댓글에서 26쪽 무료 PDF 받기 ▼", PROMO_DIR / "_s2_916.png")
    s3 = build_9x16_scene(pages["bangji"],  "정밀 SVG 획순 + 수능특강 원문 빈칸!", "▼ 프로필·고정댓글에서 26쪽 무료 PDF 받기 ▼", PROMO_DIR / "_s3_916.png")
    s4 = build_9x16_scene(pages["cover"],   "총 26쪽 합본 PDF (표지+24어+총복습)", "▼ 지금 바로 26쪽 A4 PDF 무료 다운로드! ▼", PROMO_DIR / "_s4_916.png")

    ass_916 = PROMO_DIR / "promo_916.ass"
    build_promo_ass(ass_916, res_y=1920, margin_v=455, font_size=44)
    ass_916_esc = str(ass_916).replace("\\", "/").replace(":", "\\:")

    out_916 = SHORTS_DIR / "S00_ep01_hanja_worksheet_promo_9x16.mp4"
    fc_916 = (
        f"[0:v]trim=0:7.8,setpts=PTS-STARTPTS[v0];"
        f"[1:v]trim=0:8.2,setpts=PTS-STARTPTS[v1];"
        f"[2:v]trim=0:7.5,setpts=PTS-STARTPTS[v2];"
        f"[3:v]trim=0:7.0,setpts=PTS-STARTPTS[v3];"
        f"[v0][v1][v2][v3]concat=n=4:v=1:a=0,ass='{ass_916_esc}',format=yuv420p[outv]"
    )
    r1 = subprocess.run([
        FF, "-y",
        "-loop", "1", "-framerate", "60", "-i", str(s1),
        "-loop", "1", "-framerate", "60", "-i", str(s2),
        "-loop", "1", "-framerate", "60", "-i", str(s3),
        "-loop", "1", "-framerate", "60", "-i", str(s4),
        "-ss", f"{START_SEC:.2f}", "-t", f"{DUR_SEC:.2f}", "-i", str(AUDIO_OGG),
        "-filter_complex", fc_916,
        "-map", "[outv]", "-map", "4:a:0",
        "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-r", "60",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-t", f"{DUR_SEC:.2f}", "-movflags", "+faststart",
        str(out_916)
    ], capture_output=True, text=True)
    if r1.returncode != 0:
        print("ERR 9x16:", r1.stderr[-600:])
        raise SystemExit(1)
    print(f"DONE 9:16 Promo Short: {out_916.name} ({out_916.stat().st_size/(1024*1024):.2f} MB)")

    # Build 1:1 Square Promo Video using the 4 1080x1080 carousel cards + karaoke ASS!
    ass_1x1 = PROMO_DIR / "promo_1x1.ass"
    build_promo_ass(ass_1x1, res_y=1080, margin_v=92, font_size=40)
    ass_1x1_esc = str(ass_1x1).replace("\\", "/").replace(":", "\\:")

    out_1x1 = SHORTS_DIR / "S00_ep01_hanja_worksheet_promo_1x1.mp4"
    fc_1x1 = (
        f"[0:v]trim=0:7.8,setpts=PTS-STARTPTS[v0];"
        f"[1:v]trim=0:8.2,setpts=PTS-STARTPTS[v1];"
        f"[2:v]trim=0:7.5,setpts=PTS-STARTPTS[v2];"
        f"[3:v]trim=0:7.0,setpts=PTS-STARTPTS[v3];"
        f"[v0][v1][v2][v3]concat=n=4:v=1:a=0,ass='{ass_1x1_esc}',format=yuv420p[outv]"
    )
    r2 = subprocess.run([
        FF, "-y",
        "-loop", "1", "-framerate", "60", "-i", str(card_paths[0]),
        "-loop", "1", "-framerate", "60", "-i", str(card_paths[1]),
        "-loop", "1", "-framerate", "60", "-i", str(card_paths[2]),
        "-loop", "1", "-framerate", "60", "-i", str(card_paths[3]),
        "-ss", f"{START_SEC:.2f}", "-t", f"{DUR_SEC:.2f}", "-i", str(AUDIO_OGG),
        "-filter_complex", fc_1x1,
        "-map", "[outv]", "-map", "4:a:0",
        "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-r", "60",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-t", f"{DUR_SEC:.2f}", "-movflags", "+faststart",
        str(out_1x1)
    ], capture_output=True, text=True)
    if r2.returncode != 0:
        print("ERR 1x1:", r2.stderr[-600:])
        raise SystemExit(1)
    print(f"DONE 1:1 Promo Video: {out_1x1.name} ({out_1x1.stat().st_size/(1024*1024):.2f} MB)")

    # Extract 4-frame verification grid of the 9:16 Promo Short
    g = Image.new("RGB", (320 * 4, 568), (5, 7, 14))
    for i, ts in enumerate([3.0, 11.0, 19.0, 27.0]):
        tmp = PROMO_DIR / f"_vp_{i}.jpg"
        subprocess.run([FF, "-y", "-ss", str(ts), "-i", str(out_916), "-frames:v", "1", "-q:v", "3", str(tmp)], capture_output=True)
        g.paste(Image.open(tmp).resize((320, 568), Image.Resampling.LANCZOS), (i * 320, 0))
        tmp.unlink(missing_ok=True)
    g.save(PROMO_DIR / "verify_promo_9x16.jpg", quality=92)
    print("Saved verify_promo_9x16.jpg")


def main():
    t0 = time.time()
    pages = extract_pdf_pages()
    cards = build_4_carousel_cards(pages)
    render_promo_videos(pages, cards)
    print(f"ALL PROMO ASSETS BUILT IN {time.time()-t0:.1f}s!")


if __name__ == "__main__":
    main()
