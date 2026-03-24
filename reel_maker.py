#!/usr/bin/env python3
"""
cricindian Reel Maker
=====================
Terminal-based reel creator: pick images, assign audio clips,
apply Ken Burns / cinematic effects, merge everything into one video.
"""

import os
import sys
import glob
import subprocess
import shutil
import tempfile

# ─────────────────────────────────────────────
# CONFIG  –  adjust these paths if needed
# ─────────────────────────────────────────────
DOWNLOADS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "downloads")
OUTPUT_FILE   = os.path.join(DOWNLOADS_DIR, "final_reel.mp4")

IMAGE_EXTS = (".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tiff", ".tif", ".gif", ".heic", ".heif", ".avif", ".svg", ".ico")
AUDIO_EXTS = (".mp3", ".wav", ".aac", ".m4a")

# Video dimensions (vertical reel / YouTube Shorts)
WIDTH  = 1080
HEIGHT = 1920
FPS    = 30

# ─────────────────────────────────────────────
# EFFECTS catalogue
# ─────────────────────────────────────────────
EFFECTS = {
    "1":  {
        "name": "Ken Burns – Zoom In",
        "desc": "Slowly zooms into the centre of the image (classic documentary feel).",
        "filter": lambda dur: (
            f"scale=8000:-1,zoompan=z='min(zoom+0.0015,1.5)':x='iw/2-(iw/zoom/2)'"
            f":y='ih/2-(ih/zoom/2)':d={int(dur*FPS)}:s={WIDTH}x{HEIGHT}:fps={FPS}"
        ),
    },
    "2":  {
        "name": "Ken Burns – Zoom Out",
        "desc": "Starts close, slowly pulls back to reveal the full image.",
        "filter": lambda dur: (
            f"scale=8000:-1,zoompan=z='if(eq(on\\,1)\\,1.5\\,max(zoom-0.0015\\,1))'"
            f":x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={int(dur*FPS)}:s={WIDTH}x{HEIGHT}:fps={FPS}"
        ),
    },
    "3":  {
        "name": "Ken Burns – Pan Left to Right",
        "desc": "Zoomed in, camera glides from left to right.",
        "filter": lambda dur: (
            f"scale=8000:-1,zoompan=z='1.3':x='if(eq(on\\,1)\\,0\\,x+1.5)'"
            f":y='ih/2-(ih/zoom/2)':d={int(dur*FPS)}:s={WIDTH}x{HEIGHT}:fps={FPS}"
        ),
    },
    "4":  {
        "name": "Ken Burns – Pan Right to Left",
        "desc": "Zoomed in, camera glides from right to left.",
        "filter": lambda dur: (
            f"scale=8000:-1,zoompan=z='1.3':x='if(eq(on\\,1)\\,iw/zoom\\,max(x-1.5\\,0))'"
            f":y='ih/2-(ih/zoom/2)':d={int(dur*FPS)}:s={WIDTH}x{HEIGHT}:fps={FPS}"
        ),
    },
    "5":  {
        "name": "Ken Burns – Diagonal Drift (Top-Left → Bottom-Right)",
        "desc": "Diagonal slow drift with a subtle zoom.",
        "filter": lambda dur: (
            f"scale=8000:-1,zoompan=z='min(zoom+0.001\\,1.4)':x='on*0.8'"
            f":y='on*0.8':d={int(dur*FPS)}:s={WIDTH}x{HEIGHT}:fps={FPS}"
        ),
    },
    "6":  {
        "name": "Slow Zoom In (Sky / Hero shot)",
        "desc": "Very gentle zoom toward sky or centre – epic feel.",
        "filter": lambda dur: (
            f"scale=8000:-1,zoompan=z='min(zoom+0.0008\\,1.25)':x='iw/2-(iw/zoom/2)'"
            f":y='ih/4-(ih/zoom/4)':d={int(dur*FPS)}:s={WIDTH}x{HEIGHT}:fps={FPS}"
        ),
    },
    "7":  {
        "name": "Zoom Burst Outro",
        "desc": "Fast aggressive zoom in for a dramatic closing shot.",
        "filter": lambda dur: (
            f"scale=8000:-1,zoompan=z='min(zoom+0.004\\,2.0)':x='iw/2-(iw/zoom/2)'"
            f":y='ih/2-(ih/zoom/2)':d={int(dur*FPS)}:s={WIDTH}x{HEIGHT}:fps={FPS}"
        ),
    },
    "8":  {
        "name": "Heartbeat Pulse",
        "desc": "Subtle quick zoom-in pop on every beat (simulated via two-step zoom).",
        "filter": lambda dur: (
            f"scale=8000:-1,zoompan=z='1+0.05*sin(on/5)':x='iw/2-(iw/zoom/2)'"
            f":y='ih/2-(ih/zoom/2)':d={int(dur*FPS)}:s={WIDTH}x{HEIGHT}:fps={FPS}"
        ),
    },
    "9":  {
        "name": "Cinematic Letterbox (Static)",
        "desc": "No movement – static crop with black bars for a film look.",
        "filter": lambda dur: (
            f"scale={WIDTH}:{HEIGHT}:force_original_aspect_ratio=increase,"
            f"crop={WIDTH}:{HEIGHT},pad={WIDTH}:{HEIGHT}:(ow-iw)/2:(oh-ih)/2:black"
        ),
    },
    "10": {
        "name": "Slow Zoom Out (Reveal)",
        "desc": "Start tight, slowly widen to show context – great for stadium shots.",
        "filter": lambda dur: (
            f"scale=8000:-1,zoompan=z='if(eq(on\\,1)\\,1.6\\,max(zoom-0.001\\,1))'"
            f":x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={int(dur*FPS)}:s={WIDTH}x{HEIGHT}:fps={FPS}"
        ),
    },
    "11": {
        "name": "Flash Cut (Hard static)",
        "desc": "Instant snap – no motion. Use between two clips for a flash-cut edit.",
        "filter": lambda dur: (
            f"scale={WIDTH}:{HEIGHT}:force_original_aspect_ratio=increase,"
            f"crop={WIDTH}:{HEIGHT}"
        ),
    },
    "12": {
        "name": "Shake (Handheld feel)",
        "desc": "Simulates a handheld camera shake for energy.",
        "filter": lambda dur: (
            f"scale=8000:-1,zoompan=z='1.15':x='iw/2-(iw/zoom/2)+5*sin(on/2)'"
            f":y='ih/2-(ih/zoom/2)+5*cos(on/3)':d={int(dur*FPS)}:s={WIDTH}x{HEIGHT}:fps={FPS}"
        ),
    },
    "13": {
        "name": "Slow Fade In (from black)",
        "desc": "Image fades in from black over the first second.",
        "filter": lambda dur: (
            f"scale={WIDTH}:{HEIGHT}:force_original_aspect_ratio=increase,"
            f"crop={WIDTH}:{HEIGHT},fade=t=in:st=0:d=1"
        ),
    },
    "14": {
        "name": "Slow Fade Out (to black)",
        "desc": "Image fades out to black in the last second.",
        "filter": lambda dur: (
            f"scale={WIDTH}:{HEIGHT}:force_original_aspect_ratio=increase,"
            f"crop={WIDTH}:{HEIGHT},fade=t=out:st={max(0,dur-1):.1f}:d=1"
        ),
    },
}


