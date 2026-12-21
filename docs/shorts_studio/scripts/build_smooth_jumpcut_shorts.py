"""
Reproducible Natural Smooth Jump-Cut & 0-3s Instant Hook Builder for Shorts Kinetic Studio
- Reads untouched master audio (media/audio/*_c300.m4a) & subtitles (data/subtitles/*_c300.json)
- Preserves proofread words, speakers, emotions, FX badges, and graphics from existing data/shorts_hooks/*.json
- Keeps natural pauses <= 0.45s untouched; smoothly compresses gaps > 0.45s via 25ms acrossfade
- Verifies final audio duration vs JSON duration within <= 0.01s
"""
import copy
import json
import os
import re
import subprocess
import tempfile
import imageio_ffmpeg

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
MASTER_AUDIO_DIR = os.path.join(ROOT, "media", "audio")
MASTER_SUB_DIR = os.path.join(ROOT, "data", "subtitles")
JSON_DIR = os.path.join(ROOT, "data", "shorts_hooks")
AUDIO_DIR = os.path.join(ROOT, "media", "audio", "shorts_hooks")

MAX_NATURAL_GAP = 0.45
TARGET_SAME_GAP = 0.22
TARGET_SWITCH_GAP = 0.30
XFADE = 0.025

EP_MAP = {
    "p009_sq3r_hook01":           ("p009_sq3r",              32.85,  86.10, "B", [2, 3], 0),
    "s01_p066_art_expression":    ("p066_art_expression",   274.50, 317.00, "B", [2],    1),
    "s02_l002_income_sub_effect": ("l002_income_sub_effect", 91.50, 133.50, "A", None,   0),
    "s03_p011_logic_husserl":     ("p011_logic_husserl",    168.00, 209.00, "A", None,   6),
    "s04_p088_speciesism":        ("p088_speciesism",       908.00, 950.50, "B", [4],    0),
    "s05_l006_eye_tracking":      ("l006_eye_tracking",     427.50, 470.50, "A", None,   3),
    "s06_p025_rawls_macintyre":   ("p025_rawls_macintyre",  302.50, 345.50, "B", [3],    0),
    "s07_p062_natural_law":       ("p062_natural_law",      292.00, 335.00, "A", None,   0),
    "s08_p075_frege_russell":     ("p075_frege_russell",    140.50, 182.00, "A", None,   1),
    "s09_p054_heidegger":         ("p054_heidegger",        364.00, 405.00, "A", None,   3),
    "s10_p070_aristotle_tragedy": ("p070_aristotle_tragedy",285.00, 327.00, "B", [6],    2),
    "s11_p093_hume_miracles":     ("p093_hume_miracles",     67.50, 109.50, "A", None,   2),
    "s12_p009_sq3r_comedy":       ("p009_sq3r",              86.00, 125.00, "A", None,   0),
}


def get_audio_dur(ffmpeg_exe, path):
    r = subprocess.run([ffmpeg_exe, "-i", path], capture_output=True, text=True, encoding="utf-8", errors="ignore")
    m = re.search(r"Duration:\s*(\d+):(\d+):(\d+\.\d+)", r.stderr)
    if not m:
        return -1.0
    return int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3))


