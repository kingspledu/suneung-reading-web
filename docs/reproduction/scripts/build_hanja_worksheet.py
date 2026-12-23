"""
Publishing-House-Grade A4 Hanja Worksheet PDF Generator (Dugongbooks x Minimini)
Input:  data/worksheets/ep01_p009_sq3r.json
Output: media/worksheets/ep01_p009_sq3r_hanja_worksheet.pdf (26 pages: Cover + 24 Words + Review Test)
        work/worksheet_verify/ep01_verify_grid_*.jpg (Full 26-page visual verification sheets)
"""
import base64
import html
import io
import json
import pathlib
import time
import fitz
import qrcode
import qrcode.image.svg
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(r"C:\Users\고보민\.gemini\antigravity\scratch\suneung-reading-web")
STROKE_DIR = ROOT / "work" / "hanja_strokes"
DATA_PATH = ROOT / "data" / "worksheets" / "ep01_p009_sq3r.json"
OUT_PDF_DIR = ROOT / "media" / "worksheets"
VERIFY_DIR = ROOT / "work" / "worksheet_verify"
OUT_PDF_DIR.mkdir(parents=True, exist_ok=True)
VERIFY_DIR.mkdir(parents=True, exist_ok=True)


def img_to_data_uri(path: pathlib.Path, max_w: int = 360) -> str:
    im = Image.open(path).convert("RGB")
    if im.width > max_w:
        nh = int(im.height * (max_w / im.width))
        im = im.resize((max_w, nh), Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, format="JPEG", quality=88)
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")
    return f"data:image/jpeg;base64,{b64}"


def make_qr_svg(url: str) -> str:
    qr = qrcode.QRCode(version=1, error_correction=qrcode.constants.ERROR_CORRECT_M, box_size=4, border=1)
    qr.add_data(url)
    qr.make(fit=True)
    factory = qrcode.image.svg.SvgPathImage
    img = qr.make_image(image_factory=factory)
    buf = io.BytesIO()
    img.save(buf)
    svg = buf.getvalue().decode("utf-8")
    # Clean XML header so it embeds cleanly inline in HTML5
    if "?>" in svg:
        svg = svg.split("?>", 1)[1].strip()
    return svg


def load_strokes(ch: str) -> list[str]:
    fp = STROKE_DIR / f"{ch}.json"
    if not fp.exists():
        return []
    return json.loads(fp.read_text(encoding="utf-8")).get("strokes", [])


def render_stroke_strip_svg(ch: str) -> tuple[str, int]:
    """Render up to 10 cumulative stroke-order boxes as crisp inline SVGs.
    Previous strokes = #1E293B, newly added stroke(s) = crimson #D9264E!
    """
    strokes = load_strokes(ch)
    total = len(strokes)
    if total == 0:
        return f'<div class="stroke-cell"><span class="hanja-fallback">{ch}</span></div>', 0

    max_cells = 10
    if total <= max_cells:
        milestones = list(range(1, total + 1))
    else:
        # 10 evenly spaced cumulative milestones always starting at 1 and ending at total
        milestones = sorted(set(
            [1] + [round(1 + i * (total - 1) / (max_cells - 1)) for i in range(1, max_cells - 1)] + [total]
        ))

    cells = []
    prev_k = 0
    for k in milestones:
        paths_html = []
        for idx in range(k):
            color = "#D9264E" if idx >= prev_k else "#111827"
            paths_html.append(f'<path d="{strokes[idx]}" fill="{color}" />')
        svg = (
            '<svg viewBox="0 0 1024 1024" class="stroke-svg">'
            '<g transform="scale(1, -1) translate(0, -900)">'
            + "".join(paths_html)
            + "</g></svg>"
        )
        cells.append(f'<div class="stroke-cell">{svg}<span class="stroke-num">{k}</span></div>')
        prev_k = k
    return "".join(cells), total


def render_char_row(ch_obj: dict, row_idx: int) -> str:
    ch = ch_obj["ch"]
    hun = html.escape(ch_obj["hun"])
    eum = html.escape(ch_obj["eum"])
    strip_html, total_strokes = render_stroke_strip_svg(ch)
    accent = "#0E7490" if row_idx == 0 else "#047857"
    return f"""
    <div class="write-row">
      <div class="char-card">
        <div class="char-big">{ch}</div>
        <div class="char-huneum">
          <span class="hun">{hun}</span>
          <span class="eum" style="color:{accent};">{eum}</span>
        </div>
        <div class="stroke-badge">총 {total_strokes}획</div>
      </div>
      <div class="practice-area">
        <div class="stroke-strip">{strip_html}</div>
        <div class="trace-grid">
          <div class="trace-box"><span class="trace-ghost">{ch}</span></div>
          <div class="trace-box"></div>
          <div class="trace-box"></div>
          <div class="trace-box"></div>
          <div class="trace-box"></div>
        </div>
      </div>
    </div>
    """