# ─────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────

def clr(code, text):
    colours = {"cyan": "\033[96m", "green": "\033[92m", "yellow": "\033[93m",
               "red": "\033[91m", "bold": "\033[1m", "reset": "\033[0m", "dim": "\033[2m"}
    return f"{colours.get(code,'')}{text}{colours['reset']}"


def list_files(folder, exts):
    files = sorted([
        f for f in os.listdir(folder)
        if os.path.splitext(f)[1].lower() in exts
    ])
    return files


def pick_files(files, label, multi=True):
    """Interactive numbered picker. Returns list of selected filenames."""
    print(f"\n{clr('cyan','━'*50)}")
    print(clr("bold", f"  Available {label}:"))
    print(clr("cyan", "━"*50))
    for i, f in enumerate(files, 1):
        print(f"  {clr('yellow', str(i).rjust(2))}.  {f}")
    print(clr("cyan", "━"*50))
    if multi:
        prompt = f"\nEnter numbers separated by commas (e.g. 1,3,5) or 'all': "
    else:
        prompt = f"\nEnter a number: "

    while True:
        raw = input(clr("green", prompt)).strip()
        if not raw:
            print(clr("red", "  ✗ Please enter at least one number."))
            continue
        if multi and raw.lower() == "all":
            return files
        try:
            indices = [int(x.strip()) for x in raw.split(",")]
            selected = [files[i-1] for i in indices if 1 <= i <= len(files)]
            if not selected:
                raise ValueError
            return selected
        except (ValueError, IndexError):
            print(clr("red", f"  ✗ Invalid input. Choose numbers between 1 and {len(files)}."))


def pick_effect():
    print(f"\n{clr('cyan','━'*60)}")
    print(clr("bold", "  Available Visual Effects:"))
    print(clr("cyan", "━"*60))
    for k, v in EFFECTS.items():
        print(f"  {clr('yellow', k.rjust(2))}.  {clr('bold', v['name'])}")
        print(f"       {clr('dim', v['desc'])}")
    print(clr("cyan", "━"*60))
    while True:
        raw = input(clr("green", "\nEnter effect number: ")).strip()
        if raw in EFFECTS:
            return raw
        print(clr("red", f"  ✗ Please enter a number between 1 and {len(EFFECTS)}."))


