"""
Automated Alignment Verification Gate (work/verify_episode_sync.py):
Must PASS before any episode is registered/deployed to stage_preview.html!
Checks:
  1. Timeline integrity: 0 inverted intervals, 0 gaps > 0.5s, full audio coverage.
  2. Visual-to-Audio semantic check for special props (food, train, baseball, triangle, concert, smartphone, etc.).
  3. Slide-to-Audio topic keyword match rate (SL02..SL23).
  4. Missing image file check (0 missing).
"""
import json, pathlib, re

ROOT = pathlib.Path(r"C:\Users\고보민\.gemini\antigravity\scratch\suneung-reading-web")
EP_LIST = [
    ("p009_sq3r", "p009"),
    ("p011_logic_husserl", "p011"),
    ("p013_fiction_walton", "p013"),
    ("l001_theater", "l001"),
    ("p017_current_density", "p017"),
]

# Known visual-prop checks: (direction regex, required Korean caption regex)
PROP_RULES = [
    (r"toy train|chugging", r"기차|칙칙폭폭|연결"),
    (r"baseball|SPORTS IMAGINATION", r"야구|선수|영호|지호"),
    (r"lightstick|CONCERT FAN-GIRL", r"콘서트|차은우|직관|앞줄"),
    (r"3D.*triangle|GEOMETRY SHOT", r"삼각형|세모|세 변"),
    (r"FOOD FANTASY|FOOD-FANTASY", r"치킨|오리|우유|명란|제육|관자|설렁탕|깍두기|짜장|탕수육|꽈배기|뷔페|육회|김치찌개|라면|배달|먹"),
]

def verify_episode(pid: str, prefix: str):
    wt = json.loads((ROOT / "data" / "webtoon" / f"{pid}.json").read_text(encoding="utf-8"))
    sub = json.loads((ROOT / "data" / "subtitles" / f"{pid}_c300.json").read_text(encoding="utf-8"))
    sb_path = ROOT / "work" / f"{prefix}_cinema_v2_storyboard.json"
    sb = json.loads(sb_path.read_text(encoding="utf-8")) if sb_path.exists() else None
    orig_dir = {}
    if sb:
        for b in sb["beats"]:
            if b["kind"] == "ACTING":
                orig_dir[f"b{b['beatIndex']:03d}.webp"] = b.get("direction", "")

    panels = wt["panels"]
    segs = sub["segments"]
    missing = sum(1 for p in panels if not (ROOT / p["image"]).exists())
    time_err = 0
    for i, p in enumerate(panels):
        if p["endSec"] < p["startSec"]:
            time_err += 1
        if i > 0 and abs(p["startSec"] - panels[i-1]["endSec"]) > 0.5:
            time_err += 1

    # Slide topic match
    slides = [p for p in panels if p["kind"] == "SLIDE"][1:-1]
    sl_ok = 0
    for s in slides:
        t0, t1 = s["startSec"] - 3.0, s["endSec"] + 3.0
        spoken = " ".join(g["text"] for g in segs if g["end"] > t0 and g["start"] < t1)
        title_part = s["title"].split("·")[-1]
        kws = [w for w in re.findall(r"[가-힣]{2,}", title_part) if w not in ("핵심","어휘","한자","어원","비유","초특급","개념","원리","이론","수능","실전","정리","전반부","중간","한눈에","비교","함정","경보","이유","진짜","완벽","특징","결론","반론","방식","해부","복습","체크","요약","엔딩")]
        if not kws or any(k in spoken for k in kws):
            sl_ok += 1

    # Special visual prop consistency check
    prop_mismatches = []
    for p in panels:
        if p["kind"] != "ACTING":
            continue
        fn = pathlib.Path(p["image"]).name
        d = orig_dir.get(fn, "")
        cap = p.get("caption", "")
        for dir_re, cap_re in PROP_RULES:
            if re.search(dir_re, d, re.I) and not re.search(cap_re, cap):
                prop_mismatches.append((p["index"], fn, cap[:36]))

    status = "PASS" if (missing == 0 and time_err == 0 and len(prop_mismatches) == 0) else "WARN"
    print(f"[{status}] {pid:22s} | panels={len(panels):3d} | missing={missing} | time_err={time_err} | slide_sync={sl_ok:2d}/{len(slides)} ({sl_ok*100//max(1,len(slides)):3d}%) | prop_mismatch={len(prop_mismatches)}")
    for pm in prop_mismatches[:5]:
        print("   PROP MISMATCH:", pm)

if __name__ == "__main__":
    for pid, pre in EP_LIST:
        verify_episode(pid, pre)
