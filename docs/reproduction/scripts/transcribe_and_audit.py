"""
Transcribe Comic 300 episodes with faster-whisper (large-v3-turbo int8) +
WhisperX Korean Wav2Vec2 forced alignment + acoustic F0 speaker diarization
and full-length speaker-consistency auditing.

Usage:
  python work/transcribe_and_audit.py p009_sq3r [p011_logic_husserl ...]
  python work/transcribe_and_audit.py --all
"""
import argparse
import json
import os
import re
import subprocess
import sys
import time
import numpy as np
import imageio_ffmpeg

BASE = r"C:\Users\고보민\.gemini\antigravity\scratch\suneung-reading-web"
AUDIO_DIR = os.path.join(BASE, "media", "audio")
PASSAGES_DIR = os.path.join(BASE, "data", "passages")
SUBS_DIR = os.path.join(BASE, "data", "subtitles")
REPORT_PATH = os.path.join(BASE, "work", "voice_audit_report.json")
os.makedirs(SUBS_DIR, exist_ok=True)


def load_audio_16k(path: str) -> np.ndarray:
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    cmd = [
        ff, "-v", "error", "-i", path,
        "-f", "f32le", "-acodec", "pcm_f32le", "-ac", "1", "-ar", "16000",
        "pipe:1",
    ]
    proc = subprocess.run(cmd, capture_output=True, check=True)
    return np.frombuffer(proc.stdout, dtype=np.float32)


def estimate_segment_f0(samples: np.ndarray, sr: int = 16000) -> float:
    """Fast autocorrelation-based median F0 (Hz) over voiced 40ms frames."""
    if len(samples) < int(sr * 0.08):
        return 0.0
    frame_len = int(sr * 0.04)  # 40ms
    hop = int(sr * 0.02)        # 20ms
    min_lag = int(sr / 340)     # 340 Hz max
    max_lag = int(sr / 75)      # 75 Hz min
    f0s = []
    # Sample at most 60 frames evenly across long segments for speed
    starts = list(range(0, len(samples) - frame_len, hop))
    if len(starts) > 60:
        step = len(starts) / 60.0
        starts = [starts[int(i * step)] for i in range(60)]
    for s in starts:
        frame = samples[s:s + frame_len]
        rms = float(np.sqrt(np.mean(frame * frame)))
        if rms < 0.015:
            continue
        frame = frame - np.mean(frame)
        # FFT-based autocorrelation
        nfft = 1 << (frame_len * 2 - 1).bit_length()
        spec = np.fft.rfft(frame, n=nfft)
        ac = np.fft.irfft(spec * np.conj(spec), n=nfft)[:max_lag + 1]
        if ac[0] <= 1e-9:
            continue
        ac = ac / ac[0]
        region = ac[min_lag:max_lag + 1]
        if len(region) == 0:
            continue
        peak_idx = int(np.argmax(region))
        peak_val = float(region[peak_idx])
        if peak_val >= 0.45:
            lag = min_lag + peak_idx
            f0s.append(sr / lag)
    if not f0s:
        return 0.0
    return float(np.median(f0s))


def cluster_two_voices(f0_list):
    """Simple 1D 2-means clustering on valid F0s -> returns threshold Hz."""
    valid = np.array([x for x in f0_list if 75 <= x <= 340], dtype=np.float32)
    if len(valid) < 4:
        return 170.0
    c_low = float(np.percentile(valid, 25))
    c_high = float(np.percentile(valid, 75))
    for _ in range(15):
        mid = 0.5 * (c_low + c_high)
        low_pts = valid[valid < mid]
        high_pts = valid[valid >= mid]
        if len(low_pts) == 0 or len(high_pts) == 0:
            break
        c_low = float(np.mean(low_pts))
        c_high = float(np.mean(high_pts))
    # Sanity clamp: male ~100-155, female ~185-270
    mid = 0.5 * (c_low + c_high)
    return float(np.clip(mid, 145.0, 195.0)), c_low, c_high


