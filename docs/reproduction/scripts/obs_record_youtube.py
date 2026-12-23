"""
Automated Background OBS Studio 1080p60 YouTube Recorder
- Creates isolated OBS Profile 'YouTube_1080p60' (1920x1080, 60fps, QSV H.264 15Mbps, AAC 48kHz 256kbps, hybrid_mp4)
- Creates isolated Scene Collection 'DugongMini_YT' with Browser Source (reroute_audio=true, zero desktop/mic leak!)
- Enables obs-websocket (port 4455)
- Launches obs64.exe minimized to tray (--minimize-to-tray), records cleanly via obsws_python, stops cleanly, and verifies output!

Usage:
  python work/obs_record_youtube.py --id p009_sq3r --duration 12 --out-name p009_sq3r_smoke.mp4
  python work/obs_record_youtube.py --id p009_sq3r --duration 724 --out-name p009_sq3r_youtube_1080p60.mp4
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import time

import obsws_python as obs

ROOT = r"C:\Users\고보민\.gemini\antigravity\scratch\suneung-reading-web"
OBS_EXE = r"C:\Program Files\obs-studio\bin\64bit\obs64.exe"
OBS_DIR = os.path.join(os.environ["APPDATA"], "obs-studio")
YT_OUT_DIR = os.path.join(ROOT, "media", "youtube")
os.makedirs(YT_OUT_DIR, exist_ok=True)


def setup_obs_websocket():
    cfg_path = os.path.join(OBS_DIR, "plugin_config", "obs-websocket", "config.json")
    os.makedirs(os.path.dirname(cfg_path), exist_ok=True)
    if os.path.exists(cfg_path):
        cfg = json.load(open(cfg_path, encoding="utf-8"))
    else:
        cfg = {"alerts_enabled": False, "auth_required": True, "first_load": False, "server_password": "CR0Y2wyCdaOVB68y", "server_port": 4455}
    cfg["server_enabled"] = True
    cfg["alerts_enabled"] = False
    with open(cfg_path, "w", encoding="utf-8") as f:
        json.dump(cfg, f, indent=4)
    return cfg.get("server_port", 4455), cfg.get("server_password", "")


def setup_obs_profile():
    prof_dir = os.path.join(OBS_DIR, "basic", "profiles", "YouTube_1080p60")
    os.makedirs(prof_dir, exist_ok=True)
    rec_path_escaped = YT_OUT_DIR.replace("\\", "/")

    basic_ini = f"""[General]
Name=YouTube_1080p60

[Video]
BaseCX=1920
BaseCY=1080
OutputCX=1920
OutputCY=1080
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
FilenameFormatting=yt_%CCYY%MM%DD_%hh%mm%ss

