#!/usr/bin/env python3
"""
add_song.py
Run from the project root (reels/).

- Pick a video
- Add audio files one by one (sequential — plays one after the other)
- Per audio file:
    - Trim: set start and end seconds to use only a portion
    - Set at what second in the video this audio should start
    - Choose: loop this audio until video ends, or add another audio
- Original video audio is muted
- Final audio fades out at the end

Usage:
    python add_song.py
"""

import os
import sys
import subprocess
import math
import tempfile
import shutil
from datetime import datetime


# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------

DOWNLOADS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "downloads")
AUDIO_EXTS    = [".mp3", ".m4a", ".wav", ".aac", ".ogg", ".flac"]
FADEOUT_SECS  = 2.0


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


def list_audio_files(folder: str) -> list:
    return sorted(
        f for f in os.listdir(folder)
        if os.path.splitext(f)[1].lower() in AUDIO_EXTS
        and os.path.isfile(os.path.join(folder, f))
    )


def get_duration(path: str) -> float:
    cmd = [
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", path,
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    try:
        return float(result.stdout.strip())
    except Exception:
        return 0.0


def fmt(secs: float) -> str:
    if secs <= 0:
        return "0:00"
    m, s = divmod(int(secs), 60)
    return f"{m}:{s:02d}"


def human_size(path: str) -> str:
    try:
        s = os.path.getsize(path)
        for unit in ["B", "KB", "MB", "GB"]:
            if s < 1024:
                return f"{s:.1f} {unit}"
            s /= 1024
    except Exception:
        return "—"


def ask_seconds(prompt: str, min_val: float, max_val: float,
                default: float = None) -> float:
    default_str = f" [{fmt(default)}]" if default is not None else ""
    while True:
        raw = input(f"   {prompt}{default_str}: ").strip()
        if raw == "" and default is not None:
            return default
        if ":" in raw:
            parts = raw.split(":")
            try:
                val = int(parts[0]) * 60 + float(parts[1])
            except Exception:
                print("   Invalid. Use seconds like 5 or MM:SS like 1:30")
                continue
        else:
            try:
                val = float(raw)
            except ValueError:
                print("   Enter a number like 3 or 1.5")
                continue
        if min_val <= val <= max_val:
            return val
        print(f"   Must be between {fmt(min_val)} and {fmt(max_val)}.")


def pick_video(mp4_files: list) -> str:
    print("\n📹  Select Video\n")
    print(f"   {'No.':<5} {'Duration':<10} Filename")
    print(f"   {'─'*5} {'─'*10} {'─'*50}")
    for i, name in enumerate(mp4_files, 1):
        path    = os.path.join(DOWNLOADS_DIR, name)
        display = name if len(name) <= 55 else name[:52] + "..."
        print(f"   {i:<5} {fmt(get_duration(path)):<10} {display}")
    print()
    while True:
        raw = input("   Enter number: ").strip()
        if raw.isdigit() and 1 <= int(raw) <= len(mp4_files):
            chosen = mp4_files[int(raw) - 1]
            print(f"\n   ✅  Selected: {chosen}")
            return os.path.join(DOWNLOADS_DIR, chosen)
        print(f"   Enter 1–{len(mp4_files)}.")


def pick_audio(audio_files: list, label: str = "Select Audio File") -> str:
    print(f"\n🎵  {label}\n")
    print(f"   {'No.':<5} {'Duration':<10} Filename")
    print(f"   {'─'*5} {'─'*10} {'─'*50}")
    for i, name in enumerate(audio_files, 1):
        path    = os.path.join(DOWNLOADS_DIR, name)
        display = name if len(name) <= 55 else name[:52] + "..."
        print(f"   {i:<5} {fmt(get_duration(path)):<10} {display}")
    print()
    while True:
        raw = input("   Enter number: ").strip()
        if raw.isdigit() and 1 <= int(raw) <= len(audio_files):
            chosen = audio_files[int(raw) - 1]
            print(f"\n   ✅  Selected: {chosen}")
            return os.path.join(DOWNLOADS_DIR, chosen)
        print(f"   Enter 1–{len(audio_files)}.")


# ---------------------------------------------------------------------------
# Per-audio configuration
# ---------------------------------------------------------------------------

def configure_audio(audio_path: str, audio_index: int,
                    video_dur: float, prev_end: float) -> dict:
    name    = os.path.basename(audio_path)
    raw_dur = get_duration(audio_path)

    print(f"\n   ─────────────────────────────────────────")
    print(f"   🎵  Audio #{audio_index}: {name}  ({fmt(raw_dur)})")
    print(f"   ─────────────────────────────────────────")

    # Trim
    print(f"\n   ✂️   Trim  (use only a portion of this audio file)")
    print(f"       Press ENTER to use the full file.\n")
    trim_start  = ask_seconds("Trim from START (s)", 0.0, raw_dur - 0.1, default=0.0)
    max_end     = raw_dur - trim_start
    trim_end    = ask_seconds("Trim from END   (s)", 0.0, max_end - 0.01, default=0.0)
    clipped_dur = raw_dur - trim_start - trim_end
    print(f"\n   Clipped audio length: {fmt(clipped_dur)}")

    # Video start
    print(f"\n   ▶️   At what second in the VIDEO should this audio start?")
    print(f"       Video duration: {fmt(video_dur)}")
    if prev_end > 0:
        print(f"       Previous audio ends at: ~{fmt(prev_end)}")
    suggested   = prev_end if prev_end > 0 else 0.0
    video_start = ask_seconds("Start at (video seconds)", 0.0,
                               video_dur - 0.1, default=suggested)

    # Loop or add another
    remaining = video_dur - video_start
    print(f"\n   🔁  Loop / Next")
    print(f"       Remaining video from this point: {fmt(remaining)}")
    print(f"       1. Loop this audio until video ends")
    print(f"       2. Add another audio after this one")
    while True:
        choice = input("       Choose [1]: ").strip() or "1"
        if choice in ("1", "2"):
            break

    loop        = (choice == "1")
    add_another = (choice == "2")

    audio_end_in_video = video_dur if loop else min(video_start + clipped_dur, video_dur)

    return {
        "path":               audio_path,
        "trim_start":         trim_start,
        "trim_end":           trim_end,
        "clipped_dur":        clipped_dur,
        "video_start":        video_start,
        "loop":               loop,
        "audio_end_in_video": audio_end_in_video,
        "add_another":        add_another,
    }


# ---------------------------------------------------------------------------
# Process each segment to a temp file, then mix
# ---------------------------------------------------------------------------

def make_segment_file(seg: dict, video_dur: float, out_path: str) -> bool:
    """
    Produce a single audio file that:
      - Is trimmed to the clipped region of the source
      - Is looped if needed to fill video_start → audio_end_in_video
      - Has silence prepended for video_start seconds
      - Is exactly video_dur seconds long (padded with silence at end)
    """
    src          = seg["path"]
    trim_start   = seg["trim_start"]
    clipped_dur  = seg["clipped_dur"]
    trim_end_abs = trim_start + clipped_dur   # absolute end in source
    video_start  = seg["video_start"]
    audio_end    = seg["audio_end_in_video"]
    play_dur     = audio_end - video_start

    # Number of loops needed (loop=0 means play once, loop=N means N extra repeats)
    loops = max(0, math.ceil(play_dur / clipped_dur) - 1) if clipped_dur > 0 else 0

    # Build filter:
    # 1. atrim source to clipped region
    # 2. aloop to cover play_dur
    # 3. atrim to exact play_dur
    # 4. adelay to shift to video_start
    # 5. apad to extend to full video_dur (silence at end)

    f  = f"[0:a]atrim=start={trim_start:.4f}:end={trim_end_abs:.4f},asetpts=PTS-STARTPTS"

    if loops > 0:
        f += f",aloop=loop={loops}:size=2147483647,asetpts=PTS-STARTPTS"

    f += f",atrim=end={play_dur:.4f},asetpts=PTS-STARTPTS"

    if video_start > 0:
        delay_ms = int(video_start * 1000)
        f += f",adelay={delay_ms}|{delay_ms}"

    # Pad with silence to full video_dur
    f += f",apad=whole_dur={video_dur:.4f}"
    f += "[aout]"

    cmd = [
        "ffmpeg", "-y",
        "-i", src,
        "-filter_complex", f,
        "-map", "[aout]",
        "-c:a", "pcm_s16le",   # lossless intermediate
        "-ar", "48000",
        "-ac", "2",
        out_path,
    ]

    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"\n❌  Failed to process segment: {os.path.basename(src)}")
        print(result.stderr[-1500:])
        return False
    return True