def build_initial_prompt(pid: str) -> str:
    pfile = os.path.join(PASSAGES_DIR, f"{pid}.json")
    terms = ["듀공북스님", "미니미니", "2027학년도 EBS 수능특강 독서"]
    if os.path.exists(pfile):
        d = json.load(open(pfile, encoding="utf-8"))
        if d.get("title"):
            terms.append(d["title"])
        for v in d.get("vocab", [])[:25]:
            w = v.get("word") or v.get("term") or ""
            w = re.sub(r"\(.*?\)", "", w).strip()
            if w:
                terms.append(w)
    return ", ".join(dict.fromkeys(terms))


# Role marker regexes
DAD_SAYING_RE = re.compile(r"(미니미니야|우리\s*딸|아빠가|아빠는|아빠도|아빠한테\s*물어|딸아)")
DAUGHTER_SAYING_RE = re.compile(r"(^|\s)(아빠[!?,.~\s]|아빠\b|어빠|듀공북스님|듀공복스님)")


def audit_segments(segments, duration: float):
    """Cross-check F0 gender (dad=male, daughter=female) vs textual role cues."""
    dad_f0_dad_cue = 0
    dad_f0_daughter_cue = 0
    daughter_f0_daughter_cue = 0
    daughter_f0_dad_cue = 0
    flagged = []

    quartiles = [{"dad_ok": 0, "dad_bad": 0, "dau_ok": 0, "dau_bad": 0} for _ in range(4)]

    for seg in segments:
        if seg["start"] < 3.8:
            continue
        txt = seg["text"]
        spk = seg["speaker"]  # 'dad' (male F0) or 'daughter' (female F0)
        q = min(3, int((seg["start"] / max(duration, 1.0)) * 4))

        has_dad_cue = bool(DAD_SAYING_RE.search(txt))
        # Exclude "아빠가/아빠는/아빠도" from daughter cue
        txt_no_dad_self = re.sub(r"아빠(가|는|도|의)", "", txt)
        has_dau_cue = bool(DAUGHTER_SAYING_RE.search(txt_no_dad_self))

        if spk == "dad":
            if has_dad_cue:
                dad_f0_dad_cue += 1
                quartiles[q]["dad_ok"] += 1
            if has_dau_cue and not has_dad_cue:
                dad_f0_daughter_cue += 1
                quartiles[q]["dad_bad"] += 1
                flagged.append({
                    "t": round(seg["start"], 1),
                    "f0": seg.get("f0", 0),
                    "pitch_spk": spk,
                    "issue": "MALE_PITCH_SAID_APPA",
                    "text": txt[:80],
                })
        else:
            if has_dau_cue:
                daughter_f0_daughter_cue += 1
                quartiles[q]["dau_ok"] += 1
            if has_dad_cue and not has_dau_cue:
                daughter_f0_dad_cue += 1
                quartiles[q]["dau_bad"] += 1
                flagged.append({
                    "t": round(seg["start"], 1),
                    "f0": seg.get("f0", 0),
                    "pitch_spk": spk,
                    "issue": "FEMALE_PITCH_SAID_MINIMINI_OR_APPA_SELF",
                    "text": txt[:80],
                })

    total_ok = dad_f0_dad_cue + daughter_f0_daughter_cue
    total_bad = dad_f0_daughter_cue + daughter_f0_dad_cue
    total_cues = total_ok + total_bad
    consistency = (total_ok / total_cues) if total_cues > 0 else 1.0

    # Check non-Korean ratio (detect accidental English/Chinese)
    all_text = " ".join(s["text"] for s in segments if s["start"] >= 3.8)
    ko_chars = len(re.findall(r"[가-힣]", all_text))
    lat_chars = len(re.findall(r"[A-Za-z]", all_text))
    cjk_chars = len(re.findall(r"[\u4e00-\u9fff]", all_text))
    ko_ratio = ko_chars / max(ko_chars + lat_chars + cjk_chars, 1)

    status = "PASS"
    if ko_ratio < 0.75:
        status = "FAIL_LANG"
    elif total_bad >= 3 or (total_cues >= 4 and consistency < 0.75):
        status = "FAIL_SWAP"
    elif total_bad >= 1:
        status = "WARN_CHECK"

    return {
        "status": status,
        "consistency": round(consistency, 3),
        "ok_cues": total_ok,
        "bad_cues": total_bad,
        "ko_ratio": round(ko_ratio, 3),
        "quartiles": quartiles,
        "flagged": flagged[:15],
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pids", nargs="*")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--model", default="small")
    ap.add_argument("--threads", type=int, default=7)
    ap.add_argument("--report", default=REPORT_PATH)
    ap.add_argument("--skip-existing", action="store_true")
    args = ap.parse_args()

    idx = json.load(open(os.path.join(BASE, "data", "index.json"), encoding="utf-8"))
    all_pids = [it["id"] for u in idx["units"] for it in u["items"]]
    targets = all_pids if args.all else args.pids
    if not targets:
        print("Specify pids or --all")
        sys.exit(1)

    # Load faster-whisper (no scipy/whisperx needed — uses native word_timestamps=True)
    from faster_whisper import WhisperModel
    t0 = time.time()
    model_name = args.model
    model_ref = model_name
    if model_name in ("large-v3-turbo", "turbo"):
        local_turbo = os.path.join(BASE, "work", "models", "large-v3-turbo")
        if not os.path.exists(os.path.join(local_turbo, "model.bin")):
            try:
                from huggingface_hub import snapshot_download
                print(f"Downloading large-v3-turbo to {local_turbo} (no symlinks)...", flush=True)
                os.makedirs(local_turbo, exist_ok=True)
                snapshot_download(
                    repo_id="mobiuslabsgmbh/faster-whisper-large-v3-turbo",
                    local_dir=local_turbo,
                    local_dir_use_symlinks=False,
                )
            except Exception as e:
                print(f"Turbo download failed ({e}), falling back to cached medium", flush=True)
                model_name = "medium"
                model_ref = "medium"
        if model_name != "medium":
            model_ref = local_turbo

    print(f"Loading faster-whisper model: {model_name} (cpu, int8, threads={args.threads})...", flush=True)
    model = WhisperModel(model_ref, device="cpu", compute_type="int8", cpu_threads=args.threads)
    print(f"Loaded {model_name} in {time.time() - t0:.1f}s", flush=True)

    # Load existing audit report
    report_path = args.report
    report = {}
    if os.path.exists(report_path):
        try:
            report = json.load(open(report_path, encoding="utf-8"))
        except Exception:
            report = {}

    for pid in targets:
        out_path = os.path.join(SUBS_DIR, f"{pid}_c300.json")
        if args.skip_existing and os.path.exists(out_path) and pid in report:
            print(f"[SKIP] {pid} already done ({report[pid]['audit']['status']})", flush=True)
            continue

        audio_path = os.path.join(AUDIO_DIR, f"{pid}_c300.m4a")
        if not os.path.exists(audio_path):
            print(f"[MISSING] {audio_path}", flush=True)
            continue

        st = time.time()
        print(f"\n=== [{pid}] Transcribing {os.path.basename(audio_path)} ===", flush=True)
        samples = load_audio_16k(audio_path)
        duration = len(samples) / 16000.0
        prompt = build_initial_prompt(pid)

        # Transcribe body (skipping signature intro handled via filtering < 3.6s)
        segs_iter, info = model.transcribe(
            audio_path,
            language="ko",
            beam_size=1,
            best_of=1,
            vad_filter=True,
            vad_parameters={"min_silence_duration_ms": 300},
            word_timestamps=True,
            initial_prompt=prompt,
            condition_on_previous_text=True,
        )

        raw_segs = []
        for s in segs_iter:
            txt = s.text.strip()
            if not txt or s.end <= 3.7:
                continue
            words = []
            if s.words:
                for w in s.words:
                    wt = w.word.strip()
                    if wt:
                        words.append({"w": wt, "s": round(w.start, 2), "e": round(w.end, 2)})
            raw_segs.append({
                "start": max(3.8, round(s.start, 2)),
                "end": round(s.end, 2),
                "text": txt,
                "fw_words": words,
            })
            if len(raw_segs) % 30 == 0:
                print(f"  [{pid}] progress: {s.end:.0f}s / {duration:.0f}s ({len(raw_segs)} segs, {time.time()-st:.0f}s elapsed)", flush=True)

        # Smooth faster-whisper word_timestamps + compute segment acoustic F0
        final_segs = []
        f0_values = []
        for rs in raw_segs:
            s_idx = int(rs["start"] * 16000)
            e_idx = int(rs["end"] * 16000)
            f0 = estimate_segment_f0(samples[s_idx:e_idx])
            f0_values.append(f0)

            words = []
            for w in rs["fw_words"]:
                ws = max(rs["start"], float(w["s"]))
                we = max(ws + 0.06, float(w["e"]))
                words.append({"w": w["w"], "s": round(ws, 2), "e": round(we, 2)})
            if not words:
                toks = rs["text"].split()
                dur = max(0.1, rs["end"] - rs["start"])
                for ti, tok in enumerate(toks):
                    words.append({
                        "w": tok,
                        "s": round(rs["start"] + dur * ti / len(toks), 2),
                        "e": round(rs["start"] + dur * (ti + 1) / len(toks), 2),
                    })

            final_segs.append({
                "start": rs["start"],
                "end": rs["end"],
                "text": rs["text"],
                "f0": round(f0, 1),
                "words": words,
            })

        # Cluster F0 into male (dad) vs female (daughter)
        thresh, c_low, c_high = cluster_two_voices(f0_values)
        prev_spk = "dad"
        for seg in final_segs:
            if seg["f0"] <= 0:
                seg["speaker"] = prev_spk
            else:
                seg["speaker"] = "dad" if seg["f0"] < thresh else "daughter"
                prev_spk = seg["speaker"]

        # Audit full-length speaker consistency!
        audit = audit_segments(final_segs, duration)

        # Prepend signature intro segments (0.0s - 2.5s)
        intro_segs = [
            {
                "speaker": "dad",
                "start": 0.0,
                "end": 1.25,
                "text": "듀공북스~!",
                "words": [{"w": "듀공북스~!", "s": 0.1, "e": 1.2}],
            },
            {
                "speaker": "daughter",
                "start": 1.25,
                "end": 2.5,
                "text": "미니미니~!",
                "words": [{"w": "미니미니~!", "s": 1.3, "e": 2.45}],
            },
        ]

        # Strip f0 from saved subtitle JSON to keep files lightweight
        clean_segs = intro_segs + [
            {
                "speaker": s["speaker"],
                "start": s["start"],
                "end": s["end"],
                "text": s["text"],
                "words": s["words"],
            }
            for s in final_segs
        ]

        sub_obj = {
            "id": pid,
            "version": "c300",
            "model": model_name,
            "duration": round(duration, 2),
            "segments": clean_segs,
        }
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(sub_obj, f, ensure_ascii=False, separators=(",", ":"))

        elapsed = time.time() - st
        report[pid] = {
            "duration_s": round(duration, 1),
            "elapsed_s": round(elapsed, 1),
            "segments": len(clean_segs),
            "f0_thresh": round(thresh, 1),
            "f0_male_mean": round(c_low, 1),
            "f0_female_mean": round(c_high, 1),
            "sub_bytes": os.path.getsize(out_path),
            "audit": audit,
        }
        with open(report_path, "w", encoding="utf-8") as f:
            json.dump(report, f, ensure_ascii=False, indent=2)

        print(
            f"[{pid}] DONE in {elapsed:.1f}s (audio {duration:.0f}s, {duration/max(elapsed,0.1):.1f}x RT) | "
            f"F0 M={c_low:.0f}Hz / F={c_high:.0f}Hz (thr={thresh:.0f}Hz) | "
            f"AUDIT={audit['status']} (ok={audit['ok_cues']}, bad={audit['bad_cues']}, ko={audit['ko_ratio']}) | "
            f"sub={os.path.getsize(out_path):,}B",
            flush=True,
        )
        if audit["flagged"]:
            for fl in audit["flagged"][:5]:
                print(f"   FLAG @{fl['t']}s ({fl['issue']}, f0={fl['f0']}Hz): {fl['text']}", flush=True)


if __name__ == "__main__":
    main()
