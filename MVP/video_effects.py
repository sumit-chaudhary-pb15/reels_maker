# ─────────────────────────────────────────────────────────────────────────────
# video_effects.py  —  Ken Burns zoom/pan + transition frame generators
# ─────────────────────────────────────────────────────────────────────────────

from __future__ import annotations

import math
import numpy as np
from PIL import Image

from constants import (
    OUTPUT_WIDTH, OUTPUT_HEIGHT, OUTPUT_FPS,
    KB_ZOOM_RANGE,
)


# ── Frame utilities ────────────────────────────────────────────────────────────

def resize_cover(img: Image.Image, w: int = OUTPUT_WIDTH, h: int = OUTPUT_HEIGHT) -> Image.Image:
    """Scale image to fill w×h (cover mode), then centre-crop."""
    target_ratio = w / h
    src_ratio    = img.width / img.height
    if src_ratio > target_ratio:
        # wider than target → fit by height
        new_h = h
        new_w = int(src_ratio * h)
    else:
        # taller than target → fit by width
        new_w = w
        new_h = int(w / src_ratio)
    img = img.resize((new_w, new_h), Image.LANCZOS)
    left = (new_w - w) // 2
    top  = (new_h - h) // 2
    return img.crop((left, top, left + w, top + h))


def img_to_np(img: Image.Image) -> np.ndarray:
    return np.array(img.convert("RGB"))


def np_to_img(arr: np.ndarray) -> Image.Image:
    return Image.fromarray(arr.astype(np.uint8), "RGB")


# ── Ken Burns frame generator ──────────────────────────────────────────────────

def apply_ken_burns(
    base_img: Image.Image,
    frame_idx: int,
    total_frames: int,
    effect: str,
    zoom_range: tuple[float, float] = KB_ZOOM_RANGE,
) -> Image.Image:
    """
    Return a single OUTPUT_WIDTH × OUTPUT_HEIGHT frame with the Ken Burns effect applied.

    Supported effects (must match KB_DIRECTION_OPTIONS in constants.py):
        "Zoom In (centre)"
        "Zoom Out (centre)"
        "Pan Left → Right"
        "Pan Right → Left"
        "Pan Top → Bottom"
        "Pan Bottom → Top"
        "Zoom In + Pan Right"
        "Zoom In + Pan Left"
        "None (static)"
    """
    W, H = OUTPUT_WIDTH, OUTPUT_HEIGHT
    t = frame_idx / max(total_frames - 1, 1)   # 0.0 → 1.0

    zoom_start, zoom_end = zoom_range

    # Overscan buffer so pan/zoom never shows black borders
    OVERSCAN = 1.15
    base = resize_cover(base_img, int(W * OVERSCAN), int(H * OVERSCAN))

    bw, bh = base.size

    if effect == "Zoom In (centre)":
        scale = zoom_start + (zoom_end - zoom_start) * t
        cx, cy = bw / 2, bh / 2
        crop_w, crop_h = W / scale, H / scale
        left, top = cx - crop_w / 2, cy - crop_h / 2

    elif effect == "Zoom Out (centre)":
        scale = zoom_end + (zoom_start - zoom_end) * t   # reversed
        cx, cy = bw / 2, bh / 2
        crop_w, crop_h = W / scale, H / scale
        left, top = cx - crop_w / 2, cy - crop_h / 2

    elif effect == "Pan Left → Right":
        scale = zoom_start
        crop_w, crop_h = W / scale, H / scale
        max_left = bw - crop_w
        left = max_left * t
        top  = (bh - crop_h) / 2

    elif effect == "Pan Right → Left":
        scale = zoom_start
        crop_w, crop_h = W / scale, H / scale
        max_left = bw - crop_w
        left = max_left * (1.0 - t)
        top  = (bh - crop_h) / 2

    elif effect == "Pan Top → Bottom":
        scale = zoom_start
        crop_w, crop_h = W / scale, H / scale
        max_top = bh - crop_h
        top  = max_top * t
        left = (bw - crop_w) / 2

    elif effect == "Pan Bottom → Top":
        scale = zoom_start
        crop_w, crop_h = W / scale, H / scale
        max_top = bh - crop_h
        top  = max_top * (1.0 - t)
        left = (bw - crop_w) / 2

    elif effect == "Zoom In + Pan Right":
        scale = zoom_start + (zoom_end - zoom_start) * t
        crop_w, crop_h = W / scale, H / scale
        max_left = bw - crop_w
        left = max_left * t * 0.5
        top  = (bh - crop_h) / 2

    elif effect == "Zoom In + Pan Left":
        scale = zoom_start + (zoom_end - zoom_start) * t
        crop_w, crop_h = W / scale, H / scale
        max_left = bw - crop_w
        left = max_left * (1.0 - t * 0.5)
        top  = (bh - crop_h) / 2

    else:  # "None (static)"
        return base.crop(
            ((bw - W) // 2, (bh - H) // 2, (bw - W) // 2 + W, (bh - H) // 2 + H)
        ).resize((W, H), Image.LANCZOS)

    # Clamp and crop
    left  = max(0.0, min(left,  bw - crop_w))
    top   = max(0.0, min(top,   bh - crop_h))
    frame = base.crop((left, top, left + crop_w, top + crop_h))
    return frame.resize((W, H), Image.LANCZOS)


# ── Transition generators ──────────────────────────────────────────────────────

def transition_frames(
    frame_a: np.ndarray,
    frame_b: np.ndarray,
    transition: str,
    n_frames: int,
) -> list[np.ndarray]:
    """
    Generate n_frames blending from frame_a to frame_b.
    Returns list of np.ndarray (H, W, 3).
    """
    frames = []
    W, H = OUTPUT_WIDTH, OUTPUT_HEIGHT

    for i in range(n_frames):
        t = i / max(n_frames - 1, 1)   # 0 → 1

        if transition == "None":
            frames.append(frame_b)

        elif transition == "Fade to Black":
            if t < 0.5:
                alpha = 1.0 - t * 2       # fade out
                blended = (frame_a * alpha).astype(np.uint8)
            else:
                alpha = (t - 0.5) * 2     # fade in
                blended = (frame_b * alpha).astype(np.uint8)
            frames.append(blended)

        elif transition == "Cross Dissolve":
            blended = (frame_a * (1 - t) + frame_b * t).astype(np.uint8)
            frames.append(blended)

        elif transition == "Slide Left":
            offset = int(W * t)
            canvas = np.zeros_like(frame_a)
            # frame_a slides out to the left
            if offset < W:
                canvas[:, :W - offset] = frame_a[:, offset:]
            # frame_b slides in from the right
            canvas[:, W - offset:] = frame_b[:, :offset]
            frames.append(canvas)

        elif transition == "Slide Right":
            offset = int(W * t)
            canvas = np.zeros_like(frame_a)
            if offset < W:
                canvas[:, offset:] = frame_a[:, :W - offset]
            canvas[:, :offset] = frame_b[:, W - offset:]
            frames.append(canvas)

        else:
            frames.append(frame_b)

    return frames