def render_word_page(ep: dict, w: dict, total_words: int, avatar_uri: str, qr_svg: str) -> str:
    c1, c2 = w["chars"][0], w["chars"][1]
    write_html = render_char_row(c1, 0) + render_char_row(c2, 1)

    # Section 1: 4 related chars
    rel_items = []
    sec1_ans = ""
    for r in w["related"]:
        if r["blank"]:
            sec1_ans = f"{r['hun']}, {r['eum']}"
            rel_items.append(f"""
            <div class="rel-item">
              <span class="rel-ch">{r['ch']}</span>
              <span class="lbl">뜻</span><span class="blank-pill wide"></span>
              <span class="lbl">음</span><span class="blank-pill narrow"></span>
            </div>
            """)
        else:
            rel_items.append(f"""
            <div class="rel-item">
              <span class="rel-ch">{r['ch']}</span>
              <span class="lbl">뜻</span><span class="val-hun">{html.escape(r['hun'])}</span>
              <span class="lbl">음</span><span class="val-eum">{html.escape(r['eum'])}</span>
            </div>
            """)

    # Section 2: 3 compound words
    sec2_items = []
    sec2_ans_parts = []
    nums = ["①", "②", "③"]
    num_colors = ["#EA580C", "#0284C7", "#16A34A"]
    for i, s2 in enumerate(w["sec2"]):
        given = s2["given"]
        reading = s2["reading"]
        if given:
            # First syllable given, second blank
            box_html = f'<span class="given-char">{html.escape(given)}</span><span class="sq-box"></span>'
            ans = reading[len(given):]
        else:
            box_html = '<span class="sq-box"></span><span class="sq-box"></span>'
            ans = reading
        sec2_ans_parts.append(f"{nums[i]} {ans}")
        sec2_items.append(f"""
        <div class="sec2-item">
          <span class="circ-num" style="background:{num_colors[i]};">{i+1}</span>
          <span class="sec2-hanja" style="color:{num_colors[i]};">{s2['hanja']}</span>
          <span class="sec2-boxes">({box_html})</span>
          <span class="sec2-def">{html.escape(s2['def'])}</span>
        </div>
        """)

    # Section 3: 3 contextual sentences
    sec3_items = []
    sec3_ans_parts = []
    for i, s3 in enumerate(w["sec3"]):
        tag = '<span class="suneung-tag">수능특강 원문</span> ' if i == 0 else ""
        sec3_ans_parts.append(f"{nums[i]} {s3['answer']}")
        sec3_items.append(f"""
        <div class="sec3-item">
          <span class="circ-num" style="background:{num_colors[i]};">{i+1}</span>
          <div class="sec3-sent">
            {tag}{html.escape(s3['before'])}<span class="hanja-blank"></span><span class="hanja-blank"></span><span class="sent-read">({html.escape(s3['reading'])})</span>{html.escape(s3['after'])}
          </div>
        </div>
        """)

    ans_str = f"정답 :  1 {sec1_ans}   /   2 {'  '.join(sec2_ans_parts)}   /   3 {'  '.join(sec3_ans_parts)}"
    star_pill = '<span class="star-pill">★ 팟캐스트 핵심 어원</span>' if w["star"] else f'<span class="para-pill">{html.escape(w["paragraph"])}</span>'

    return f"""
    <section class="page word-page">
      <!-- Top Header Banner -->
      <div class="top-banner">
        <div class="banner-left">
          <img class="brand-avatar" src="{avatar_uri}" alt="듀공북스 미니미니">
          <div class="banner-titles">
            <div class="banner-kicker">듀공북스 미니미니 · 어휘력이 자라는 즐거운</div>
            <div class="banner-main">수능특강 <span class="gold-box">生活漢字</span> <span class="ep-chip">{html.escape(ep['episodeLabel'])} · {html.escape(ep['title'])}</span></div>
          </div>
        </div>
        <div class="banner-right">
          <div class="page-counter">{w['no']:02d} / {total_words:02d}</div>
          <div class="qr-card">
            <div class="qr-box">{qr_svg}</div>
            <div class="qr-lbl">유튜브 본편</div>
          </div>
        </div>
      </div>

      <!-- Minimini Comic Memory Hook -->
      <div class="meme-bar">
        <span class="meme-badge">💬 한 줄 기억 훅</span>
        <span class="meme-text">{html.escape(w['meme'])}</span>
        {star_pill}
      </div>

      <div class="content-body">
        <!-- Zone 1: Writing & Stroke Order -->
        <div class="zone-title-plain">다음 한자를 획순에 따라 바르게 써 보세요. <span class="sub-hint">(빨간색 획이 각 단계에서 새로 추가되는 획입니다)</span></div>
        <div class="write-block">
          {write_html}
        </div>

        <!-- Zone 2: Section 1 -->
        <div class="sec-head"><span class="sec-num">1</span> 다음 한자를 익히고, 빈 칸에 알맞은 뜻과 음을 써 넣으세요.</div>
        <div class="pink-card">
          <div class="target-pair">
            <div class="rel-item main-pair">
              <span class="rel-ch big">{c1['ch']}</span>
              <span class="lbl">뜻</span><span class="val-hun">{html.escape(c1['hun'])}</span>
              <span class="lbl">음</span><span class="val-eum">{html.escape(c1['eum'])}</span>
            </div>
            <div class="rel-item main-pair">
              <span class="rel-ch big">{c2['ch']}</span>
              <span class="lbl">뜻</span><span class="val-hun">{html.escape(c2['hun'])}</span>
              <span class="lbl">음</span><span class="val-eum">{html.escape(c2['eum'])}</span>
            </div>
          </div>
          <div class="rel-divider"><span>'{w['hanja']}'({html.escape(w['word'])})와 관계 있는 수능 한자</span></div>
          <div class="rel-grid">
            {''.join(rel_items)}
          </div>
        </div>

        <!-- Zone 3: Section 2 -->
        <div class="sec-head"><span class="sec-num">2</span> 다음 한자어의 음을 □ 안에 써 넣으세요.</div>
        <div class="sec2-list">
          {''.join(sec2_items)}
        </div>

        <!-- Zone 4: Section 3 -->
        <div class="sec-head"><span class="sec-num">3</span> 다음 문장을 읽고, □ 안에 알맞은 한자를 써 넣으세요.</div>
        <div class="peach-card">
          {''.join(sec3_items)}
        </div>
      </div>

      <!-- Footer + Upside-down Answer Strip -->
      <div class="page-footer">
        <div class="footer-brand">
          <strong>듀공북스 미니미니</strong> · {html.escape(ep['textbookRef'])} · 유튜브 <strong>{html.escape(ep['channelHandle'])}</strong> 무료 배포 학습지
        </div>
        <div class="answer-strip">
          <div class="answer-upside-down">{html.escape(ans_str)}</div>
        </div>
      </div>
    </section>
    """


