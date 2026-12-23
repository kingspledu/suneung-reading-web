"""
Batch OBS Studio Hardware QSV 15Mbps 60fps Recorder for Shorts S02 ~ S08.
Records BOTH:
  - <id>_veo_9x16_sq.mp4 (1080x1920, YouTube Shorts w/ giant 1:1 window)
  - <id>_veo_1x1.mp4     (1080x1080, Pure 1:1 SNS Square)

Reuses 1 OBS session per resolution (all 7 9:16 in 1 session, then all 7 1:1 in 1 session!)
to save ~2 minutes of OBS restart overhead, and builds a full visual verification grid!
"""
import json
import os
import subprocess
import sys
import time
import imageio_ffmpeg
import obsws_python as obs
from PIL import Image, ImageDraw

ROOT = r"C:\Users\고보민\.gemini\antigravity\scratch\suneung-reading-web"
OBS_EXE = r"C:\Program Files\obs-studio\bin\64bit\obs64.exe"
OBS_DIR = os.path.join(os.environ["APPDATA"], "obs-studio")
SHORTS_DIR = os.path.join(ROOT, "media", "youtube", "shorts")
BATCH_DIR = os.path.join(ROOT, "work", "veo_batch")
FF = imageio_ffmpeg.get_ffmpeg_exe()
os.makedirs(SHORTS_DIR, exist_ok=True)


def get_ws_cfg():
    cfg_path = os.path.join(OBS_DIR, "plugin_config", "obs-websocket", "config.json")
    cfg = json.load(open(cfg_path, encoding="utf-8"))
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
FilenameFormatting=sh_%CCYY%MM%DD_%hh%mm%ss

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
        "current_scene": "Shorts_Stage",
        "current_program_scene": "Shorts_Stage",
        "scene_order": [{"name": "Shorts_Stage"}],
        "name": scene_col,
        "sources": [
            {
                "prev_ver": 520159232,
                "name": "Shorts_Stage",
                "uuid": "22222222-2222-3333-4444-555555555501",
                "id": "scene",
                "versioned_id": "scene",
                "settings": {
                    "id_counter": 2,
                    "custom_size": False,
                    "items": [
                        {
                            "name": "ShortsBrowser",
                            "source_uuid": "22222222-2222-3333-4444-555555555502",
                            "visible": True, "locked": False, "rot": 0.0,
                            "pos": {"x": 0.0, "y": 0.0}, "scale": {"x": 1.0, "y": 1.0},
                            "bounds_type": 0, "bounds_align": 0, "bounds": {"x": 0.0, "y": 0.0},
                            "crop_left": 0, "crop_top": 0, "crop_right": 0, "crop_bottom": 0,
                            "id": 1, "align": 5,
                        }
                    ],
                },
                "mixers": 0, "sync": 0, "flags": 0, "volume": 1.0, "balance": 0.5, "enabled": True, "muted": False,
            },
            {
                "prev_ver": 520159232,
                "name": "ShortsBrowser",
                "uuid": "22222222-2222-3333-4444-555555555502",
                "id": "browser_source",
                "versioned_id": "browser_source",
                "settings": {
                    "url": url, "width": w, "height": h, "fps": 60, "fps_custom": True,
                    "reroute_audio": True, "shutdown": True, "restart_when_active": True,
                },
                "mixers": 255, "sync": 0, "flags": 0, "volume": 1.0, "balance": 0.5, "enabled": True, "muted": False,
            },
        ],
    }
    with open(os.path.join(scenes_dir, f"{scene_col}.json"), "w", encoding="utf-8") as f:
        json.dump(scene_json, f, indent=2)


