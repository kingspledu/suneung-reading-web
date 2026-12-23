"""
Assemble BOTH 1:1-based Pilot Hybrid Flow-Veo Videos from the 3 Veo anime clips + OBS SL13:
  1) media/youtube/shorts/S01_ep02_parent_logic_veo_9x16_sq.mp4 (1080x1920 Shorts w/ giant 1080x1080 1:1 video window!)
  2) media/youtube/shorts/S01_ep02_parent_logic_veo_1x1.mp4     (1080x1080 Pure 1:1 Square for Instagram/Threads/LinkedIn/FB/X)

Smart 1:1 framing:
  - Seg 1 (00.00s ~ 12.50s): clip1_b052 -> 693x693 smart pan (x: 110 -> 260) keeping Minimini + Sofa Friend centered, ZERO Veo sparkle!
  - Seg 2 (12.50s ~ 19.83s): clip2_b053 -> 693x693 comic whip-pan (x: 520 Minimini phone jump -> 80 Dad exasperation)!
  - Seg 3 (19.83s ~ 41.90s): OBS SL13 slide -> uncropped 1080x608 on a designed 1080x1080 infographic card (0% text cut-off!)
  - Seg 4 (41.90s ~ 47.00s): clip3_b049 -> 693x693 center close-up (x=290) of charismatic Dad golden aura!
"""
import json
import pathlib
import subprocess
import time
import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(r"C:\Users\고보민\.gemini\antigravity\scratch\suneung-reading-web")
FF = imageio_ffmpeg.get_ffmpeg_exe()
FONT_BD = r"C:\Windows\Fonts\malgunbd.ttf"

SRC_OBS = ROOT / "media" / "youtube" / "p011_logic_husserl_youtube_1080p60.mp4"
SUB_JSON = ROOT / "data" / "subtitles" / "p011_logic_husserl_c300.json"
VEO_DIR = ROOT / "work" / "veo_pilot"
OUT_DIR = ROOT / "media" / "youtube" / "shorts"

CLIP1 = VEO_DIR / "clip1_b052.mp4"
CLIP2 = VEO_DIR / "clip2_b053.mp4"
CLIP3 = VEO_DIR / "clip3_b049.mp4"

OUT_9x16_SQ = OUT_DIR / "S01_ep02_parent_logic_veo_9x16_sq.mp4"
OUT_1x1 = OUT_DIR / "S01_ep02_parent_logic_veo_1x1.mp4"
MASTER_1x1 = VEO_DIR / "_master_s01_1x1.mp4"

START_SEC = 423.00
DUR_SEC = 47.00
T_SEG1_END = 12.50
T_SEG2_END = 19.83
T_SEG3_END = 41.90
T_SEG4_END = 47.00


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