def render_cover_page(ep: dict, avatar_uri: str, banner_uri: str, qr_svg: str) -> str:
    rows = []
    for w in ep["words"]:
        star = "★" if w["star"] else ""
        c1, c2 = w["chars"][0], w["chars"][1]
        rows.append(f"""
        <div class="idx-cell {'is-star' if w['star'] else ''}">
          <span class="idx-no">{w['no']:02d}</span>
          <span class="idx-word">{html.escape(w['word'])}</span>
          <span class="idx-hanja">{w['hanja']}</span>
          <span class="idx-hun">{html.escape(c1['hun'])} {c1['eum']} · {html.escape(c2['hun'])} {c2['eum']}</span>
          <span class="idx-star">{star}</span>
        </div>
        """)

    return f"""
    <section class="page cover-page">
      <div class="cover-hero">
        <img class="cover-banner-img" src="{banner_uri}" alt="듀공북스 미니미니">
        <div class="cover-hero-overlay">
          <div class="cover-pill">예비고3 수능 학부모가 자녀에게 추천하는 무료 워크시트</div>
          <div class="cover-series">듀공북스 미니미니 · 수능특강 뽀개기</div>
          <h1 class="cover-title">어휘력이 자라는 즐거운 <span>수능특강 生活漢字</span></h1>
          <div class="cover-ep">{html.escape(ep['episodeLabel'])} · {html.escape(ep['title'])} (총 {len(ep['words'])}개 한자어 완전 정복)</div>
          <div class="cover-ref">{html.escape(ep['textbookRef'])}</div>
        </div>
      </div>

      <div class="cover-body">
        <div class="cover-guide-box">
          <img class="cover-av" src="{avatar_uri}" alt="">
          <div class="cover-guide-txt">
            <h3>📖 이 워크시트 200% 활용법</h3>
            <p>① 먼저 유튜브 <strong>듀공북스 미니미니</strong> 본편 영상을 웃으며 시청하고, ② 하루 2~3장씩 <strong>획순 따라쓰기 → 연관 한자 → 파생어 음 쓰기 → 수능특강 원문 빈칸</strong> 순서로 풀어보세요. ③ 마지막 26쪽 <strong>총복습 테스트</strong>까지 통과하면 1화 한자 어휘 완전 정복!</p>
          </div>
          <div class="cover-qr">
            <div class="qr-box lg">{qr_svg}</div>
            <div class="cover-qr-lbl">유튜브 본편 바로가기<br><strong>@dugongminimini</strong></div>
          </div>
        </div>

        <div class="idx-title">📚 1화 수록 한자어 24개 전체 목차 <span class="idx-legend">★ = 팟캐스트 핵심 어원 해설</span></div>
        <div class="idx-grid">
          {''.join(rows)}
        </div>
      </div>

      <div class="cover-footer">
        듀공북스 미니미니 공식 무료 배포 학습지 · 학교·학원·가정 내 자유 인쇄 및 태블릿 필기 가능 (상업적 재판매 금지)
      </div>
    </section>
    """


