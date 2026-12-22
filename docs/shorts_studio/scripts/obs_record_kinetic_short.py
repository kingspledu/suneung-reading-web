"""
OBS Studio Hardware QSV 60fps Recorder for 3D Chibi Kinetic Shorts Studio
Records exact 1080x1920 60fps MP4 directly from shorts_kinetic_studio.html?obs=1&autoplay=1&delay=1500
with Browser Source reroute_audio=true (zero desktop/mic leak, exact 1:1 Studio Preview proportions!).

Usage:
  python work/shorts_pipeline/obs_record_kinetic_short.py s03_p011_logic_husserl
"""
import argparse
import json
import os
import subprocess
import time
import imageio_ffmpeg
import obsws_python as obs
from PIL import Image, ImageDraw

ROOT = r"C:\Users\고보민\.gemini\antigravity\scratch\suneung-reading-web"
OBS_EXE = r"C:\Program Files\obs-studio\bin\64bit\obs64.exe"
OBS_DIR = os.path.join(os.environ["APPDATA"], "obs-studio")
JSON_DIR = os.path.join(ROOT, "data", "shorts_hooks")
SHORTS_DIR = os.path.join(ROOT, "media", "youtube", "shorts")
VERIFY_DIR = os.path.join(ROOT, "work", "obs_verify")
FF = imageio_ffmpeg.get_ffmpeg_exe()
os.makedirs(SHORTS_DIR, exist_ok=True)
os.makedirs(VERIFY_DIR, exist_ok=True)


def get_ws_cfg():
    cfg_path = os.path.join(OBS_DIR, "plugin_config", "obs-websocket", "config.json")
    with open(cfg_path, encoding="utf-8") as f:
        cfg = json.load(f)
    cfg["server_enabled"] = True
    cfg["alerts_enabled"] = False
    with open(cfg_path, "w", encoding="utf-8") as f:
        json.dump(cfg, f, indent=4)
    return cfg.get("server_port", 4455), cfg.get("server_password", "")


def setup_profile(prof_name: str, w: int, h: int):
    prof_dir = os.path.join(OBS_DIR, "basic", "profiles", prof_name)
    os.makedirs(prof_dir, exist_ok=True)
    rec_path = SHORTS_DIR.replace("\\", "/")
    basic_ini = f"""[General]
Name={prof_name}

[Video]
BaseCX={w}
BaseCY={h}
OutputCX={w}
OutputCY={h}
FPSType=0
FPSCommon=60
ScaleType=lanczos
ColorFormat=NV12
ColorSpace=709
ColorRange=Partial

[Audio]
SampleRate=48000
ChannelSetup=Stereo

[Output]
Mode=Advanced
FilenameFormatting=kin_%CCYY%MM%DD_%hh%mm%ss

[AdvOut]
ApplyServiceSettings=false
UseRescale=false
TrackIndex=1
Encoder=obs_qsv11_v2
RecType=Standard
RecFilePath={rec_path}
RecFormat2=hybrid_mp4
RecUseRescale=false
RecTracks=1
RecEncoder=obs_qsv11_v2
RecAudioEncoder=ffmpeg_aac
Track1Bitrate=256
Track1Name=Shorts_Stereo
"""
    with open(os.path.join(prof_dir, "basic.ini"), "w", encoding="utf-8") as f:
        f.write(basic_ini)
    enc_cfg = {
        "rate_control": "CBR",
        "bitrate": 15000,
        "keyint_sec": 2,
        "target_usage": "TU4",
        "profile": "high",
        "bframes": 2,
    }
    with open(os.path.join(prof_dir, "recordEncoder.json"), "w", encoding="utf-8") as f:
        json.dump(enc_cfg, f, indent=2)