[AdvOut]
ApplyServiceSettings=false
UseRescale=false
TrackIndex=1
Encoder=obs_qsv11_v2
RecType=Standard
RecFilePath={rec_path_escaped}
RecFormat2=hybrid_mp4
RecUseRescale=false
RecTracks=1
RecEncoder=obs_qsv11_v2
RecAudioEncoder=ffmpeg_aac
Track1Bitrate=256
Track1Name=YouTube_Stereo
"""
    with open(os.path.join(prof_dir, "basic.ini"), "w", encoding="utf-8") as f:
        f.write(basic_ini)

    # QSV H.264 high-quality YouTube 1080p60 encoder config (15 Mbps CBR / TU4 balanced-quality)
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


def setup_obs_scene(passage_id: str):
    scenes_dir = os.path.join(OBS_DIR, "basic", "scenes")
    os.makedirs(scenes_dir, exist_ok=True)
    url = f"http://127.0.0.1:8765/youtube_stage.html?id={passage_id}&autoplay=1&delay=2000"

    scene_json = {
        "DesktopAudioDevice1": None,
        "AuxAudioDevice1": None,
        "current_scene": "YT_Stage",
        "current_program_scene": "YT_Stage",
        "scene_order": [{"name": "YT_Stage"}],
        "name": "DugongMini_YT",
        "sources": [
            {
                "prev_ver": 520159232,
                "name": "YT_Stage",
                "uuid": "11111111-2222-3333-4444-555555555501",
                "id": "scene",
                "versioned_id": "scene",
                "settings": {
                    "id_counter": 2,
                    "custom_size": False,
                    "items": [
                        {
                            "name": "YT_Browser",
                            "source_uuid": "11111111-2222-3333-4444-555555555502",
                            "visible": True,
                            "locked": False,
                            "rot": 0.0,
                            "pos": {"x": 0.0, "y": 0.0},
                            "scale": {"x": 1.0, "y": 1.0},
                            "align": 5,
                            "bounds_type": 0,
                            "bounds_align": 0,
                            "bounds": {"x": 0.0, "y": 0.0},
                            "crop_left": 0,
                            "crop_top": 0,
                            "crop_right": 0,
                            "crop_bottom": 0,
                            "id": 1,
                            "group_item_backup": False,
                            "scale_filter": "disable",
                            "blend_method": "default",
                            "blend_type": "normal",
                            "show_transition": {"duration": 0},
                            "hide_transition": {"duration": 0},
                            "private_settings": {},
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
                "push-to-mute": False,
                "push-to-mute-delay": 0,
                "push-to-talk": False,
                "push-to-talk-delay": 0,
                "hotkeys": {},
                "deinterlace_mode": 0,
                "deinterlace_field_order": 0,
                "monitoring_type": 0,
                "private_settings": {},
            },
            {
                "prev_ver": 520159232,
                "name": "YT_Browser",
                "uuid": "11111111-2222-3333-4444-555555555502",
                "id": "browser_source",
                "versioned_id": "browser_source",
                "settings": {
                    "url": "about:blank",
                    "width": 1920,
                    "height": 1080,
                    "fps": 60,
                    "fps_custom": True,
                    "reroute_audio": True,
                    "shutdown": True,
                    "restart_when_active": True,
                    "webpage_control_level": 2,
                },
                "mixers": 255,
                "sync": 0,
                "flags": 0,
                "volume": 1.0,
                "balance": 0.5,
                "enabled": True,
                "muted": False,
                "push-to-mute": False,
                "push-to-mute-delay": 0,
                "push-to-talk": False,
                "push-to-talk-delay": 0,
                "hotkeys": {},
                "deinterlace_mode": 0,
                "deinterlace_field_order": 0,
                "monitoring_type": 0,
                "private_settings": {},
            },
        ],
        "groups": [],
        "quick_transitions": [],
        "transitions": [],
        "saved_projectors": [],
        "current_transition": "Fade",
        "transition_duration": 300,
        "preview_locked": False,
        "scaling_enabled": False,
        "scaling_level": 0,
        "scaling_off_x": 0.0,
        "scaling_off_y": 0.0,
        "modules": {},
    }
    with open(os.path.join(scenes_dir, "DugongMini_YT.json"), "w", encoding="utf-8") as f:
        json.dump(scene_json, f, indent=2)
    return url


def connect_obs_ws(port: int, password: str, timeout_s: int = 45):
    t0 = time.time()
    last_err = None
    while time.time() - t0 < timeout_s:
        try:
            cl = obs.ReqClient(host="127.0.0.1", port=port, password=password, timeout=5)
            ver = cl.get_version()
            return cl, ver
        except Exception as e:
            last_err = e
            time.sleep(1.5)
    raise RuntimeError(f"Could not connect to OBS WebSocket on port {port}: {last_err}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--id", default="p009_sq3r")
    ap.add_argument("--duration", type=int, default=12)
    ap.add_argument("--out-name", default="p009_sq3r_smoke.mp4")
    args = ap.parse_args()

    # Make sure no stale obs64 is running
    subprocess.run(["taskkill", "/IM", "obs64.exe", "/F"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.0)

    port, password = setup_obs_websocket()
    setup_obs_profile()
    url = setup_obs_scene(args.id)
    print(f"Configured OBS Profile 'YouTube_1080p60' & Scene 'DugongMini_YT' -> {url}")

    # Launch OBS completely minimized to tray in background
    obs_cwd = os.path.dirname(OBS_EXE)
    proc = subprocess.Popen(
        [
            OBS_EXE,
            "--profile", "YouTube_1080p60",
            "--collection", "DugongMini_YT",
            "--scene", "YT_Stage",
            "--minimize-to-tray",
            "--disable-updater",
            "--multi",
        ],
        cwd=obs_cwd,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    print(f"Launched OBS in background (PID={proc.pid}), connecting to WebSocket :{port}...")

    cl, ver = connect_obs_ws(port, password, timeout_s=45)
    print(f"Connected to OBS {ver.obs_version} (WS {ver.obs_web_socket_version})")
    time.sleep(1.5)

    # Start recording FIRST and wait until QSV encoder is actively writing frames!
    cl.set_input_settings("YT_Browser", {"url": "about:blank"}, True)
    time.sleep(0.5)
    cl.start_record()
    for _ in range(30):
        st = cl.get_record_status()
        if st.output_active and st.output_bytes > 50000:
            break
        time.sleep(0.3)
    time.sleep(0.5)
    # NOW load the stage URL so 100% of the intro title + "듀공북스~! 미니미니~!" is captured!
    cl.set_input_settings("YT_Browser", {"url": url}, True)
    print(f"ENCODER ACTIVE & RECORDING STARTED! Recording for {args.duration}s in background...")

    t_start = time.time()
    while True:
        elapsed = time.time() - t_start
        if elapsed >= args.duration:
            break
        if int(elapsed) > 0 and int(elapsed) % 60 == 0:
            st = cl.get_record_status()
            print(f"  [{int(elapsed)}s / {args.duration}s] active={st.output_active} bytes={st.output_bytes:,}")
            time.sleep(1.1)
        else:
            time.sleep(0.5)

    res = cl.stop_record()
    out_path = res.output_path
    print(f"RECORDING STOPPED cleanly! Raw output: {out_path}")
    time.sleep(2.5)

    # Gracefully close OBS
    try:
        cl.disconnect()
    except Exception:
        pass
    subprocess.run(["taskkill", "/PID", str(proc.pid)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.5)
    if proc.poll() is None:
        proc.terminate()

    final_path = os.path.join(YT_OUT_DIR, args.out_name)
    if out_path and os.path.exists(out_path):
        shutil.move(out_path, final_path)
        print(f"FINAL_MP4: {final_path} ({os.path.getsize(final_path):,} bytes)")
    else:
        print("WARNING: output_path not found:", out_path)
        sys.exit(1)


if __name__ == "__main__":
    main()