def render_review_page(ep: dict, avatar_uri: str, qr_svg: str) -> str:
    # 24-word Master Review Test: Part A (12 words: read Hanja -> write Korean), Part B (12 words: Korean + meaning -> write Hanja)
    part_a = ep["words"][:12]
    part_b = ep["words"][12:]

    a_rows = []
    a_ans = []
    for w in part_a:
        a_ans.append(f"{w['no']:02d}.{w['word']}")
        a_rows.append(f"""
        <div class="rev-item">
          <span class="rev-no">{w['no']:02d}</span>
          <span class="rev-hanja">{w['hanja']}</span>
          <span class="rev-arrow">→</span>
          <span class="rev-line"></span>
          <span class="rev-hint">{html.escape(w['sec2'][1]['def'][:22])}</span>
        </div>
        """)

    b_rows = []
    b_ans = []
    for w in part_b:
        b_ans.append(f"{w['no']:02d}.{w['hanja']}")
        b_rows.append(f"""
        <div class="rev-item">
          <span class="rev-no">{w['no']:02d}</span>
          <span class="rev-word">{html.escape(w['word'])}</span>
          <span class="rev-boxes"><span class="hanja-blank sm"></span><span class="hanja-blank sm"></span></span>
          <span class="rev-hint">{html.escape(w['sec2'][1]['def'][:24])}</span>
        </div>
        """)

    ans_all = "정답 [A] " + " ".join(a_ans) + "  |  [B] " + " ".join(b_ans)

    return f"""
    <section class="page review-page">
      <div class="top-banner">
        <div class="banner-left">
          <img class="brand-avatar" src="{avatar_uri}" alt="">
          <div class="banner-titles">
            <div class="banner-kicker">듀공북스 미니미니 · 1화 마무리 총점검</div>
            <div class="banner-main">한 번에 끝내는 <span class="gold-box">24어 복습 테스트</span></div>
          </div>
        </div>
        <div class="banner-right">
          <div class="score-box">점수<br><span>&nbsp;&nbsp;&nbsp;&nbsp; / 24</span></div>
          <div class="qr-card">
            <div class="qr-box">{qr_svg}</div>
            <div class="qr-lbl">유튜브 본편</div>
          </div>
        </div>
      </div>

      <div class="content-body review-body">
        <div class="sec-head"><span class="sec-num">A</span> 다음 한자어의 음(한글 읽기)을 빈 칸에 써 넣으세요. (01~12번)</div>
        <div class="rev-grid">
          {''.join(a_rows)}
        </div>

        <div class="sec-head" style="margin-top:5mm;"><span class="sec-num">B</span> 다음 한글 어휘와 뜻에 알맞은 한자를 □ 안에 써 넣으세요. (13~24번)</div>
        <div class="rev-grid">
          {''.join(b_rows)}
        </div>

        <div class="complete-banner">
          🎉 <strong>수고했어요!</strong> 24개 중 20개 이상 맞혔다면 1화 <strong>SQ3R과 CSQ3R</strong> 핵심 어휘 마스터! 다음 2화(형식 논리학과 후설)에서 만나요!
        </div>
      </div>

      <div class="page-footer">
        <div class="footer-brand">
          <strong>듀공북스 미니미니</strong> · {html.escape(ep['textbookRef'])} · 유튜브 <strong>{html.escape(ep['channelHandle'])}</strong>
        </div>
        <div class="answer-strip rev-ans">
          <div class="answer-upside-down small">{html.escape(ans_all)}</div>
        </div>
      </div>
    </section>
    """