def setup_scene(scene_col: str, url: str, w: int, h: int):
    scenes_dir = os.path.join(OBS_DIR, "basic", "scenes")
    os.makedirs(scenes_dir, exist_ok=True)
    scene_json = {
        "DesktopAudioDevice1": None,
        "AuxAudioDevice1": None,
        "current_scene": "Kinetic_Shorts_Stage",
        "current_program_scene": "Kinetic_Shorts_Stage",
        "scene_order": [{"name": "Kinetic_Shorts_Stage"}],
        "name": scene_col,
        "sources": [
            {
                "prev_ver": 520159232,
                "name": "Kinetic_Shorts_Stage",
                "uuid": "33333333-2222-3333-4444-555555555501",
                "id": "scene",
                "versioned_id": "scene",
                "settings": {
                    "id_counter": 2,
                    "custom_size": False,
                    "items": [
                        {
                            "name": "KineticBrowser",
                            "source_uuid": "33333333-2222-3333-4444-555555555502",
                            "visible": True,
                            "locked": False,
                            "rot": 0.0,
                            "pos": {"x": 0.0, "y": 0.0},
                            "scale": {"x": 1.0, "y": 1.0},
                            "bounds_type": 0,
                            "bounds_align": 0,
                            "bounds": {"x": 0.0, "y": 0.0},
                            "crop_left": 0, "crop_top": 0, "crop_right": 0, "crop_bottom": 0,
                            "id": 1,
                            "align": 5,
                        }
                    ],
                },
                "mixers": 0,
                "sync": 0,
                "flags": 0,
                "volume": 1.0,
                "balance": 0.5,
                "enabled": True,
                "muted": False,
            },
            {
                "prev_ver": 520159232,
                "name": "KineticBrowser",
                "uuid": "33333333-2222-3333-4444-555555555502",
                "id": "browser_source",
                "versioned_id": "browser_source",
                "settings": {
                    "url": url,
                    "width": w,
                    "height": h,
                    "fps": 60,
                    "fps_custom": True,
                    "reroute_audio": True,
                    "shutdown": True,
                    "restart_when_active": True,
                },
                "mixers": 255,
                "sync": 0,
                "flags": 0,
                "volume": 1.0,
                "balance": 0.5,
                "enabled": True,
                "muted": False,
            },
        ],
    }
    with open(os.path.join(scenes_dir, f"{scene_col}.json"), "w", encoding="utf-8") as f:
        json.dump(scene_json, f, indent=2)


