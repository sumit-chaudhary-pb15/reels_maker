#!/usr/bin/env python3
"""
trim_audio.py
Run from the project root (reels/). It scans the downloads/ folder,
lets you pick an .mp4 and enter start/end times. The output is the
full-length video with audio ONLY between start and end — muted everywhere else.

Usage:
    python trim_audio.py
"""

import os
import sys
import subprocess


# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------

DOWNLOADS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "downloads")


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def check_ffmpeg():
    try:
        subprocess.run(["ffmpeg", "-version"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("❌  ffmpeg not found. Install it with:  brew install ffmpeg")
        sys.exit(1)


def list_mp4_files(folder: str) -> list:
    return sorted(
        f for f in os.listdir(folder)
        if f.lower().endswith(".mp4") and os.path.isfile(os.path.join(folder, f))
    )


def pick_file(mp4_files: list) -> str:
    print("\n📂  MP4 files in downloads/\n")
    for i, name in enumerate(mp4_files, 1):
        print(f"   {i}. {name}")
    print()
    while True:
        raw = input("Enter number to select file: ").strip()
        if raw.isdigit() and 1 <= int(raw) <= len(mp4_files):
            chosen = mp4_files[int(raw) - 1]
            print(f"\n✅  Selected: {chosen}")
            return os.path.join(DOWNLOADS_DIR, chosen)
        print(f"   Please enter a number between 1 and {len(mp4_files)}.")


def get_time(prompt: str) -> str:
    while True:
        val = input(prompt).strip()
        if val:
            return val
        print("   Time cannot be empty.")


def build_output_path(input_path: str, start: str, end: str) -> str:
    base, ext = os.path.splitext(os.path.basename(input_path))
    time_tag = f"{start.replace(':', '-')}_to_{end.replace(':', '-')}"
    return os.path.join(DOWNLOADS_DIR, f"{base}__audio_{time_tag}{ext}")


# ---------------------------------------------------------------------------
# Core: mute audio outside [start, end]
# ---------------------------------------------------------------------------

def mute_outside_range(input_path: str, start: str, end: str, output_path: str):
    """
    Produce a full-length video where audio is audible only between
    start and end. Everything outside that window is silent.

    ffmpeg audio filter:
        volume=enable='between(t,START,END)':volume=1,
        volume=enable='not(between(t,START,END))':volume=0
    """
    audio_filter = (
        f"volume=enable='between(t,{start},{end})':volume=1,"
        f"volume=enable='not(between(t,{start},{end}))':volume=0"
    )

    cmd = [
        "ffmpeg", "-y",
        "-i", input_path,
        "-af", audio_filter,
        "-c:v", "copy",        # Video stream untouched — no re-encode
        "-c:a", "aac",         # Re-encode audio with the volume filter applied
        output_path,
    ]

    print(f"\n⚙️   Processing — this may take a moment...")
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print("❌  ffmpeg error:\n", result.stderr)
        sys.exit(1)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    check_ffmpeg()

    if not os.path.isdir(DOWNLOADS_DIR):
        print(f"❌  downloads/ folder not found at: {DOWNLOADS_DIR}")
        sys.exit(1)

    mp4_files = list_mp4_files(DOWNLOADS_DIR)
    if not mp4_files:
        print("❌  No .mp4 files found in downloads/")
        sys.exit(1)

    # Step 1 — pick file
    input_path = pick_file(mp4_files)

    # Step 2 — get times
    print("\n⏱   Enter the time range where audio should be KEPT.")
    print("    Format: HH:MM:SS  or  plain seconds (e.g. 10 or 01:30:00)\n")
    start = get_time("   Start time: ")
    end   = get_time("   End time  : ")

    # Step 3 — build output path
    output_path = build_output_path(input_path, start, end)

    print(f"\n   Input  : {os.path.basename(input_path)}")
    print(f"   Audio  : muted everywhere EXCEPT {start} → {end}")
    print(f"   Output : {os.path.basename(output_path)}")

    # Step 4 — process
    mute_outside_range(input_path, start, end, output_path)

    print(f"\n🎉  Done!")
    print(f"   📁  {os.path.basename(output_path)}\n")


if __name__ == "__main__":
    main()