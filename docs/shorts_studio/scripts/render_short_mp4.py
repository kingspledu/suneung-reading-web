"""
Render any Shorts Kinetic Studio episode into a YouTube Shorts-ready 1080x1920 MP4
with exact synced audio + synthesized pop/chime SFX (zero OBS required!).

Usage:
  python work/shorts_pipeline/render_short_mp4.py s03_p011_logic_husserl
"""
import argparse
import json
import math
import os
import struct
import subprocess
import tempfile
import time
import wave
import imageio_ffmpeg
from playwright.sync_api import sync_playwright

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
JSON_DIR = os.path.join(ROOT, "data", "shorts_hooks")
AUDIO_DIR = os.path.join(ROOT, "media", "audio", "shorts_hooks")
OUT_DIR = os.path.join(ROOT, "media", "youtube", "shorts")
os.makedirs(OUT_DIR, exist_ok=True)


def synth_sfx_wav(wav_path, total_sec, events, sr=44100):
    """Synthesize crisp pop + sparkle-ding chime SFX matching shorts_kinetic_studio.js."""
    n_samples = int(total_sec * sr) + sr
    buf = [0.0] * n_samples

    def add_tone(t0, dur, f_start, f_end, amp):
        i0 = int(t0 * sr)
        n = int(dur * sr)
        phase = 0.0
        for k in range(n):
            idx = i0 + k
            if 0 <= idx < n_samples:
                p = k / max(1, n)
                freq = f_start * ((f_end / f_start) ** p)
                phase += 2.0 * math.pi * freq / sr
                env = min(1.0, k / (0.01 * sr)) * ((1.0 - p) ** 2.2)
                buf[idx] += math.sin(phase) * amp * env

    for t, kind in events:
        if kind == "pop":
            add_tone(t, 0.11, 360.0, 780.0, 0.22)
        elif kind == "cta":
            add_tone(t, 0.14, 220.0, 640.0, 0.26)
            add_tone(t + 0.06, 0.42, 1046.5, 1046.5, 0.20)
            add_tone(t + 0.13, 0.42, 1567.98, 1567.98, 0.20)

    with wave.open(wav_path, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        frames = bytearray()
        for s in buf:
            v = max(-1.0, min(1.0, s))
            frames += struct.pack("<h", int(v * 32767))
        wf.writeframes(bytes(frames))


def render_episode(sid, port=8765):
    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
    jpath = os.path.join(JSON_DIR, f"{sid}.json")
    apath = os.path.join(AUDIO_DIR, f"{sid}.m4a")
    with open(jpath, "r", encoding="utf-8") as f:
        data = json.load(f)

    audio_dur = float(data["duration"])
    all_words = [w for s in data["segments"] for w in s.get("words", [])]
    dialogue_end = all_words[-1]["end"] if all_words else audio_dur
    total_dur = max(audio_dur, dialogue_end) + 3.0 + 2.4  # +3.0s glide + 2.4s kinetic hold

    # Collect SFX timestamps (hook pop, cta_bridge entry chime, glide pop, landing chime)
    sfx_events = [(0.25, "pop")]
    for g in data.get("graphics", []):
        if g.get("type") == "cta_bridge":
            sfx_events.append((float(g["start"]), "cta"))
    sfx_events.append((dialogue_end + 0.06, "pop"))
    sfx_events.append((dialogue_end + 3.0, "cta"))

    tmp_dir = tempfile.mkdtemp(prefix=f"render_{sid}_")
    sfx_wav = os.path.join(tmp_dir, "sfx.wav")
    synth_sfx_wav(sfx_wav, total_dur + 1.0, sfx_events)

    url = f"http://127.0.0.1:{port}/shorts_kinetic_studio.html?script=data/shorts_hooks/{sid}.json&obs=1"
    print(f"[1/3] Recording {sid} ({total_dur:.2f}s) at 1080x1920 via Playwright...")

    raw_webm = None
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        # Native 1080x1920 viewport + CSS zoom=2 -> 100% full-frame crisp 1080x1920 with exact 540x960 proportions!
        context = browser.new_context(
            viewport={"width": 1080, "height": 1920},
            device_scale_factor=1,
            record_video_dir=tmp_dir,
            record_video_size={"width": 1080, "height": 1920},
        )
        page = context.new_page()
        page.goto(url, wait_until="networkidle")
        page.evaluate("""() => {
            const st = document.getElementById('shortsStage');
            st.style.position = 'fixed';
            st.style.top = '0';
            st.style.left = '0';
            st.style.width = '540px';
            st.style.height = '960px';
            st.style.transformOrigin = 'top left';
            st.style.transform = 'scale(2)';
            return document.fonts.ready;
        }""")
        time.sleep(0.8)

        # Record start offset in webm, then trigger playback cleanly via Spacebar (muted in headless; we mux lossless m4a + SFX)
        t_rec_start = time.monotonic()
        page.keyboard.press("Space")

        # Wait exact total_dur + 0.2s tail
        time.sleep(total_dur + 0.25)

        raw_webm = page.video.path()
        context.close()
        browser.close()

    # Probe raw_webm duration to trim the exact pre-play setup lead-in!
    probe = subprocess.run([ffmpeg_exe, "-i", raw_webm], capture_output=True, text=True, encoding="utf-8", errors="ignore")
    import re
    m = re.search(r"Duration:\s*(\d+):(\d+):(\d+\.\d+)", probe.stderr)
    webm_dur = (int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3))) if m else (total_dur + 1.0)
    trim_lead = max(0.0, webm_dur - (total_dur + 0.25))
    print(f"[2/3] Raw WebM: {webm_dur:.2f}s -> trimming {trim_lead:.2f}s setup lead-in, muxing audio + SFX...")

    out_mp4 = os.path.join(OUT_DIR, f"{sid}_kinetic_1080x1920.mp4")
    # Mix voice (.m4a padded with silence to total_dur) + synthesized SFX (.wav) and encode crisp H.264 60fps MP4
    fc = (
        f"[1:a]apad=whole_dur={total_dur:.3f}[voice];"
        f"[2:a]volume=0.75[sfx];"
        f"[voice][sfx]amix=inputs=2:duration=first:dropout_transition=0:normalize=0[aout]"
    )
    cmd = [
        ffmpeg_exe, "-y",
        "-ss", f"{trim_lead:.3f}",
        "-i", raw_webm,
        "-i", apath,
        "-i", sfx_wav,
        "-filter_complex", fc,
        "-map", "0:v:0",
        "-map", "[aout]",
        "-t", f"{total_dur:.3f}",
        "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-r", "30",
        "-c:a", "aac", "-b:a", "192k",
        "-movflags", "+faststart",
        out_mp4
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print(f"[3/3] Saved MP4: {out_mp4} ({os.path.getsize(out_mp4) // 1024} KB)")

    # Extract 6-frame visual inspection contact sheet (0.5s, 5s, 12s, 21s, 26s, 29s)
    grid_path = os.path.join(tmp_dir, f"{sid}_verify_grid.jpg")
    # Use 6 evenly spaced timestamps across total_dur
    vf = f"fps=6/{total_dur:.2f},scale=360:-1,tile=3x2"
    subprocess.run(
        [ffmpeg_exe, "-y", "-i", out_mp4, "-vf", vf, "-frames:v", "1", grid_path],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
    )
    print(f"VERIFY GRID: {grid_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("sid", default="s03_p011_logic_husserl", nargs="?")
    args = parser.parse_args()
    render_episode(args.sid)