def mix_segments_to_video(video_path: str, seg_files: list,
                          video_dur: float, output_path: str) -> bool:
    """
    Mix original video audio + all song segments together, apply fade out, mux with video.
    Original audio is always kept as-is — song segments are added on top.
    """
    fade_st = max(0.0, video_dur - FADEOUT_SECS)

    # Total inputs to amix = original video audio [0:a] + one per seg file
    n_mix   = 1 + len(seg_files)

    # [0:a] = original video audio (untouched)
    # [1:a], [2:a] ... = song segment WAVs
    all_inputs = "[0:a]" + "".join(f"[{i}:a]" for i in range(1, len(seg_files) + 1))

    mix_filter = (
        f"{all_inputs}"
        f"amix=inputs={n_mix}:normalize=0:dropout_transition=0,"
        f"atrim=end={video_dur:.4f},"
        f"afade=t=out:st={fade_st:.4f}:d={FADEOUT_SECS}"
        f"[aout]"
    )

    cmd = ["ffmpeg", "-y", "-i", video_path]
    for sf in seg_files:
        cmd += ["-i", sf]

    cmd += [
        "-filter_complex", mix_filter,
        "-map", "0:v",
        "-map", "[aout]",
        "-c:v", "copy",
        "-c:a", "aac",
        "-shortest",
        output_path,
    ]

    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print("\n❌  ffmpeg mix error:\n")
        print(result.stderr[-1500:])
        return False
    return True