def build_slide_card_bg(out_path: pathlib.Path):
    """1080x1080 designed dark-navy educational card framing the uncropped 1080x608 OBS SL13 slide at y=236."""
    img = Image.new("RGB", (1080, 1080), (10, 15, 30))
    draw = ImageDraw.Draw(img)

    # Subtle top & bottom card accent lines
    draw.rectangle([0, 230, 1080, 236], fill=(255, 220, 0))
    draw.rectangle([0, 844, 1080, 850], fill=(255, 220, 0))

    # Top header inside 1:1 card (y=0..230)
    f_b, bw, bh = fit_font(draw, "수능특강 핵심 개념 정리 · 형식 논리학의 맹점", 32, 920)
    px0, py0 = (1080 - bw) // 2 - 28, 42
    draw.rounded_rectangle([px0, py0, (1080 + bw) // 2 + 28, py0 + bh + 22], radius=26, fill=(255, 220, 0))
    draw.text(((1080 - bw) // 2, py0 + 9), "수능특강 핵심 개념 정리 · 형식 논리학의 맹점", font=f_b, fill=(5, 7, 14))
    draw_centered(draw, "전제가 100% 거짓이어도 논리는 '타당'하다?!", 136, 44, 980, (255, 255, 255))

    # Bottom takeaway inside 1:1 card (y=850..1080)
    draw_centered(draw, "핵심 포인트: 형식 논리학은 '내용의 참/거짓'이 아니라", 896, 36, 980, (255, 238, 100))
    draw_centered(draw, "오직 '추론 규칙의 모순 여부'만 따진다!", 956, 40, 980, (255, 255, 255))

    img.save(out_path, "PNG")
    return out_path


def build_9x16_sq_overlay(out_path: pathlib.Path):
    """1080x1920 ultra-high-contrast overlay with giant 1080x1080 1:1 viewport at y=410..1490."""
    img = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Pitch-black top & bottom mattes
    draw.rectangle([0, 0, 1080, 410], fill=(5, 7, 14, 255))
    draw.rectangle([0, 1490, 1080, 1920], fill=(5, 7, 14, 255))

    # Crisp vivid yellow broadcast borders framing the 1080x1080 square viewport
    draw.rectangle([0, 404, 1080, 410], fill=(255, 230, 0, 255))
    draw.rectangle([0, 1490, 1080, 1496], fill=(255, 230, 0, 255))

    # Top Zone (y=0..404)
    draw_centered(draw, "듀공북스 미니미니  ·  2화 형식 논리학과 후설", 36, 28, 980, (203, 213, 225, 255))

    badge = "예비고3 수능 학부모가 자녀에게 추천!"
    f_b, bw, bh = fit_font(draw, badge, 36, 920)
    px0, py0 = (1080 - bw) // 2 - 32, 82
    draw.rounded_rectangle([px0, py0, (1080 + bw) // 2 + 32, py0 + bh + 26], radius=32, fill=(255, 230, 0, 255), outline=(255, 255, 255, 255), width=4)
    draw.text(((1080 - bw) // 2, py0 + 11), badge, font=f_b, fill=(5, 7, 14, 255))

    draw_centered(draw, "차은우랑 결혼해야 타당하다?!", 178, 74, 980, (255, 238, 0, 255), stroke_width=8)
    draw_centered(draw, "수능특강 '형식 논리학' 충격 함정", 282, 58, 980, (255, 255, 255, 255), stroke_width=6)

    # Bottom Zone (y=1496..1660, strictly clear of YouTube Shorts bottom UI y=1660..1920!)
    c_txt = "▼ 아래 [관련 동영상] 풀버전 바로 보기 ▼"
    f_c, cw, ch = fit_font(draw, c_txt, 40, 920)
    cx0, cy0 = (1080 - cw) // 2 - 36, 1528
    draw.rounded_rectangle([cx0, cy0, (1080 + cw) // 2 + 36, cy0 + ch + 34], radius=38, fill=(255, 72, 0, 255), outline=(255, 255, 255, 255), width=5)
    draw.text(((1080 - cw) // 2, cy0 + 14), c_txt, font=f_c, fill=(255, 255, 255, 255))

    img.save(out_path, "PNG")
    return out_path


def build_pure_1x1_overlay(out_path: pathlib.Path):
    """1080x1080 sleek top hook header for standalone SNS 1:1 feed video."""
    img = Image.new("RGBA", (1080, 1080), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Sleek opaque-to-transparent top banner (y=0..156)
    for y in range(170):
        alpha = 235 if y < 128 else int(235 * (1 - (y - 128) / 42.0))
        draw.line([(0, y), (1080, y)], fill=(5, 7, 14, max(0, alpha)))

    # Top compact pill + punchy 1-line title
    badge = "예비고3 수능 학부모가 자녀에게 추천!  ·  듀공북스 미니미니"
    f_b, bw, bh = fit_font(draw, badge, 26, 960)
    px0, py0 = (1080 - bw) // 2 - 22, 16
    draw.rounded_rectangle([px0, py0, (1080 + bw) // 2 + 22, py0 + bh + 16], radius=20, fill=(255, 230, 0, 255))
    draw.text(((1080 - bw) // 2, py0 + 6), badge, font=f_b, fill=(5, 7, 14, 255))

    draw_centered(draw, "차은우랑 결혼해야 타당하다?! (수능특강 형식 논리학)", 74, 42, 1000, (255, 238, 0, 255), stroke_width=5)

    img.save(out_path, "PNG")
    return out_path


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


def build_karaoke_ass_1x1(ass_path: pathlib.Path):
    """Build karaoke ASS subtitles sized for 1080x1080 square stage (Seg 1, 2, 4 only)."""
    with open(SUB_JSON, encoding="utf-8") as f:
        d = json.load(f)
    segs = d.get("segments", d if isinstance(d, list) else [])
    veo_windows = [(0.00, T_SEG1_END), (T_SEG1_END, T_SEG2_END), (T_SEG3_END, T_SEG4_END)]

    header = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1080
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Karaoke,Malgun Gothic,46,&H0000EEFF,&H00FFFFFF,&H0005070E,&HD005070E,-1,0,0,0,100,100,0,0,3,14,0,2,40,40,38,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = [header]
    for seg in segs:
        st = float(seg.get("start", 0)) - START_SEC
        en = float(seg.get("end", 0)) - START_SEC
        if en <= 0.0 or st >= DUR_SEC:
            continue
        mid = 0.5 * (st + en)
        matched = None
        for w0, w1 in veo_windows:
            if w0 <= mid <= w1:
                matched = (w0, w1)
                break
        if not matched:
            continue
        st = max(st, matched[0])
        en = min(en, matched[1])
        if en - st < 0.12:
            continue
        txt = (seg.get("text") or "").strip()
        if not txt:
            continue
        words = seg.get("words") or []
        if words:
            parts = []
            for w in words:
                wt = (w.get("word") or w.get("text") or "").strip()
                if not wt:
                    continue
                ws = float(w.get("start", 0)) - START_SEC
                we = float(w.get("end", 0)) - START_SEC
                dur_cs = max(8, int(round(max(0.08, we - ws) * 100)))
                parts.append(f"{{\\kf{dur_cs}}}{wt}")
            k_text = " ".join(parts) if parts else txt
        else:
            tokens = txt.split()
            total_cs = max(15, int(round((en - st) * 100)))
            per_cs = max(8, total_cs // max(1, len(tokens)))
            k_text = " ".join(f"{{\\kf{per_cs}}}{t}" for t in tokens)
        lines.append(f"Dialogue: 0,{fmt_ass_time(st)},{fmt_ass_time(en)},Karaoke,,0,0,0,,{k_text}")

    ass_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def run_ff(cmd, label):
    t0 = time.time()
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print(f"ERROR [{label}]:\n", r.stderr[-1400:])
        raise SystemExit(1)
    print(f"DONE [{label}] in {time.time() - t0:.1f}s")


def main():
    slide_bg = build_slide_card_bg(VEO_DIR / "s01_slide_card_1x1.png")
    ov_9x16 = build_9x16_sq_overlay(VEO_DIR / "s01_ov_9x16_sq.png")
    ov_1x1 = build_pure_1x1_overlay(VEO_DIR / "s01_ov_pure_1x1.png")
    ass_path = VEO_DIR / "s01_veo_subs_1x1.ass"
    build_karaoke_ass_1x1(ass_path)
    ass_esc = str(ass_path).replace("\\", "/").replace(":", "\\:")

    # Step 1: Build 1080x1080 60fps Master (with smart 1:1 pans + uncropped SL13 infographic card + karaoke ASS)
    # Seg 1 (clip1_b052): smooth pan x=100 -> x=240 over 12.5s (Minimini + Sofa Friend always in frame, zero Veo sparkle)
    # Seg 2 (clip2_b053): smooth comic pan x=520 (Minimini phone jump) -> x=90 (Dad exasperation) over 7.33s
    # Seg 3 (OBS SL13): uncropped 1080x608 centered at y=236 on 1080x1080 slide_bg card
    # Seg 4 (clip3_b049): center crop x=290 (charismatic Dad golden aura close-up)
    fc_master = (
        f"[1:v]setpts=1.555*PTS,fps=60,trim=0:{T_SEG1_END:.2f},setpts=PTS-STARTPTS,"
        f"crop=693:693:'100+140*min(t/{T_SEG1_END:.2f},1)':0,scale=1080:1080:flags=lanczos,setsar=1[v1];"
        f"[2:v]fps=60,trim=0:{T_SEG2_END - T_SEG1_END:.2f},setpts=PTS-STARTPTS,"
        f"crop=693:693:'520-430*min(t/5.2,1)':0,scale=1080:1080:flags=lanczos,setsar=1[v2];"
        f"[0:v]trim={T_SEG2_END:.2f}:{T_SEG3_END:.2f},setpts=PTS-STARTPTS,scale=1080:608:flags=lanczos,setsar=1,fps=60[v3s];"
        f"[4:v]scale=1080:1080,setsar=1[sbg];"
        f"[sbg][v3s]overlay=0:236:shortest=1[v3];"
        f"[3:v]trim=0.80:7.60,setpts=0.75*(PTS-STARTPTS),fps=60,trim=0:{T_SEG4_END - T_SEG3_END:.2f},setpts=PTS-STARTPTS,"
        f"crop=693:693:290:0,scale=1080:1080:flags=lanczos,setsar=1[v4];"
        f"[v1][v2][v3][v4]concat=n=4:v=1:a=0,ass='{ass_esc}',format=yuv420p[outv]"
    )

    run_ff([
        FF, "-y",
        "-ss", f"{START_SEC:.2f}", "-t", f"{DUR_SEC:.2f}", "-i", str(SRC_OBS),
        "-i", str(CLIP1),
        "-i", str(CLIP2),
        "-i", str(CLIP3),
        "-loop", "1", "-i", str(slide_bg),
        "-filter_complex", fc_master,
        "-map", "[outv]", "-map", "0:a:0",
        "-c:v", "libx264", "-preset", "fast", "-crf", "17", "-r", "60",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-t", f"{DUR_SEC:.2f}",
        str(MASTER_1x1),
    ], "Master 1:1")

    # Step 2: Output A — YouTube Shorts 9:16 (1080x1920) with giant 1080x1080 1:1 video window at y=410
    run_ff([
        FF, "-y",
        "-i", str(MASTER_1x1),
        "-i", str(ov_9x16),
        "-filter_complex", "[0:v]pad=1080:1920:0:410:color=#05070E[b];[b][1:v]overlay=0:0:format=auto,format=yuv420p[outv]",
        "-map", "[outv]", "-map", "0:a:0",
        "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-r", "60",
        "-c:a", "copy",
        "-movflags", "+faststart",
        str(OUT_9x16_SQ),
    ], "9:16 Shorts (1:1 Window)")

    # Step 3: Output B — Pure 1:1 Square SNS Feed Video (1080x1080) with sleek top hook header
    run_ff([
        FF, "-y",
        "-i", str(MASTER_1x1),
        "-i", str(ov_1x1),
        "-filter_complex", "[0:v][1:v]overlay=0:0:format=auto,format=yuv420p[outv]",
        "-map", "[outv]", "-map", "0:a:0",
        "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-r", "60",
        "-c:a", "copy",
        "-movflags", "+faststart",
        str(OUT_1x1),
    ], "Pure 1:1 Square SNS")

    for p in (OUT_9x16_SQ, OUT_1x1):
        mb = p.stat().st_size / (1024 * 1024)
        print(f"OUTPUT: {p.name} ({mb:.2f} MB)")

    # Extract side-by-side verification grids for both outputs!
    ts_list = [2.0, 14.0, 36.0, 44.0]
    # Grid 1: 9:16 (1:1 window) 4 frames
    g1 = Image.new("RGB", (320 * 4, 568), (5, 7, 14))
    d1 = ImageDraw.Draw(g1)
    for i, ts in enumerate(ts_list):
        tmp = VEO_DIR / f"_v916_{i}.jpg"
        subprocess.run([FF, "-y", "-ss", str(ts), "-i", str(OUT_9x16_SQ), "-frames:v", "1", "-q:v", "3", str(tmp)], capture_output=True)
        g1.paste(Image.open(tmp).resize((320, 568), Image.Resampling.LANCZOS), (i * 320, 0))
        d1.rectangle([i * 320 + 4, 4, i * 320 + 110, 26], fill=(0, 0, 0))
        d1.text((i * 320 + 8, 8), f"9:16 t={ts:.0f}s", fill=(255, 238, 0))
        tmp.unlink(missing_ok=True)
    g1.save(VEO_DIR / "verify_9x16_sq.jpg", quality=92)

    # Grid 2: Pure 1:1 4 frames
    g2 = Image.new("RGB", (360 * 4, 360), (5, 7, 14))
    d2 = ImageDraw.Draw(g2)
    for i, ts in enumerate(ts_list):
        tmp = VEO_DIR / f"_v1x1_{i}.jpg"
        subprocess.run([FF, "-y", "-ss", str(ts), "-i", str(OUT_1x1), "-frames:v", "1", "-q:v", "3", str(tmp)], capture_output=True)
        g2.paste(Image.open(tmp).resize((360, 360), Image.Resampling.LANCZOS), (i * 360, 0))
        d2.rectangle([i * 360 + 4, 4, i * 360 + 110, 26], fill=(0, 0, 0))
        d2.text((i * 360 + 8, 8), f"1:1 t={ts:.0f}s", fill=(255, 238, 0))
        tmp.unlink(missing_ok=True)
    g2.save(VEO_DIR / "verify_pure_1x1.jpg", quality=92)
    MASTER_1x1.unlink(missing_ok=True)
    print("Verification grids saved!")


if __name__ == "__main__":
    main()
