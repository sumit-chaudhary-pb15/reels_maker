#!/usr/bin/env python3
"""
edit_video.py — CricReels Processing Pipeline

Steps:
  1. Edge crop     — remove pixels from any edge (strip existing titles/bars)
  2. Compose frame — places video on a 1080×1920 black canvas, centered
  3. Title text    — big white bold text in the black space above the video
  4. Watermark     — "CricReels" with position control

Usage:
    python edit_video.py

Requirements:
    pip install Pillow
"""

import os
import sys
import subprocess
import tempfile
import textwrap


# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------

DOWNLOADS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "downloads")

TARGET_W = 1080
TARGET_H = 1920

# Font sizes
TITLE_FONT_SIZE     = 72
WATERMARK_FONT_SIZE = 46
WATERMARK_OPACITY   = 220   # 0–255


# ---------------------------------------------------------------------------
# Dependency check
# ---------------------------------------------------------------------------

def check_deps():
    try:
        subprocess.run(["ffmpeg", "-version"], stdout=subprocess.DEVNULL,
                       stderr=subprocess.DEVNULL, check=True)
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("❌  ffmpeg not found.  →  brew install ffmpeg")
        sys.exit(1)
    try:
        from PIL import Image, ImageDraw, ImageFont  # noqa
    except ImportError:
        print("❌  Pillow not found.  →  pip install Pillow")
        sys.exit(1)


# ---------------------------------------------------------------------------
# File helpers
# ---------------------------------------------------------------------------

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