CSS = """
@page { size: A4 portrait; margin: 0; }
* { box-sizing: border-box; margin: 0; padding: 0; -webkit-print-color-adjust: exact !important; print-color-adjust: exact !important; }
html, body { background: #E2E8F0; font-family: "Malgun Gothic", "Apple SD Gothic Neo", "Noto Sans KR", sans-serif; color: #0F172A; }

.page {
  width: 210mm;
  height: 297mm;
  background: #FFFFFF;
  position: relative;
  overflow: hidden;
  page-break-after: always;
  display: flex;
  flex-direction: column;
}

/* Top Banner (Kumon-inspired teal-navy gradient + DugongMini branding) */
.top-banner {
  height: 25mm;
  background: linear-gradient(120deg, #0C4A6E 0%, #0284C7 55%, #0D9488 100%);
  color: #FFFFFF;
  padding: 2.5mm 6mm;
  display: flex;
  align-items: center;
  justify-content: space-between;
  border-bottom: 1.2mm solid #FACC15;
}
.banner-left { display: flex; align-items: center; gap: 3.5mm; }
.brand-avatar {
  width: 17.5mm; height: 17.5mm; border-radius: 50%;
  border: 0.8mm solid #FACC15; object-fit: cover; background: #0F172A;
}
.banner-kicker { font-size: 8.5pt; font-weight: 700; color: #BAE6FD; letter-spacing: 0.2px; }
.banner-main { font-size: 16pt; font-weight: 900; margin-top: 0.8mm; display: flex; align-items: center; gap: 2mm; }
.gold-box {
  background: #0F172A; color: #FACC15; padding: 0.5mm 2.5mm; border-radius: 1.5mm;
  font-family: "Batang", "Gungsuh", serif; font-weight: 900; font-size: 15pt;
}
.ep-chip {
  font-size: 9pt; font-weight: 800; background: rgba(255,255,255,0.18);
  padding: 0.8mm 2.5mm; border-radius: 10mm; color: #FFFFFF;
}
.banner-right { display: flex; align-items: center; gap: 3mm; }
.page-counter {
  font-size: 12pt; font-weight: 900; color: #FEF08A;
  background: rgba(15,23,42,0.45); padding: 1.2mm 2.8mm; border-radius: 2mm;
}
.qr-card {
  background: #FFFFFF; border-radius: 2mm; padding: 1mm;
  display: flex; flex-direction: column; align-items: center;
}
.qr-box { width: 13.5mm; height: 13.5mm; }
.qr-box svg { width: 100%; height: 100%; display: block; }
.qr-lbl { font-size: 5.8pt; font-weight: 800; color: #0F172A; margin-top: 0.3mm; }

/* Minimini Comic Memory Hook Strip */
.meme-bar {
  background: #FEF9C3;
  border-bottom: 0.5mm solid #FDE047;
  padding: 1.8mm 6mm;
  display: flex;
  align-items: center;
  gap: 2.5mm;
  font-size: 8.8pt;
}
.meme-badge {
  background: #EA580C; color: #FFFFFF; font-weight: 900; font-size: 7.5pt;
  padding: 0.6mm 2mm; border-radius: 1.5mm; white-space: nowrap;
}
.meme-text { font-weight: 700; color: #1E293B; flex: 1; line-height: 1.25; }
.star-pill {
  background: #DC2626; color: #FFFFFF; font-size: 7.2pt; font-weight: 900;
  padding: 0.6mm 2mm; border-radius: 8mm; white-space: nowrap;
}
.para-pill {
  background: #E2E8F0; color: #334155; font-size: 7.2pt; font-weight: 800;
  padding: 0.6mm 2mm; border-radius: 8mm; white-space: nowrap;
}

/* Main Body */
.content-body { padding: 3.5mm 7mm 2mm 7mm; flex: 1; display: flex; flex-direction: column; }

.zone-title-plain { font-size: 10.5pt; font-weight: 900; color: #0F172A; margin-bottom: 2.2mm; }
.sub-hint { font-size: 7.8pt; font-weight: 600; color: #64748B; }

/* Zone 1: Writing & Stroke Order */
.write-block { display: flex; flex-direction: column; gap: 3mm; margin-bottom: 4mm; }
.write-row { display: flex; gap: 3mm; align-items: stretch; }
.char-card {
  width: 34mm;
  border: 0.6mm solid #CBD5E1;
  border-radius: 2mm;
  background: #F8FAFC;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 1.5mm 1mm;
  position: relative;
}
.char-big {
  font-family: "Batang", "Gungsuh", serif;
  font-size: 38pt;
  line-height: 1.05;
  color: #0F172A;
  font-weight: 700;
}
.char-huneum { font-size: 10.5pt; font-weight: 900; margin-top: 1.5mm; display: flex; gap: 1.5mm; }
.char-huneum .hun { color: #334155; }
.stroke-badge {
  position: absolute; top: 1mm; right: 1.2mm;
  font-size: 6.5pt; font-weight: 800; color: #64748B; background: #E2E8F0;
  padding: 0.2mm 1.2mm; border-radius: 1mm;
}

.practice-area { flex: 1; display: flex; flex-direction: column; gap: 1.6mm; }
.stroke-strip {
  display: flex;
  gap: 0.8mm;
  height: 12.5mm;
}
.stroke-cell {
  flex: 1;
  max-width: 15mm;
  border: 0.35mm solid #CBD5E1;
  border-radius: 1mm;
  background: #FFFFFF;
  position: relative;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 0.7mm;
}
.stroke-svg { width: 100%; height: 100%; display: block; }
.stroke-num {
  position: absolute; top: 0.3mm; left: 0.7mm;
  font-size: 5.5pt; font-weight: 800; color: #94A3B8;
}
.trace-grid { display: flex; height: 22mm; border: 0.5mm solid #94A3B8; border-radius: 1.5mm; overflow: hidden; }
.trace-box {
  flex: 1;
  border-right: 0.4mm solid #CBD5E1;
  position: relative;
  display: flex;
  align-items: center;
  justify-content: center;
  background:
    linear-gradient(to right, transparent 49.5%, #E2E8F0 49.5%, #E2E8F0 50.5%, transparent 50.5%),
    linear-gradient(to bottom, transparent 49.5%, #E2E8F0 49.5%, #E2E8F0 50.5%, transparent 50.5%),
    #FFFFFF;
}
.trace-box:last-child { border-right: none; }
.trace-ghost {
  font-family: "Batang", "Gungsuh", serif;
  font-size: 32pt;
  color: #D1D5DB;
  line-height: 1;
}

/* Section Headers */
.sec-head {
  font-size: 10.8pt; font-weight: 900; color: #0F172A;
  margin-top: 2mm; margin-bottom: 2.2mm;
  display: flex; align-items: center; gap: 2mm;
}
.sec-num {
  display: inline-flex; align-items: center; justify-content: center;
  width: 6mm; height: 6mm; border-radius: 1.5mm;
  background: #EA580C; color: #FFFFFF; font-size: 10pt; font-weight: 900;
}

/* Zone 2: Pink Card */
.pink-card {
  background: #FDF2F8;
  border: 0.5mm solid #FBCFE8;
  border-radius: 3.5mm;
  padding: 3.2mm 5mm;
  margin-bottom: 3.5mm;
}
.target-pair { display: grid; grid-template-columns: 1fr 1fr; gap: 4mm; padding-bottom: 2.5mm; }
.rel-divider {
  position: relative; text-align: center; margin: 1mm 0 2.5mm 0;
  border-top: 0.45mm solid #F472B6;
}
.rel-divider span {
  position: relative; top: -2.6mm;
  background: #FFFFFF; border: 0.45mm solid #F472B6; color: #BE185D;
  font-size: 8.2pt; font-weight: 900; padding: 0.5mm 3.5mm; border-radius: 8mm;
}
.rel-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 2.5mm 4mm; }
.rel-item { display: flex; align-items: center; gap: 2mm; }
.rel-ch {
  font-family: "Batang", "Gungsuh", serif;
  font-size: 24pt; font-weight: 700; color: #0F172A; width: 13mm; text-align: center;
}
.rel-ch.big { font-size: 27pt; }
.lbl { font-size: 7.5pt; font-weight: 900; color: #DB2777; }
.val-hun { font-size: 11.5pt; font-weight: 800; color: #1E293B; min-width: 18mm; }
.val-eum { font-size: 12pt; font-weight: 900; color: #0F172A; }
.blank-pill {
  display: inline-block; height: 7.5mm; background: #FFFFFF;
  border: 0.5mm solid #EC4899; border-radius: 1.5mm;
}
.blank-pill.wide { width: 22mm; }
.blank-pill.narrow { width: 11mm; }

/* Zone 3: Section 2 Compound Words */
.sec2-list { display: flex; flex-direction: column; gap: 2.5mm; margin-bottom: 3.5mm; padding: 0 2mm; }
.sec2-item { display: flex; align-items: center; gap: 2.2mm; font-size: 10.5pt; line-height: 1.35; }
.circ-num {
  width: 5.5mm; height: 5.5mm; border-radius: 50%; color: #FFFFFF;
  font-size: 8.5pt; font-weight: 900; display: inline-flex; align-items: center; justify-content: center; flex-shrink: 0;
}
.sec2-hanja { font-family: "Batang", "Gungsuh", serif; font-size: 15pt; font-weight: 900; letter-spacing: 0.5px; }
.sec2-boxes { display: inline-flex; align-items: center; gap: 0.8mm; font-weight: 800; color: #334155; }
.given-char { font-size: 11pt; font-weight: 900; color: #0F172A; padding: 0 0.8mm; }
.sq-box {
  display: inline-block; width: 7.5mm; height: 7.5mm;
  border: 0.5mm solid #64748B; border-radius: 1mm; background: #FFFFFF; vertical-align: middle;
}
.sec2-def { color: #1E293B; font-weight: 600; flex: 1; }

/* Zone 4: Section 3 Contextual Sentences (Peach Card) */
.peach-card {
  background: #FFF7ED;
  border: 0.5mm solid #FED7AA;
  border-radius: 3.5mm;
  padding: 3.5mm 5mm;
  display: flex;
  flex-direction: column;
  gap: 3.2mm;
}
.sec3-item { display: flex; align-items: flex-start; gap: 2.5mm; }
.sec3-sent { font-size: 10.8pt; font-weight: 700; color: #0F172A; line-height: 1.85; flex: 1; }
.suneung-tag {
  background: #0284C7; color: #FFFFFF; font-size: 7.2pt; font-weight: 900;
  padding: 0.4mm 1.8mm; border-radius: 1mm; vertical-align: 1px;
}
.hanja-blank {
  display: inline-block; width: 9mm; height: 9mm;
  border: 0.55mm solid #64748B; background: #FFFFFF; border-radius: 1mm;
  vertical-align: middle; margin: 0 0.5mm;
}
.hanja-blank.sm { width: 7.5mm; height: 7.5mm; }
.sent-read { font-weight: 900; color: #C2410C; margin: 0 0.8mm; }

/* Footer & Upside-down Answer Strip */
.page-footer { margin-top: auto; }
.footer-brand {
  text-align: center; font-size: 8pt; color: #475569; padding: 1.5mm 6mm;
  border-top: 0.35mm solid #E2E8F0;
}
.answer-strip {
  background: linear-gradient(90deg, #0E7490, #0284C7);
  color: #FFFFFF;
  padding: 1.8mm 6mm;
  text-align: center;
}
.answer-upside-down {
  transform: rotate(180deg);
  font-size: 8.2pt;
  font-weight: 800;
  letter-spacing: 0.3px;
}
.answer-upside-down.small { font-size: 6.8pt; line-height: 1.3; }

/* Cover Page */
.cover-hero { position: relative; height: 86mm; overflow: hidden; border-bottom: 1.5mm solid #FACC15; }
.cover-banner-img { width: 100%; height: 100%; object-fit: cover; filter: brightness(0.42); }
.cover-hero-overlay {
  position: absolute; inset: 0; padding: 8mm 10mm;
  display: flex; flex-direction: column; justify-content: center; color: #FFFFFF;
}
.cover-pill {
  align-self: flex-start; background: #FACC15; color: #0F172A; font-size: 9.5pt; font-weight: 900;
  padding: 1mm 3.5mm; border-radius: 10mm; margin-bottom: 3mm;
}
.cover-series { font-size: 12pt; font-weight: 800; color: #BAE6FD; margin-bottom: 1.5mm; }
.cover-title { font-size: 26pt; font-weight: 900; line-height: 1.15; margin-bottom: 3mm; }
.cover-title span { color: #FACC15; font-family: "Batang", "Gungsuh", serif; }
.cover-ep { font-size: 13pt; font-weight: 800; color: #FFFFFF; margin-bottom: 1mm; }
.cover-ref { font-size: 9.5pt; font-weight: 600; color: #CBD5E1; }

.cover-body { padding: 5mm 8mm; flex: 1; display: flex; flex-direction: column; gap: 4mm; }
.cover-guide-box {
  background: #F0F9FF; border: 0.6mm solid #7DD3FC; border-radius: 3.5mm;
  padding: 3.5mm 4.5mm; display: flex; align-items: center; gap: 4mm;
}
.cover-av { width: 20mm; height: 20mm; border-radius: 50%; border: 0.8mm solid #0284C7; object-fit: cover; flex-shrink: 0; }
.cover-guide-txt { flex: 1; }
.cover-guide-txt h3 { font-size: 11pt; font-weight: 900; color: #0369A1; margin-bottom: 1.2mm; }
.cover-guide-txt p { font-size: 8.8pt; line-height: 1.5; color: #1E293B; font-weight: 600; }
.cover-qr { display: flex; flex-direction: column; align-items: center; background: #FFFFFF; padding: 2mm; border-radius: 2.5mm; border: 0.4mm solid #BAE6FD; }
.qr-box.lg { width: 19mm; height: 19mm; }
.cover-qr-lbl { font-size: 6.5pt; text-align: center; color: #0F172A; margin-top: 1mm; line-height: 1.2; }

.idx-title { font-size: 11.5pt; font-weight: 900; color: #0F172A; display: flex; justify-content: space-between; align-items: center; }
.idx-legend { font-size: 8.5pt; color: #DC2626; font-weight: 800; }
.idx-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 2mm 3.5mm; }
.idx-cell {
  display: flex; align-items: center; gap: 2mm;
  padding: 1.7mm 2.8mm; border: 0.4mm solid #E2E8F0; border-radius: 2mm; background: #F8FAFC;
  font-size: 9pt;
}
.idx-cell.is-star { background: #FEFCE8; border-color: #FDE047; }
.idx-no { font-weight: 900; color: #0284C7; width: 6mm; }
.idx-word { font-weight: 900; color: #0F172A; width: 12mm; }
.idx-hanja { font-family: "Batang", "Gungsuh", serif; font-weight: 900; color: #1E293B; font-size: 11pt; width: 13mm; }
.idx-hun { font-size: 7.8pt; color: #475569; font-weight: 600; flex: 1; }
.idx-star { color: #DC2626; font-weight: 900; }

.cover-footer {
  background: #0F172A; color: #CBD5E1; text-align: center; font-size: 8pt; font-weight: 700; padding: 2.5mm 6mm;
}

/* Review Page */
.score-box {
  background: #FFFFFF; color: #0F172A; border-radius: 2mm; padding: 1mm 3mm;
  font-size: 7.5pt; font-weight: 900; text-align: center; line-height: 1.3;
}
.score-box span { font-size: 11pt; color: #0284C7; }
.review-body { padding: 4mm 7mm; }
.rev-grid { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: 2.4mm 4mm; }
.rev-item {
  min-width: 0; overflow: hidden;
  display: flex; align-items: center; gap: 2mm;
  padding: 2mm 2.8mm; border: 0.4mm solid #CBD5E1; border-radius: 2mm; background: #F8FAFC;
}
.rev-no { font-size: 8.5pt; font-weight: 900; color: #0284C7; width: 5.5mm; }
.rev-hanja { font-family: "Batang", "Gungsuh", serif; font-size: 15pt; font-weight: 900; color: #0F172A; }
.rev-word { font-size: 11.5pt; font-weight: 900; color: #0F172A; width: 13mm; }
.rev-arrow { color: #94A3B8; font-weight: 900; }
.rev-line { display: inline-block; width: 16mm; border-bottom: 0.5mm solid #475569; height: 5mm; }
.rev-boxes { display: inline-flex; gap: 0.6mm; }
.rev-hint { font-size: 7.2pt; color: #64748B; font-weight: 600; flex: 1; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.complete-banner {
  margin-top: auto; margin-bottom: 2mm;
  background: #ECFDF5; border: 0.5mm solid #6EE7B7; border-radius: 3mm;
  padding: 3mm 4mm; text-align: center; font-size: 9.5pt; color: #065F46; font-weight: 700;
}
"""