def record_short(sid: str, port_http: int = 8765):
    jpath = os.path.join(JSON_DIR, f"{sid}.json")
    with open(jpath, "r", encoding="utf-8") as f:
        data = json.load(f)

    audio_dur = float(data["duration"])
    all_words = [w for s in data["segments"] for w in s.get("words", [])]
    dialogue_end = all_words[-1]["end"] if all_words else audio_dur
    total_dur = max(audio_dur, dialogue_end) + 3.0 + 2.4  # +3.0s glide + 2.4s kinetic hold

    w, h = 1080, 1920
    prof_name = "Shorts_1080x1920_60"
    scene_col = "DugongMini_Kinetic_Shorts"
    delay_ms = 1500
    url = f"http://127.0.0.1:{port_http}/shorts_kinetic_studio.html?script=data/shorts_hooks/{sid}.json&obs=1&autoplay=1&delay={delay_ms}"
    ws_port, ws_pwd = get_ws_cfg()

    subprocess.run(["taskkill", "/F", "/IM", "obs64.exe"], capture_output=True)
    time.sleep(1.2)

    setup_profile(prof_name, w, h)
    setup_scene(scene_col, url, w, h)

    # Clear OBS crash sentinel so it never pauses on Safe Mode dialog
    sentinel_dir = os.path.join(OBS_DIR, ".sentinel")
    if os.path.isdir(sentinel_dir):
        for fn in os.listdir(sentinel_dir):
            try:
                os.remove(os.path.join(sentinel_dir, fn))
            except OSError:
                pass

    print(f"[OBS] Launching OBS Studio ({w}x{h}@60fps QSV) for {sid} ({total_dur:.2f}s)...", flush=True)
    proc = subprocess.Popen(
        [OBS_EXE, "--profile", prof_name, "--collection", scene_col, "--minimize-to-tray", "--disable-updater", "--disable-shutdown-check"],
        cwd=os.path.dirname(OBS_EXE),
    )

    cl = None
    for _ in range(30):
        time.sleep(1.0)
        try:
            cl = obs.ReqClient(host="127.0.0.1", port=ws_port, password=ws_pwd, timeout=3)
            break
        except Exception:
            pass
    if not cl:
        proc.terminate()
        raise RuntimeError("Failed to connect to OBS WebSocket!")

    # Refresh browser source nocache, start recording immediately, record full delay + total_dur + 0.5s buffer
    cl.press_input_properties_button("KineticBrowser", "refreshnocache")
    time.sleep(0.35)
    cl.start_record()
    rec_wait = (delay_ms / 1000.0) + total_dur + 3.0
    print(f"[OBS] Recording {rec_wait:.1f}s...", flush=True)
    time.sleep(rec_wait)
    resp = cl.stop_record()
    rec_file = getattr(resp, "output_path", None)
    time.sleep(2.5)
    cl.disconnect()
    subprocess.run(["taskkill", "/F", "/IM", "obs64.exe"], capture_output=True)
    time.sleep(1.2)

    if not rec_file or not os.path.exists(rec_file):
        cands = sorted(
            [os.path.join(SHORTS_DIR, f) for f in os.listdir(SHORTS_DIR) if f.startswith("kin_") and f.endswith(".mp4")],
            key=os.path.getmtime,
            reverse=True,
        )
        if not cands:
            raise RuntimeError("No OBS recording file found!")
        rec_file = cands[0]

    # Trim initial 1.45s delay cleanly so audio & motion start right at 0.0s!
    out_mp4 = os.path.join(SHORTS_DIR, f"{sid}_obs_1080x1920_60fps.mp4")
    subprocess.run([
        FF, "-y", "-ss", "1.45", "-t", f"{total_dur + 0.15:.2f}", "-i", rec_file,
        "-c", "copy", "-movflags", "+faststart", out_mp4
    ], check=True, capture_output=True)
    try:
        os.remove(rec_file)
    except OSError:
        pass

    mb = os.path.getsize(out_mp4) / (1024 * 1024)
    print(f"[OBS] SAVED: {out_mp4} ({mb:.2f} MB)", flush=True)

    # Audio loudness audit
    vr = subprocess.run([FF, "-i", out_mp4, "-af", "volumedetect", "-f", "null", "NUL"], capture_output=True, text=True, encoding="utf-8", errors="ignore")
    for line in vr.stderr.splitlines():
        if "mean_volume" in line or "max_volume" in line or "Duration:" in line:
            print("  AUDIT:", line.strip(), flush=True)

    # Extract 6-frame verification grid
    grid_path = os.path.join(VERIFY_DIR, f"{sid}_obs_verify_6frames.jpg")
    ts_list = [1.5, 6.0, 12.0, 18.0, 23.0, total_dur - 1.0]
    tw, th = 320, 568
    g = Image.new("RGB", (tw * 3, th * 2), (10, 12, 18))
    draw = ImageDraw.Draw(g)
    for i, ts in enumerate(ts_list):
        tmp_jpg = os.path.join(VERIFY_DIR, f"_tmp_{i}.jpg")
        subprocess.run([FF, "-y", "-ss", f"{ts:.2f}", "-i", out_mp4, "-frames:v", "1", "-q:v", "3", tmp_jpg], capture_output=True)
        if os.path.exists(tmp_jpg):
            col, row = i % 3, i // 3
            g.paste(Image.open(tmp_jpg).resize((tw, th), Image.Resampling.LANCZOS), (col * tw, row * th))
            draw.rectangle([col * tw + 6, row * th + 6, col * tw + 135, row * th + 28], fill=(0, 0, 0))
            draw.text((col * tw + 12, row * th + 10), f"OBS 60fps t={ts:.1f}s", fill=(255, 230, 0))
            os.remove(tmp_jpg)
    g.save(grid_path, quality=92)
    print(f"[OBS] VERIFY GRID: {grid_path}", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("sid", default="s03_p011_logic_husserl", nargs="?")
    args = parser.parse_args()
    record_short(args.sid)
