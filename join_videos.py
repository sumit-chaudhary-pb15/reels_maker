#!/usr/bin/env python3
"""
join_videos.py
Pick videos one by one → optionally trim seconds from start/end of each →
re-encode to 1080×1920 @ 30fps → join into one file.

Usage:
    python join_videos.py
"""

import os
import sys
import subprocess
import tempfile
import shutil
from datetime import datetime


# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------

DOWNLOADS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "downloads")

OUT_W      = 1080
OUT_H      = 1920
OUT_FPS    = 30
OUT_PRESET = "fast"
OUT_CRF    = 18


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def check_ffmpeg():
    try:
        subprocess.run(["ffmpeg", "-version"], stdout=subprocess.DEVNULL,
                       stderr=subprocess.DEVNULL, check=True)
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("❌  ffmpeg not found.  →  brew install ffmpeg")
        sys.exit(1)


def list_mp4_files(folder: str) -> list:
    return sorted(
        f for f in os.listdir(folder)
        if f.lower().endswith(".mp4") and os.path.isfile(os.path.join(folder, f))
    )


def get_video_info(path: str) -> dict:
    cmd = [
        "ffprobe", "-v", "error",
        "-select_streams", "v:0",
        "-show_entries", "stream=width,height,r_frame_rate",
        "-show_entries", "format=duration",
        "-of", "csv=p=0", path,
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    info = {"w": "?", "h": "?", "fps": "?", "dur": "?", "dur_secs": 0.0}
    if result.returncode == 0 and result.stdout.strip():
        for line in result.stdout.strip().splitlines():
            parts = line.split(",")
            if len(parts) >= 3:
                try:
                    info["w"] = parts[0]
                    info["h"] = parts[1]
                    num, den  = parts[2].split("/")
                    info["fps"] = f"{round(int(num)/int(den))}fps"
                except Exception:
                    pass
            elif len(parts) == 1:
                try:
                    secs = float(parts[0])
                    info["dur_secs"] = secs
                    m, s = divmod(int(secs), 60)
                    info["dur"] = f"{m}:{s:02d}"
                except Exception:
                    pass
    return info


def print_file_list(mp4_files: list) -> None:
    print(f"\n   {'No.':<5} {'Resolution':<14} {'Dur':<8} Filename")
    print(f"   {'─'*5} {'─'*14} {'─'*8} {'─'*45}")
    for i, name in enumerate(mp4_files, 1):
        path = os.path.join(DOWNLOADS_DIR, name)
        info = get_video_info(path)
        res  = f"{info['w']}×{info['h']}"
        display = name if len(name) <= 50 else name[:47] + "..."
        print(f"   {i:<5} {res:<14} {info['dur']:<8} {display}")
    print()


def human_size(path: str) -> str:
    try:
        s = os.path.getsize(path)
        for unit in ["B", "KB", "MB", "GB"]:
            if s < 1024:
                return f"{s:.1f} {unit}"
            s /= 1024
        return f"{s:.1f} GB"
    except Exception:
        return "—"


def build_output_path() -> str:
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    return os.path.join(DOWNLOADS_DIR, f"joined_{ts}.mp4")


def ask_trim_seconds(label: str, max_secs: float) -> float:
    """Ask how many seconds to trim from one end. Returns 0.0 if skipped."""
    while True:
        raw = input(f"      Trim from {label} (seconds, Enter to skip): ").strip()
        if raw == "":
            return 0.0
        try:
            val = float(raw)
            if 0.0 <= val < max_secs:
                return val
            print(f"      Must be between 0 and {max_secs:.1f}s.")
        except ValueError:
            print("      Enter a number like 1 or 1.5")


# ---------------------------------------------------------------------------
# One-by-one file picker with per-clip trim
# ---------------------------------------------------------------------------

def pick_files_one_by_one(mp4_files: list) -> list:
    """
    Returns a list of dicts:
        { "path": str, "trim_start": float, "trim_end": float, "dur": str }
    """
    print("\n📂  Available MP4 files in downloads/\n")
    print_file_list(mp4_files)

    print("   Pick videos one by one. Type a number → press Enter.")
    print("   After each pick you'll be asked if you want to trim it.")
    print("   Type 'done' to finish  |  'remove' to undo last.\n")

    selections = []   # list of dicts

    while True:
        # Show current queue
        if selections:
            print(f"   Current queue ({len(selections)} video{'s' if len(selections)>1 else ''}):")
            for order, s in enumerate(selections, 1):
                trim_info = ""
                if s["trim_start"] > 0 or s["trim_end"] > 0:
                    trim_info = f"  [trim ▶{s['trim_start']}s  ◀{s['trim_end']}s]"
                print(f"      {order}. {os.path.basename(s['path'])}{trim_info}")
            print()

        prompt = "   Add next video (number) or 'done': " if selections else "   First video (number): "
        raw    = input(prompt).strip().lower()

        # ── done ──
        if raw == "done":
            if len(selections) < 2:
                print("   ⚠️   Select at least 2 videos before typing 'done'.\n")
                continue
            break

        # ── remove last ──
        if raw == "remove":
            if selections:
                removed = selections.pop()
                print(f"   ↩️   Removed: {os.path.basename(removed['path'])}\n")
            else:
                print("   Nothing to remove.\n")
            continue

        # ── pick a file ──
        if raw.isdigit() and 1 <= int(raw) <= len(mp4_files):
            idx  = int(raw) - 1
            path = os.path.join(DOWNLOADS_DIR, mp4_files[idx])
            info = get_video_info(path)
            dur  = info["dur_secs"]

            print(f"\n   ✅  Selected: {mp4_files[idx]}  [{info['w']}×{info['h']}  {info['dur']}]")

            # Ask trim
            print(f"\n      Add as-is or trim seconds from start/end?")
            print(f"      Video duration: {info['dur']}  ({dur:.2f}s)")
            trim_choice = input("      Trim this clip? (y/n) [n]: ").strip().lower()

            trim_start = 0.0
            trim_end   = 0.0

            if trim_choice == "y":
                trim_start = ask_trim_seconds("START ▶", dur - 0.1)
                remaining  = dur - trim_start
                trim_end   = ask_trim_seconds("END   ◀", remaining - 0.1)
                new_dur    = dur - trim_start - trim_end
                m, s       = divmod(int(new_dur), 60)
                print(f"      ✂️   After trim: {m}:{s:02d}  (was {info['dur']})\n")
            else:
                print()

            selections.append({
                "path":        path,
                "trim_start":  trim_start,
                "trim_end":    trim_end,
                "orig_dur":    info["dur"],
                "dur_secs":    dur,
            })

        else:
            print(f"   ❌  Enter 1–{len(mp4_files)}, 'done', or 'remove'.\n")

    # ── Final summary ──
    print(f"\n   ─────────────────────────────────────────────")
    print(f"   Final join order ({len(selections)} clips):\n")
    total_secs = 0.0
    for order, s in enumerate(selections, 1):
        effective = s["dur_secs"] - s["trim_start"] - s["trim_end"]
        total_secs += effective
        m, sec = divmod(int(effective), 60)
        trim_tag = ""
        if s["trim_start"] > 0 or s["trim_end"] > 0:
            trim_tag = f"  ✂️  trim ▶{s['trim_start']}s ◀{s['trim_end']}s"
        print(f"      {order}. [{m}:{sec:02d}]{trim_tag}  {os.path.basename(s['path'])}")

    tm, ts = divmod(int(total_secs), 60)
    print(f"\n      Total output duration ≈ {tm}:{ts:02d}")
    print(f"   ─────────────────────────────────────────────\n")

    confirm = input("   Proceed with join? (y/n): ").strip().lower()
    if confirm != "y":
        print("   Cancelled.")
        sys.exit(0)

    return selections


# ---------------------------------------------------------------------------
# Normalize + trim each clip
# ---------------------------------------------------------------------------

def normalize_clip(entry: dict, output_path: str, index: int, total: int) -> bool:
    """
    Re-encode clip to OUT_W × OUT_H @ OUT_FPS.
    Applies trim_start and trim_end if set.
    """
    input_path  = entry["path"]
    trim_start  = entry["trim_start"]
    trim_end    = entry["trim_end"]
    dur_secs    = entry["dur_secs"]
    name        = os.path.basename(input_path)

    trim_note = ""
    if trim_start > 0 or trim_end > 0:
        trim_note = f"  ✂️  ▶{trim_start}s ◀{trim_end}s"
    print(f"   [{index}/{total}]  {name}{trim_note}")

    vf = (
        f"scale={OUT_W}:{OUT_H}:force_original_aspect_ratio=decrease,"
        f"pad={OUT_W}:{OUT_H}:(ow-iw)/2:(oh-ih)/2:color=black,"
        f"fps={OUT_FPS}"
    )

    cmd = ["ffmpeg", "-y"]

    # trim_start — seek before input (fast)
    if trim_start > 0:
        cmd += ["-ss", str(trim_start)]

    cmd += ["-i", input_path]

    # trim_end — calculate how long to keep
    if trim_end > 0:
        keep_duration = dur_secs - trim_start - trim_end
        cmd += ["-t", str(keep_duration)]

    cmd += [
        "-vf", vf,
        "-c:v", "libx264",
        "-preset", OUT_PRESET,
        "-crf", str(OUT_CRF),
        "-c:a", "aac",
        "-ar", "48000",
        "-ac", "2",
        output_path,
    ]

    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"   ❌  Failed: {name}")
        print(result.stderr[-800:])
        return False
    return True