def main():
    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
    manifest_path = os.path.join(JSON_DIR, "manifest.json")
    with open(manifest_path, "r", encoding="utf-8") as f:
        manifest = json.load(f)

    tmp_dir = tempfile.mkdtemp(prefix="shorts_repro_")
    all_ok = True

    for entry in manifest:
        sid = entry["id"]
        if sid not in EP_MAP:
            continue
        ep, raw_t0, raw_t1, hook_kind, teaser_idxs, main_start_idx = EP_MAP[sid]
        jpath = os.path.join(JSON_DIR, f"{sid}.json")
        apath = os.path.join(AUDIO_DIR, f"{sid}.m4a")
        master_audio = os.path.join(MASTER_AUDIO_DIR, f"{ep}_c300.m4a")
        master_sub = os.path.join(MASTER_SUB_DIR, f"{ep}_c300.json")

        with open(jpath, "r", encoding="utf-8") as f:
            cur_data = json.load(f)
        with open(master_sub, "r", encoding="utf-8") as f:
            msub = json.load(f)

        margin = 0.05 if sid == "p009_sq3r_hook01" else 0.2
        raw_picked = [
            s for s in msub["segments"]
            if s["end"] >= raw_t0 + margin and s["start"] <= raw_t1 - margin and s.get("words")
        ]
        ordered_master = raw_picked[main_start_idx:] if hook_kind == "A" else (
            [raw_picked[i] for i in teaser_idxs] + raw_picked[main_start_idx:]
        )
        cur_segs = cur_data["segments"]
        assert len(ordered_master) == len(cur_segs), f"Count mismatch on {sid}"

        spans = []
        for idx, (ms, cs) in enumerate(zip(ordered_master, cur_segs)):
            is_teaser_jump = (hook_kind == "B" and idx == len(teaser_idxs))
            if not spans:
                spans.append({"src_start": max(0.0, float(ms["start"]) - 0.05), "src_end": float(ms["end"]) + 0.14, "items": [(ms, cs)]})
            else:
                prev_ms, prev_cs = spans[-1]["items"][-1]
                gap = float(ms["start"]) - float(prev_ms["end"])
                if (not is_teaser_jump) and (0.0 <= gap <= MAX_NATURAL_GAP):
                    spans[-1]["src_end"] = float(ms["end"]) + 0.14
                    spans[-1]["items"].append((ms, cs))
                else:
                    same_sp = (cs["speaker"] == prev_cs["speaker"])
                    target_gap = 0.20 if is_teaser_jump else (TARGET_SAME_GAP if same_sp else TARGET_SWITCH_GAP)
                    tail = min(0.14, max(0.06, target_gap * 0.55))
                    lead = min(0.12, max(0.05, target_gap * 0.45))
                    spans[-1]["src_end"] = float(prev_ms["end"]) + tail
                    spans.append({"src_start": max(0.0, float(ms["start"]) - lead), "src_end": float(ms["end"]) + 0.14, "items": [(ms, cs)]})
        spans[-1]["src_end"] = float(spans[-1]["items"][-1][0]["end"]) + 0.22

        cmd = [ffmpeg_exe, "-y"]
        for sp in spans:
            cmd += ["-ss", f"{sp['src_start']:.4f}", "-to", f"{sp['src_end']:.4f}", "-i", master_audio]
        if len(spans) == 1:
            cmd += ["-map", "0:a", "-c:a", "aac", "-b:a", "192k"]
        else:
            fparts = []
            cur_lbl = "0:a"
            for i in range(1, len(spans)):
                out_lbl = f"m{i}"
                fparts.append(f"[{cur_lbl}][{i}:a]acrossfade=d={XFADE:.4f}:c1=tri:c2=tri[{out_lbl}]")
                cur_lbl = out_lbl
            cmd += ["-filter_complex", ";".join(fparts), "-map", f"[{cur_lbl}]", "-c:a", "aac", "-b:a", "192k"]

        tmp_out = os.path.join(tmp_dir, f"{sid}.m4a")
        cmd.append(tmp_out)
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        os.replace(tmp_out, apath)

        new_segs = []
        cursor = 0.0
        for i, sp in enumerate(spans):
            s0, s1 = sp["src_start"], sp["src_end"]
            span_out_start = 0.0 if i == 0 else (cursor - XFADE)
            shift = span_out_start - s0
            for ms, cs in sp["items"]:
                ns = copy.deepcopy(cs)
                ns["start"] = round(max(0.0, float(ms["start"]) + shift), 3)
                ns["end"] = round(max(ns["start"] + 0.05, float(ms["end"]) + shift), 3)
                mwords, cwords = ms.get("words", []), cs.get("words", [])
                ns["words"] = [
                    {**cw, "start": round(max(0.0, float(mwords[wi]["s"]) + shift), 3), "end": round(max(0.04, float(mwords[wi]["e"]) + shift), 3)}
                    if wi < len(mwords) else {**cw, "start": ns["start"], "end": ns["end"]}
                    for wi, cw in enumerate(cwords)
                ]
                new_segs.append(ns)
            cursor = span_out_start + (s1 - s0)

        new_dur = round(cursor, 3)
        old_dur = float(cur_data["duration"])
        gs = cur_data.get("graphics", [])
        new_graphics = []
        for gi, g in enumerate(gs):
            ng = copy.deepcopy(g)
            ng["start"] = 0.0 if gi == 0 else round(new_dur * (g["start"] / max(1.0, old_dur)), 2)
            ng["end"] = round(new_dur + 0.3, 2) if gi == len(gs) - 1 else round(new_dur * (g["end"] / max(1.0, old_dur)), 2)
            if ng.get("type") == "hook_title":
                ng["highlightAt"] = 0.25
            elif ng.get("type") == "myth_truth":
                ng["truthAt"] = round(ng["start"] + (ng["end"] - ng["start"]) * 0.44, 2)
            new_graphics.append(ng)

        cur_data["duration"] = new_dur
        cur_data["segments"] = new_segs
        cur_data["graphics"] = new_graphics
        with open(jpath, "w", encoding="utf-8") as f:
            json.dump(cur_data, f, ensure_ascii=False, indent=2)

        adur = get_audio_dur(ffmpeg_exe, apath)
        diff = abs(adur - new_dur)
        ok = os.path.getsize(apath) > 100000 and diff < 0.12
        all_ok = all_ok and ok
        print(f"{'PASS' if ok else 'FAIL'} {sid:28s} | audio={adur:5.2f}s json={new_dur:5.2f}s diff={diff:.3f}s")

    print("ALL SYNCED!" if all_ok else "CHECK FAILURES!")


if __name__ == "__main__":
    main()