def build_output_path(video_path: str) -> str:
    base, ext = os.path.splitext(os.path.basename(video_path))
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    return os.path.join(DOWNLOADS_DIR, f"{base}__song_{ts}{ext}")


# ---------------------------------------------------------------------------
# Summary
# ---------------------------------------------------------------------------

def show_summary(video_path: str, segments: list, video_dur: float):
    print(f"\n   ══════════════════════════════════════════")
    print(f"   📹  Video   : {os.path.basename(video_path)}  ({fmt(video_dur)})")
    print(f"   🔊  Original audio : kept as-is")
    print(f"\n   🎵  Audio timeline:\n")
    for i, seg in enumerate(segments, 1):
        name   = os.path.basename(seg["path"])
        t_note = ""
        if seg["trim_start"] > 0 or seg["trim_end"] > 0:
            t_note = f"  ✂️  ▶{seg['trim_start']}s ◀{seg['trim_end']}s ({fmt(seg['clipped_dur'])})"
        loop_note = "  🔁 loops" if seg["loop"] else ""
        print(f"      {i}. [{fmt(seg['video_start'])} → {fmt(seg['audio_end_in_video'])}]"
              f"{loop_note}  {name}{t_note}")
    print(f"\n   🔉  Fade out last {FADEOUT_SECS}s")
    print(f"   ══════════════════════════════════════════\n")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    check_ffmpeg()

    if not os.path.isdir(DOWNLOADS_DIR):
        print(f"❌  downloads/ folder not found at: {DOWNLOADS_DIR}")
        sys.exit(1)

    # Pick video
    mp4_files = list_mp4_files(DOWNLOADS_DIR)
    if not mp4_files:
        print("❌  No .mp4 files in downloads/")
        sys.exit(1)
    video_path = pick_video(mp4_files)
    video_dur  = get_duration(video_path)

    # Pick audio files
    audio_files = list_audio_files(DOWNLOADS_DIR)
    if not audio_files:
        print("❌  No audio files in downloads/  (.mp3 .m4a .wav .aac .ogg .flac)")
        sys.exit(1)

    segments    = []
    audio_index = 1
    prev_end    = 0.0

    while True:
        label      = "Select Audio File" if audio_index == 1 else f"Select Audio File #{audio_index}"
        audio_path = pick_audio(audio_files, label=label)
        seg        = configure_audio(audio_path, audio_index, video_dur, prev_end)
        segments.append(seg)
        prev_end   = seg["audio_end_in_video"]

        if not seg["add_another"] or prev_end >= video_dur:
            if seg["add_another"] and prev_end >= video_dur:
                print("\n   ⚠️   Video fully covered — no room for another audio.")
            break
        audio_index += 1

    # Confirm
    show_summary(video_path, segments, video_dur)
    confirm = input("   Proceed? (y/n): ").strip().lower()
    if confirm != "y":
        print("   Cancelled.")
        sys.exit(0)

    output_path = build_output_path(video_path)
    print(f"\n   Output : {os.path.basename(output_path)}")

    tmp_dir   = tempfile.mkdtemp()
    seg_files = []

    try:
        # Step 1 — render each segment to a temp WAV
        print(f"\n⚙️   Preparing {len(segments)} audio segment(s)...\n")
        for i, seg in enumerate(segments, 1):
            name     = os.path.basename(seg["path"])
            out_file = os.path.join(tmp_dir, f"seg_{i:03d}.wav")
            print(f"   [{i}/{len(segments)}]  {name}")
            ok = make_segment_file(seg, video_dur, out_file)
            if not ok:
                sys.exit(1)
            seg_files.append(out_file)

        # Step 2 — mix segments + mux with video
        print(f"\n🔗  Mixing audio and muxing with video...")
        ok = mix_segments_to_video(video_path, seg_files, video_dur, output_path)
        if not ok:
            sys.exit(1)

    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)

    print(f"\n🎉  Done!")
    print(f"   📁  {os.path.basename(output_path)}")
    print(f"   💾  {human_size(output_path)}\n")


if __name__ == "__main__":
    main()