def concat_clips(clip_paths: list, output_path: str) -> bool:
    with tempfile.NamedTemporaryFile(mode="w", suffix=".txt",
                                     delete=False, encoding="utf-8") as f:
        list_path = f.name
        for path in clip_paths:
            safe = path.replace("'", "'\\''")
            f.write(f"file '{safe}'\n")
    try:
        cmd = [
            "ffmpeg", "-y",
            "-f", "concat",
            "-safe", "0",
            "-i", list_path,
            "-c", "copy",
            output_path,
        ]
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            print("❌  Concat failed:")
            print(result.stderr[-800:])
            return False
        return True
    finally:
        if os.path.exists(list_path):
            os.unlink(list_path)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    check_ffmpeg()

    if not os.path.isdir(DOWNLOADS_DIR):
        print(f"❌  downloads/ folder not found at: {DOWNLOADS_DIR}")
        sys.exit(1)

    mp4_files = list_mp4_files(DOWNLOADS_DIR)
    if len(mp4_files) < 2:
        print("❌  Need at least 2 .mp4 files in downloads/ to join.")
        sys.exit(1)

    # Step 1 — pick + trim per clip
    selections = pick_files_one_by_one(mp4_files)

    output_path = build_output_path()
    print(f"\n   Output : {os.path.basename(output_path)}")
    print(f"\n⚙️   Processing {len(selections)} clips...\n")

    tmp_dir    = tempfile.mkdtemp()
    normalized = []

    try:
        # Step 2 — normalize + trim each clip
        for i, entry in enumerate(selections, 1):
            out_clip = os.path.join(tmp_dir, f"clip_{i:03d}.mp4")
            ok = normalize_clip(entry, out_clip, i, len(selections))
            if not ok:
                print("   Aborting.")
                sys.exit(1)
            normalized.append(out_clip)

        # Step 3 — join
        print(f"\n🔗  Joining {len(normalized)} clips...")
        ok = concat_clips(normalized, output_path)

        if ok:
            info = get_video_info(output_path)
            print(f"\n🎉  Done!")
            print(f"   📁  {os.path.basename(output_path)}")
            print(f"   ⏱   Duration : {info['dur']}")
            print(f"   💾  Size     : {human_size(output_path)}\n")
        else:
            sys.exit(1)

    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


if __name__ == "__main__":
    main()