def get_audio_duration(path):
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", path],
        capture_output=True, text=True
    )
    try:
        return float(result.stdout.strip())
    except ValueError:
        return None


def merge_audio_clips(clips, output_path):
    """Concatenate audio clips using ffmpeg concat demuxer."""
    list_file = tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False)
    for c in clips:
        list_file.write(f"file '{c}'\n")
    list_file.close()
    cmd = [
        "ffmpeg", "-y", "-f", "concat", "-safe", "0",
        "-i", list_file.name,
        "-c", "copy", output_path
    ]
    subprocess.run(cmd, capture_output=True)
    os.unlink(list_file.name)


def make_video_clip(image_path, duration, effect_key, output_path):
    """Render a single image → video segment with chosen effect."""
    vf = EFFECTS[effect_key]["filter"](duration)
    # Ensure output fits {WIDTH}x{HEIGHT} exactly after effect
    vf += f",scale={WIDTH}:{HEIGHT}:force_original_aspect_ratio=increase,crop={WIDTH}:{HEIGHT}"
    cmd = [
        "ffmpeg", "-y",
        "-loop", "1",
        "-i", image_path,
        "-vf", vf,
        "-t", str(duration),
        "-r", str(FPS),
        "-pix_fmt", "yuv420p",
        "-c:v", "libx264",
        "-preset", "fast",
        "-crf", "18",
        output_path
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print(clr("red", f"  ✗ FFmpeg error for {os.path.basename(image_path)}:"))
        print(result.stderr[-800:])
        sys.exit(1)


def concat_video_clips(clip_paths, audio_path, output_path):
    """Concatenate video clips and mux with final merged audio."""
    list_file = tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False)
    for c in clip_paths:
        list_file.write(f"file '{c}'\n")
    list_file.close()

    concat_tmp = tempfile.mktemp(suffix=".mp4")
    cmd = [
        "ffmpeg", "-y", "-f", "concat", "-safe", "0",
        "-i", list_file.name,
        "-c", "copy", concat_tmp
    ]
    subprocess.run(cmd, capture_output=True)
    os.unlink(list_file.name)

    # Mux audio
    cmd2 = [
        "ffmpeg", "-y",
        "-i", concat_tmp,
        "-i", audio_path,
        "-c:v", "copy",
        "-c:a", "aac",
        "-b:a", "192k",
        "-shortest",
        output_path
    ]
    result = subprocess.run(cmd2, capture_output=True, text=True)
    os.unlink(concat_tmp)
    if result.returncode != 0:
        print(clr("red", "  ✗ FFmpeg mux error:"))
        print(result.stderr[-800:])
        sys.exit(1)


# ─────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────

