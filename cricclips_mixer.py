#!/usr/bin/env python3
"""
CricClips — Video + Voiceover + Music Mixer
Two audio layers with independent volume control.
Run this from the folder containing your files.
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

def get_volume(label, default):
    print(f"\n  {label} volume (0.0 = silent, 1.0 = full, >1.0 = boost)")
    print(f"  Recommended: VO = 1.0 | Music = 0.2 to 0.4")
    while True:
        raw = input(f"  Enter {label} volume [{default}]: ").strip()
        if raw == '':
            return default
        try:
            val = float(raw)
            if 0.0 <= val <= 3.0:
                return val
            print("  Enter a value between 0.0 and 3.0")
        except:
            print("  Invalid — enter a number like 0.3 or 1.0")

# ── Main ───────────────────────────────────────────────────────
print("\n" + "="*55)
print("   CricClips — Video + VO + Music Mixer")
print(f"   Folder: {CWD}")
print("="*55)

# Pick files
video = pick_file("VIDEO", VIDEO_EXTS)
if not video:
    print("Video file not found. Exiting.")
    exit(1)

print("\n  Now pick your VOICEOVER file:")
vo = pick_file("VOICEOVER", AUDIO_EXTS)
if not vo:
    print("Voiceover file not found. Exiting.")
    exit(1)

print("\n  Now pick your MUSIC / BACKGROUND TRACK file:")
music = pick_file("MUSIC", AUDIO_EXTS)
if not music:
    print("Music file not found. Exiting.")
    exit(1)

# Durations
v_dur  = get_duration(video)
vo_dur = get_duration(vo)
m_dur  = get_duration(music)

print(f"\n{'─'*55}")
print(f"  VIDEO     : {os.path.basename(video)}  ({v_dur:.2f}s)")
print(f"  VOICEOVER : {os.path.basename(vo)}  ({vo_dur:.2f}s)")
print(f"  MUSIC     : {os.path.basename(music)}  ({m_dur:.2f}s)")
print(f"  Output    : trimmed to video length ({v_dur:.2f}s)")
print(f"{'─'*55}")

# Volume controls
print(f"\n{'='*55}")
print("   VOLUME MIXER")
print(f"{'='*55}")
vo_vol    = get_volume("VOICEOVER", 1.0)
music_vol = get_volume("MUSIC     ", 0.3)

# Preview mix ratio
total = vo_vol + music_vol
vo_pct    = round((vo_vol / total) * 100) if total > 0 else 0
music_pct = 100 - vo_pct
print(f"\n  Mix preview:")
print(f"     VO    : {'█' * (vo_pct // 5)}{' ' * (20 - vo_pct // 5)}  {vo_vol:.2f}  ({vo_pct}%)")
print(f"     Music : {'█' * (music_pct // 5)}{' ' * (20 - music_pct // 5)}  {music_vol:.2f}  ({music_pct}%)")

# Output filename
v_base = os.path.splitext(os.path.basename(video))[0]
default_out = os.path.join(CWD, f"{v_base}_mixed.mp4")
print(f"\n  Default output: {os.path.basename(default_out)}")
custom = input("  Press ENTER to use default, or type a new filename: ").strip()
if custom:
    if not custom.endswith('.mp4'):
        custom += '.mp4'
    output = os.path.join(CWD, custom)
else:
    output = default_out

# Confirm
print(f"\n{'='*55}")
print(f"  Ready to mix:")
print(f"     VIDEO     ->  {os.path.basename(video)}")
print(f"     VOICEOVER ->  {os.path.basename(vo)}  (vol: {vo_vol})")
print(f"     MUSIC     ->  {os.path.basename(music)}  (vol: {music_vol})")
print(f"     OUTPUT    ->  {os.path.basename(output)}")
print(f"{'='*55}")
confirm = input("\n  Start mix? [Y/n]: ").strip().lower()
if confirm == 'n':
    print("  Cancelled.")
    exit(0)

print("\n  Mixing...")

# ffmpeg filter:
# - VO: volume control, trim to video length
# - Music: volume control, loop if shorter than video, trim to video length
# - amerge both into stereo output
filter_complex = (
    f"[1:a]volume={vo_vol},atrim=0:{v_dur},asetpts=PTS-STARTPTS[vo];"
    f"[2:a]volume={music_vol},aloop=loop=-1:size=2e+09,atrim=0:{v_dur},asetpts=PTS-STARTPTS[music];"
    f"[vo][music]amix=inputs=2:duration=first:dropout_transition=0[aout]"
)

cmd = [
    'ffmpeg', '-y',
    '-i', video,
    '-i', vo,
    '-i', music,
    '-filter_complex', filter_complex,
    '-map', '0:v',
    '-map', '[aout]',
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
    print(f"     File  : {os.path.basename(output)}")
    print(f"     Size  : {size:.1f} MB")
    print(f"     Mix   : VO {vo_vol} + Music {music_vol}")
    print(f"{'='*55}\n")
else:
    print(f"\n  FFmpeg error:")
    print(result.stderr[-600:])
    exit(1)