def build():
    t0 = time.time()
    ep = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    avatar_uri = img_to_data_uri(ROOT / "media" / "branding" / "sns" / "avatar_sns_1080x1080.jpg", max_w=240)
    banner_uri = img_to_data_uri(ROOT / "media" / "branding" / "sns" / "banner_naver_1920x480.jpg", max_w=1200)
    qr_svg = make_qr_svg(ep["youtubeUrl"])

    pages = [render_cover_page(ep, avatar_uri, banner_uri, qr_svg)]
    total_w = len(ep["words"])
    for w in ep["words"]:
        pages.append(render_word_page(ep, w, total_w, avatar_uri, qr_svg))
    pages.append(render_review_page(ep, avatar_uri, qr_svg))

    full_html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8">
<title>듀공북스 미니미니 · {ep['episodeLabel']} {ep['title']} 한자 워크시트</title>
<style>{CSS}</style>
</head>
<body>
{''.join(pages)}
</body>
</html>
"""
    html_path = VERIFY_DIR / "ep01_p009_sq3r_hanja_worksheet.html"
    html_path.write_text(full_html, encoding="utf-8")

    pdf_path = OUT_PDF_DIR / "ep01_p009_sq3r_hanja_worksheet.pdf"
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(html_path.as_uri(), wait_until="networkidle")
        page.pdf(
            path=str(pdf_path),
            format="A4",
            print_background=True,
            margin={"top": "0", "right": "0", "bottom": "0", "left": "0"},
        )
        browser.close()

    doc = fitz.open(str(pdf_path))
    n_pages = len(doc)
    mb = pdf_path.stat().st_size / (1024 * 1024)
    print(f"PDF BUILT: {pdf_path.name} | {n_pages} pages | {mb:.2f} MB in {time.time()-t0:.1f}s")

    # Render high-res single preview of Cover (p1), Sample Word (p3 = 방지), Review Test (p26)
    for pno, name in [(0, "preview_p01_cover.png"), (2, "preview_p03_bangji.png"), (24, "preview_p25_tonghap.png"), (n_pages - 1, "preview_p26_review.png")]:
        pix = doc[pno].get_pixmap(dpi=150)
        pix.save(str(VERIFY_DIR / name))

    # Render full 26-page audit contact sheet (2 grids: pages 1-14 and pages 15-26)
    for g_idx, chunk in enumerate([range(0, min(14, n_pages)), range(14, n_pages)], start=1):
        cols = 7
        rows = 2
        tw, th = 260, 368
        grid = Image.new("RGB", (tw * cols, th * rows), (240, 244, 248))
        draw = ImageDraw.Draw(grid)
        for i, pno in enumerate(chunk):
            pix = doc[pno].get_pixmap(dpi=72)
            im = Image.frombytes("RGB", [pix.width, pix.height], pix.samples).resize((tw, th), Image.Resampling.LANCZOS)
            gx, gy = (i % cols) * tw, (i // cols) * th
            grid.paste(im, (gx, gy))
            draw.rectangle([gx + 4, gy + 4, gx + 60, gy + 24], fill=(15, 23, 42))
            draw.text((gx + 10, gy + 8), f"P{pno+1:02d}", fill=(250, 204, 21))
        grid.save(VERIFY_DIR / f"ep01_all_pages_grid_{g_idx}.jpg", quality=90)
    doc.close()
    print("Verification previews & contact sheets saved in:", VERIFY_DIR)


if __name__ == "__main__":
    build()