def main():
    print(f"\n{clr('bold', clr('cyan', '🏏  cricindian Reel Maker  🎬'))}")
    print(clr("dim", f"  Working folder: {DOWNLOADS_DIR}\n"))

    # ── Sanity checks ──────────────────────────────────────
    if not shutil.which("ffmpeg"):
        print(clr("red", "✗ ffmpeg not found. Install it: brew install ffmpeg"))
        sys.exit(1)

    if not os.path.isdir(DOWNLOADS_DIR):
        print(clr("red", f"✗ downloads/ folder not found at: {DOWNLOADS_DIR}"))
        sys.exit(1)

    images = list_files(DOWNLOADS_DIR, IMAGE_EXTS)
    audios = list_files(DOWNLOADS_DIR, AUDIO_EXTS)

    if not images:
        print(clr("red", "✗ No images found in downloads/"))
        sys.exit(1)
    if not audios:
        print(clr("red", "✗ No audio files found in downloads/"))
        sys.exit(1)

    # ── STEP 1: Select & order audio clips ────────────────
    print(clr("bold", "\n── STEP 1: Select Audio Clips (in order)"))
    selected_audios = pick_files(audios, "Audio Clips")
    audio_paths = [os.path.join(DOWNLOADS_DIR, a) for a in selected_audios]

    print(f"\n  {clr('green','✔')} Selected {len(audio_paths)} audio clip(s):")
    durations = []
    for a in audio_paths:
        d = get_audio_duration(a)
        if d is None:
            print(clr("red", f"  ✗ Could not read duration of {os.path.basename(a)}"))
            sys.exit(1)
        durations.append(d)
        print(f"     • {os.path.basename(a)}  ({d:.2f}s)")

    total_audio_dur = sum(durations)
    print(f"\n  Total audio duration: {clr('yellow', f'{total_audio_dur:.2f}s')}")

    # Merge audio
    print(clr("dim", "\n  Merging audio clips…"))
    merged_audio = tempfile.mktemp(suffix=".mp3")
    merge_audio_clips(audio_paths, merged_audio)
    print(f"  {clr('green','✔')} Audio merged.")

    # ── STEP 2: Build sections ─────────────────────────────
    print(clr("bold", f"\n── STEP 2: Assign Images & Effects ({len(selected_audios)} section(s))"))

    sections = []   # each entry: {image, duration, effect, effect_name}

    for idx, (audio_name, dur) in enumerate(zip(selected_audios, durations), 1):
        print(f"\n{clr('cyan','━'*60)}")
        print(clr("bold", f"  Section {idx}: {audio_name}  ({dur:.2f}s)"))
        print(clr("cyan", "━"*60))

        # ── First image: always 1 second ──────────────────
        print(clr("bold", "\n  First image (shown for 1 second):"))
        chosen = pick_files(images, "Images", multi=False)
        first_image = chosen[0]
        print(f"\n  Choose effect for first image:")
        eff_key = pick_effect()
        sections.append({
            "image": first_image,
            "duration": 1.0,
            "effect": eff_key,
            "effect_name": EFFECTS[eff_key]["name"],
        })
        print(f"  {clr('green','✔')} First image: [{first_image}] × [{EFFECTS[eff_key]['name']}] × 1.00s")

        # ── Remaining images: split leftover duration ──────
        remaining_dur = dur - 1.0
        if remaining_dur <= 0:
            print(clr("yellow", "  Audio clip is <=1s, no room for extra images."))
            continue

        print(f"\n  {clr('bold','Remaining duration:')} {clr('yellow', f'{remaining_dur:.2f}s')}")

        img_count_raw = input(clr("green",
            f"  How many more images to add? (Enter 0 to skip, extend first image): "
        )).strip()
        try:
            img_count = max(0, int(img_count_raw))
        except ValueError:
            img_count = 0

        if img_count == 0:
            # Extend first image to fill entire audio clip duration
            sections[-1]["duration"] = dur
            print(clr("dim", f"  First image extended to {dur:.2f}s."))
            continue

        auto_dur = round(remaining_dur / img_count, 3)
        print(f"  Auto-split: each image gets ~{clr('yellow', f'{auto_dur:.2f}s')} (override per image if needed)")

        for sub_idx in range(1, img_count + 1):
            print(f"\n  {clr('bold', f'Extra image {sub_idx}/{img_count}:')}")
            chosen = pick_files(images, "Images", multi=False)
            extra_image = chosen[0]

            raw_d = input(clr("green",
                f"  Duration for this image (press Enter for {auto_dur:.2f}s): "
            )).strip()
            try:
                sub_dur = float(raw_d) if raw_d else auto_dur
            except ValueError:
                sub_dur = auto_dur

            print(f"\n  Choose effect for extra image {sub_idx}:")
            eff_key = pick_effect()

            sections.append({
                "image": extra_image,
                "duration": sub_dur,
                "effect": eff_key,
                "effect_name": EFFECTS[eff_key]["name"],
            })
            print(f"  {clr('green','✔')} Extra image {sub_idx}: [{extra_image}] × "
                  f"[{EFFECTS[eff_key]['name']}] × {sub_dur:.2f}s")

    # ── STEP 3: Render ─────────────────────────────────────
    print(f"\n{clr('cyan','━'*60)}")
    print(clr("bold", "  ── STEP 3: Rendering Video Clips"))
    print(clr("cyan", "━"*60))

    tmp_dir = tempfile.mkdtemp()
    clip_paths = []

    for i, sec in enumerate(sections, 1):
        img_path = os.path.join(DOWNLOADS_DIR, sec["image"])
        clip_out = os.path.join(tmp_dir, f"clip_{i:02d}.mp4")
        print(f"  [{i}/{len(sections)}] {sec['image']}  →  {sec['effect_name']}  ({sec['duration']:.2f}s)…", end="", flush=True)
        make_video_clip(img_path, sec["duration"], sec["effect"], clip_out)
        clip_paths.append(clip_out)
        print(f"  {clr('green','done')}")

    # ── STEP 4: Concat + mux ───────────────────────────────
    print(clr("dim", "\n  Concatenating clips and muxing audio…"))
    concat_video_clips(clip_paths, merged_audio, OUTPUT_FILE)

    # Cleanup
    shutil.rmtree(tmp_dir, ignore_errors=True)
    os.unlink(merged_audio)

    # ── Done ───────────────────────────────────────────────
    print(f"\n{clr('cyan','━'*60)}")
    print(f"  {clr('green','🎉  Reel created successfully!')}")
    print(f"  {clr('bold','Output:')}  {OUTPUT_FILE}")
    print(clr("cyan", "━"*60))

    # Summary
    print(clr("dim", "\n  Summary:"))
    for i, sec in enumerate(sections, 1):
        print(f"    {i}. {sec['image']:40s}  [{sec['effect_name']}]  {sec['duration']:.2f}s")
    print()


if __name__ == "__main__":
    main()