def record_all_for_mode(cfg_list, mode: str, w: int, h: int, suffix: str):
    prof_name = f"Shorts_{w}x{h}_60"
    scene_col = f"DugongMini_Shorts_{mode}"
    first_url = f"http://127.0.0.1:8765/shorts_veo_stage.html?id={cfg_list[0]['id']}&mode={mode}&delay=1500"
    port, pwd = get_ws_cfg()

    subprocess.run(["taskkill", "/F", "/IM", "obs64.exe"], capture_output=True)
    time.sleep(1.5)
    setup_profile(prof_name, w, h)
    setup_scene(scene_col, first_url, w, h)

    print(f"\n=== Launching OBS ({w}x{h}@60fps) for {len(cfg_list)} Shorts ({mode}) ===", flush=True)
    proc = subprocess.Popen(
        [OBS_EXE, "--profile", prof_name, "--collection", scene_col, "--minimize-to-tray", "--disable-updater"],
        cwd=os.path.dirname(OBS_EXE),
    )

    cl = None
    for _ in range(35):
        time.sleep(1.0)
        try:
            cl = obs.ReqClient(host="127.0.0.1", port=port, password=pwd, timeout=3)
            break
        except Exception:
            pass
    if not cl:
        proc.terminate()
        raise RuntimeError("Failed to connect to OBS WebSocket!")

    outputs = []
    try:
        for idx, cfg in enumerate(cfg_list):
            sid = cfg["id"]
            dur = float(cfg["dur"])
            out_name = f"{sid}_{suffix}.mp4"
            url = f"http://127.0.0.1:8765/shorts_veo_stage.html?id={sid}&mode={mode}&delay=1500&t={int(time.time())}"
            cl.set_input_settings("ShortsBrowser", {"url": url}, True)
            time.sleep(0.45)
            cl.start_record()
            print(f"[{mode}] ({idx+1}/{len(cfg_list)}) Recording {out_name} ({dur+1.8:.1f}s)...", flush=True)
            time.sleep(dur + 1.8)
            resp = cl.stop_record()
            rec_file = getattr(resp, "output_path", None)
            time.sleep(2.2)

            if not rec_file or not os.path.exists(rec_file):
                cands = sorted(
                    [os.path.join(SHORTS_DIR, f) for f in os.listdir(SHORTS_DIR) if f.startswith("sh_") and f.endswith(".mp4")],
                    key=os.path.getmtime, reverse=True,
                )
                rec_file = cands[0]

            dst = os.path.join(SHORTS_DIR, out_name)
            subprocess.run([
                FF, "-y", "-ss", "1.35", "-t", f"{dur:.2f}", "-i", rec_file,
                "-c", "copy", "-movflags", "+faststart", dst
            ], capture_output=True)
            try:
                os.remove(rec_file)
            except OSError:
                pass

            mb = os.path.getsize(dst) / (1024 * 1024)
            vr = subprocess.run([FF, "-i", dst, "-af", "volumedetect", "-f", "null", "NUL"], capture_output=True, text=True)
            mv = next((l.strip() for l in vr.stderr.splitlines() if "mean_volume" in l), "")
            print(f"  SAVED {out_name} ({mb:.1f} MB) | {mv}", flush=True)
            outputs.append((sid, dst))
    finally:
        try:
            cl.disconnect()
        except Exception:
            pass
        subprocess.run(["taskkill", "/F", "/IM", "obs64.exe"], capture_output=True)
        time.sleep(1.5)
    return outputs


def main():
    only_mode = sys.argv[1] if len(sys.argv) > 1 else "both"
    all_cfg = json.load(open(os.path.join(BATCH_DIR, "shorts_config.json"), encoding="utf-8"))
    cfg_list = list(all_cfg.values())

    outs_916 = []
    outs_1x1 = []
    if only_mode in ("both", "9x16"):
        outs_916 = record_all_for_mode(cfg_list, "9x16", 1080, 1920, "veo_9x16_sq")
    if only_mode in ("both", "1x1"):
        outs_1x1 = record_all_for_mode(cfg_list, "1x1", 1080, 1080, "veo_1x1")

    # Build visual verification contact sheet for 9x16 Shorts (7 Shorts x 2 frames @5s, @28s)
    if outs_916:
        tw, th = 270, 480
        grid = Image.new("RGB", (tw * 7, th * 2), (5, 7, 14))
        draw = ImageDraw.Draw(grid)
        for col, (sid, path_mp4) in enumerate(outs_916):
            for row, ts in enumerate([5.0, 28.0]):
                tmp = os.path.join(BATCH_DIR, f"_chk_{col}_{row}.jpg")
                subprocess.run([FF, "-y", "-ss", str(ts), "-i", path_mp4, "-frames:v", "1", "-q:v", "3", tmp], capture_output=True)
                grid.paste(Image.open(tmp).resize((tw, th), Image.Resampling.LANCZOS), (col * tw, row * th))
                draw.rectangle([col * tw + 4, row * th + 4, col * tw + 150, row * th + 26], fill=(0, 0, 0))
                draw.text((col * tw + 8, row * th + 8), f"{sid[:3]} @{ts:.0f}s", fill=(255, 238, 0))
                os.remove(tmp)
        grid.save(os.path.join(BATCH_DIR, "verify_s02_s08_9x16_grid.jpg"), quality=90)
        print("Saved verification grid: verify_s02_s08_9x16_grid.jpg", flush=True)


if __name__ == "__main__":
    main()
