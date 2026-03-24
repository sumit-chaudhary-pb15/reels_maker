#!/usr/bin/env python3
"""
CricClips — Audio + Video Merger
Run this from the folder containing your video and audio files.
"""

import os
import subprocess

VIDEO_EXTS = ('.mp4', '.mov', '.mkv', '.avi')
AUDIO_EXTS = ('.mp3', '.wav', '.m4a', '.aac', '.ogg')

CWD = os.getcwd()

def scan_files(exts):
    found = []
    for f in sorted(os.listdir(CWD)):
        if f.lower().endswith(exts):
            found.append(os.path.join(CWD, f))
    return found

def pick_file(label, exts):
    files = scan_files(exts)
    if not files:
        print(f"\n  No {label} files found in: {CWD}")
        path = input(f"  Enter full path to your {label} file: ").strip()
        return path if os.path.exists(path) else None

    print(f"\n{'─'*55}")
    print(f"  Available {label.upper()} files:")
    print(f"{'─'*55}")
    for i, f in enumerate(files, 1):
        size = os.path.getsize(f) / 1e6
        print(f"  [{i}]  {os.path.basename(f)}  ({size:.1f} MB)")
    print(f"{'─'*55}")

    while True:
        raw = input(f"\n  Enter number for {label} file: ").strip()
        if raw.isdigit() and 1 <= int(raw) <= len(files):
            return files[int(raw) - 1]
        print(f"  Please enter a number between 1 and {len(files)}")

def get_duration(path):
    r = subprocess.run(
        ['ffprobe', '-v', 'quiet', '-show_entries', 'format=duration',
         '-of', 'csv=p=0', path],
        capture_output=True, text=True
    )
    try:
        return float(r.stdout.strip())
    except:
        return 0.0

# ── Main ───────────────────────────────────────────────────────────────────────
print("\n" + "="*55)
print("   CricClips — Audio + Video Merger")
print(f"   Folder: {CWD}")
print("="*55)

video = pick_file("VIDEO", VIDEO_EXTS)
if not video:
    print("Video file not found. Exiting.")
    exit(1)

audio = pick_file("AUDIO", AUDIO_EXTS)
if not audio:
    print("Audio file not found. Exiting.")
    exit(1)

v_dur = get_duration(video)
a_dur = get_duration(audio)

print(f"\n{'─'*55}")
print(f"  VIDEO : {os.path.basename(video)}  ({v_dur:.2f}s)")
print(f"  AUDIO : {os.path.basename(audio)}  ({a_dur:.2f}s)")
print(f"{'─'*55}")

diff = abs(v_dur - a_dur)
if diff > 2:
    shorter = "VIDEO" if v_dur < a_dur else "AUDIO"
    print(f"\n  Warning: {diff:.1f}s duration mismatch.")
    print(f"  Output will trim to the {shorter} ({min(v_dur, a_dur):.2f}s).")

v_base = os.path.splitext(os.path.basename(video))[0]
default_out = os.path.join(CWD, f"{v_base}_final.mp4")

print(f"\n  Default output: {os.path.basename(default_out)}")
custom = input("  Press ENTER to use default, or type a new filename: ").strip()
if custom:
    if not custom.endswith('.mp4'):
        custom += '.mp4'
    output = os.path.join(CWD, custom)
else:
    output = default_out

print(f"\n{'='*55}")
print(f"  Ready to merge:")
print(f"     VIDEO  ->  {os.path.basename(video)}")
print(f"     AUDIO  ->  {os.path.basename(audio)}")
print(f"     OUTPUT ->  {os.path.basename(output)}")
print(f"{'='*55}")
confirm = input("\n  Start merge? [Y/n]: ").strip().lower()
if confirm == 'n':
    print("  Cancelled.")
    exit(0)

print("\n  Merging...")

cmd = [
    'ffmpeg', '-y',
    '-i', video,
    '-i', audio,
    '-map', '0:v:0',        # video stream from video file only
    '-map', '1:a:0',        # audio stream from audio file only
    '-c:v', 'copy',
    '-c:a', 'aac',
    '-b:a', '192k',
    '-shortest',
    '-movflags', '+faststart',
    output
]

result = subprocess.run(cmd, capture_output=True, text=True)

if result.returncode == 0:
    size = os.path.getsize(output) / 1e6
    print(f"\n{'='*55}")
    print(f"  DONE!")
    print(f"     File : {os.path.basename(output)}")
    print(f"     Size : {size:.1f} MB")
    print(f"{'='*55}\n")
else:
    print(f"\n  FFmpeg error:")
    print(result.stderr[-600:])
    exit(1)