def get_video_dimensions(path: str) -> tuple:
    cmd = [
        "ffprobe", "-v", "error",
        "-select_streams", "v:0",
        "-show_entries", "stream=width,height",
        "-of", "csv=p=0", path,
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0 or not result.stdout.strip():
        print("❌  Could not read video dimensions.")
        sys.exit(1)
    w, h = result.stdout.strip().split(",")
    return int(w), int(h)


def build_output_path(input_path: str) -> str:
    base, ext = os.path.splitext(os.path.basename(input_path))
    return os.path.join(DOWNLOADS_DIR, f"{base}__reels{ext}")


# ---------------------------------------------------------------------------
# Interactive inputs
# ---------------------------------------------------------------------------

def ask_int(prompt: str, default: int, min_val: int, max_val: int) -> int:
    while True:
        raw = input(f"   {prompt} [{default}]: ").strip()
        if raw == "":
            return default
        if raw.lstrip("-").isdigit():
            val = int(raw)
            if min_val <= val <= max_val:
                return val
        print(f"   Enter a number between {min_val} and {max_val}.")


def ask_edge_crops(src_w: int, src_h: int) -> tuple:
    print(f"\n✂️   Edge Crop  (source: {src_w} × {src_h} px)")
    print("    Remove pixels from each edge. Press ENTER to skip (0).\n")

    def ask(label, max_val) -> int:
        while True:
            raw = input(f"   Crop from {label} (0–{max_val}px): ").strip()
            if raw == "":
                return 0
            if raw.isdigit() and 0 <= int(raw) < max_val:
                return int(raw)
            print(f"   Enter 0–{max_val - 1}.")

    top    = ask("TOP   ", src_h)
    bottom = ask("BOTTOM", src_h - top)
    left   = ask("LEFT  ", src_w)
    right  = ask("RIGHT ", src_w - left)
    print(f"\n   Remaining after crop: {src_w-left-right} × {src_h-top-bottom} px")
    return top, bottom, left, right


def ask_title_settings() -> dict:
    print("\n📝  Title Text")
    print("    Big white text in the black space above the video.")
    print("    Press ENTER on the text field to skip title entirely.\n")

    text = input("   Title text: ").strip()
    if not text:
        return {"text": ""}

    print(f"\n   Font size  (default 72, bigger = larger text)")
    size = ask_int("Font size", 72, 20, 200)

    print(f"\n   Vertical position from TOP of frame in px")
    print(f"   (The black area above video — usually 0–300px)")
    y = ask_int("Y position (px from top)", 60, 0, TARGET_H // 2)

    print(f"\n   Horizontal alignment")
    print("   1. Center   2. Left   3. Right")
    while True:
        raw = input("   Choose [1]: ").strip() or "1"
        if raw in ("1", "2", "3"):
            align = {"1": "center", "2": "left", "3": "right"}[raw]
            break

    return {"text": text, "size": size, "y": y, "align": align}


def ask_watermark_settings() -> dict:
    print(f"\n💧  Watermark  (default: '{os.path.basename(__file__).replace('edit_video.py','').strip() or 'CricReels'}')")
    print("    Press ENTER to keep defaults.\n")

    text = input(f"   Watermark text [CricReels]: ").strip() or "CricReels"

    print(f"\n   Font size (default 46)")
    size = ask_int("Font size", 46, 16, 120)

    print(f"\n   Position — choose corner:")
    print("   1. Bottom-right   2. Bottom-left   3. Top-right   4. Top-left")
    while True:
        raw = input("   Choose [1]: ").strip() or "1"
        if raw in ("1", "2", "3", "4"):
            corner = {"1": "bottom-right", "2": "bottom-left",
                      "3": "top-right",    "4": "top-left"}[raw]
            break

    print(f"\n   Padding from edge in px (default 30)")
    padding = ask_int("Padding", 30, 0, 200)

    return {"text": text, "size": size, "corner": corner, "padding": padding}


# ---------------------------------------------------------------------------
# Pillow font loader
# ---------------------------------------------------------------------------

def load_font(size: int):
    from PIL import ImageFont
    candidates = [
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
        "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
        "/Library/Fonts/Arial Bold.ttf",
        "/System/Library/Fonts/SFNSText.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                continue
    return ImageFont.load_default()


# ---------------------------------------------------------------------------
# PNG generators
# ---------------------------------------------------------------------------

def make_title_png(tmp_path: str, settings: dict, video_x: int) -> tuple:
    """
    Render title text as a full-width transparent PNG.
    Width = TARGET_W so overlay at x=0 is always correct.
    """
    from PIL import Image, ImageDraw

    font   = load_font(settings["size"])
    align  = settings.get("align", "center")
    text   = settings["text"]

    # Word-wrap to fit TARGET_W with padding
    max_chars = max(10, int(TARGET_W / (settings["size"] * 0.55)))
    lines     = textwrap.wrap(text, width=max_chars) or [text]

    line_h  = settings["size"] + 14
    total_h = line_h * len(lines) + 30
    img_w   = TARGET_W

    img  = Image.new("RGBA", (img_w, total_h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    y = 15
    for line in lines:
        bbox   = draw.textbbox((0, 0), line, font=font)
        text_w = bbox[2] - bbox[0]

        if align == "center":
            x = (img_w - text_w) // 2
        elif align == "left":
            x = 40
        else:  # right
            x = img_w - text_w - 40

        # Drop shadow
        draw.text((x + 3, y + 3), line, font=font, fill=(0, 0, 0, 180))
        # Main white text
        draw.text((x, y), line, font=font, fill=(255, 255, 255, 255))
        y += line_h

    img.save(tmp_path, "PNG")
    return img_w, total_h


def make_watermark_png(tmp_path: str, settings: dict) -> tuple:
    from PIL import Image, ImageDraw

    font  = load_font(settings["size"])
    text  = settings["text"]

    dummy = Image.new("RGBA", (1, 1))
    draw  = ImageDraw.Draw(dummy)
    bbox  = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]

    pad   = 16
    img_w = tw + pad * 2
    img_h = th + pad * 2

    img  = Image.new("RGBA", (img_w, img_h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.rectangle([0, 0, img_w - 1, img_h - 1], fill=(0, 0, 0, 130))
    # Shadow
    draw.text((pad + 2, pad + 2), text, font=font, fill=(0, 0, 0, 160))
    # Text
    draw.text((pad, pad), text, font=font, fill=(255, 255, 255, WATERMARK_OPACITY))

    img.save(tmp_path, "PNG")
    return img_w, img_h


# ---------------------------------------------------------------------------
# Compute watermark overlay position
# ---------------------------------------------------------------------------

def watermark_xy(wm_w: int, wm_h: int, corner: str, padding: int) -> tuple:
    if corner == "bottom-right":
        return TARGET_W - wm_w - padding, TARGET_H - wm_h - padding
    elif corner == "bottom-left":
        return padding, TARGET_H - wm_h - padding
    elif corner == "top-right":
        return TARGET_W - wm_w - padding, padding
    else:  # top-left
        return padding, padding


# ---------------------------------------------------------------------------
# Core ffmpeg processing
# ---------------------------------------------------------------------------

def process_video(input_path: str, output_path: str,
                  src_w: int, src_h: int,
                  top: int, bottom: int, left: int, right: int,
                  title_cfg: dict, wm_cfg: dict):

    tmp_files = []

    try:
        # ── Watermark PNG ──────────────────────────────────────────────────
        wm_tmp  = tempfile.NamedTemporaryFile(suffix=".png", delete=False)
        wm_path = wm_tmp.name
        wm_tmp.close()
        tmp_files.append(wm_path)
        wm_w, wm_h = make_watermark_png(wm_path, wm_cfg)
        wx, wy     = watermark_xy(wm_w, wm_h, wm_cfg["corner"], wm_cfg["padding"])

        # ── Video filter: edge crop → scale (fit) → pad (center) ──────────
        ec_w = src_w - left - right
        ec_h = src_h - top - bottom

        vf = (
            f"crop={ec_w}:{ec_h}:{left}:{top},"
            f"scale={TARGET_W}:{TARGET_H}:force_original_aspect_ratio=decrease,"
            f"pad={TARGET_W}:{TARGET_H}:(ow-iw)/2:(oh-ih)/2:color=black"
        )

        # ── Build ffmpeg command ───────────────────────────────────────────
        cmd = ["ffmpeg", "-y", "-i", input_path, "-i", wm_path]

        if title_cfg.get("text"):
            # We need to know where the video sits vertically to position title
            # Scale factor for the video after fitting into TARGET
            scale_factor = min(TARGET_W / ec_w, TARGET_H / ec_h)
            scaled_h     = int(ec_h * scale_factor)
            video_y      = (TARGET_H - scaled_h) // 2   # top of video on canvas
            video_x      = (TARGET_W - int(ec_w * scale_factor)) // 2

            t_tmp   = tempfile.NamedTemporaryFile(suffix=".png", delete=False)
            t_path  = t_tmp.name
            t_tmp.close()
            tmp_files.append(t_path)
            make_title_png(t_path, title_cfg, video_x)

            cmd += ["-i", t_path]

            filter_complex = (
                f"[0:v]{vf}[base];"
                f"[base][1:v]overlay={wx}:{wy}[wmed];"
                f"[wmed][2:v]overlay=0:{title_cfg['y']}[out]"
            )
        else:
            filter_complex = (
                f"[0:v]{vf}[base];"
                f"[base][1:v]overlay={wx}:{wy}[out]"
            )

        cmd += [
            "-filter_complex", filter_complex,
            "-map", "[out]",
            "-map", "0:a?",
            "-c:v", "libx264",
            "-preset", "fast",
            "-crf", "18",
            "-c:a", "copy",
            output_path,
        ]

        print("\n⚙️   Processing — please wait...\n")
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            print("❌  ffmpeg error:\n")
            print(result.stderr[-2000:])
            sys.exit(1)

    finally:
        for f in tmp_files:
            if os.path.exists(f):
                os.unlink(f)


# ---------------------------------------------------------------------------
# Summary
# ---------------------------------------------------------------------------

def show_plan(src_w, src_h, top, bottom, left, right, title_cfg, wm_cfg):
    ec_w = src_w - left - right
    ec_h = src_h - top - bottom
    print(f"\n   ─────────────────────────────────────")
    print(f"   📐  Source       : {src_w} × {src_h}")
    if any([top, bottom, left, right]):
        print(f"   ✂️   Edge crop    : {ec_w} × {ec_h}  (T:{top} B:{bottom} L:{left} R:{right})")
    print(f"   📱  Output       : {TARGET_W} × {TARGET_H}  (centered on black)")
    if title_cfg.get("text"):
        print(f"   📝  Title        : \"{title_cfg['text']}\"  |  size:{title_cfg['size']}  y:{title_cfg['y']}  {title_cfg['align']}")
    print(f"   💧  Watermark    : \"{wm_cfg['text']}\"  |  size:{wm_cfg['size']}  {wm_cfg['corner']}  pad:{wm_cfg['padding']}")
    print(f"   ─────────────────────────────────────\n")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    check_deps()

    if not os.path.isdir(DOWNLOADS_DIR):
        print(f"❌  downloads/ folder not found at: {DOWNLOADS_DIR}")
        sys.exit(1)

    mp4_files = list_mp4_files(DOWNLOADS_DIR)
    if not mp4_files:
        print("❌  No .mp4 files found in downloads/")
        sys.exit(1)

    # 1 — pick file
    input_path       = pick_file(mp4_files)
    src_w, src_h     = get_video_dimensions(input_path)

    # 2 — edge crop
    top, bottom, left, right = ask_edge_crops(src_w, src_h)

    # 3 — title
    title_cfg = ask_title_settings()

    # 4 — watermark
    wm_cfg = ask_watermark_settings()

    # 5 — confirm
    show_plan(src_w, src_h, top, bottom, left, right, title_cfg, wm_cfg)
    confirm = input("   Proceed? (y/n): ").strip().lower()
    if confirm != "y":
        print("   Cancelled.")
        sys.exit(0)

    # 6 — process
    output_path = build_output_path(input_path)
    print(f"\n   Output : {os.path.basename(output_path)}")
    process_video(input_path, output_path,
                  src_w, src_h,
                  top, bottom, left, right,
                  title_cfg, wm_cfg)

    print(f"\n🎉  Done!")
    print(f"   📁  {os.path.basename(output_path)}\n")


if __name__ == "__main__":
    main()