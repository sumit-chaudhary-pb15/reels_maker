# ─────────────────────────────────────────────────────────────────────────────
# video_assembler.py  —  Reel assembly: cards → video + audio mixing
# ─────────────────────────────────────────────────────────────────────────────

from __future__ import annotations

import os
import tempfile
import subprocess
import shutil
from pathlib import Path
from typing import Callable, Optional

import numpy as np
from PIL import Image

from constants import (
    OUTPUT_WIDTH, OUTPUT_HEIGHT, OUTPUT_FPS,
    OUTPUT_VIDEO_CODEC, OUTPUT_AUDIO_CODEC, OUTPUT_CRF, OUTPUT_PRESET,
    VIDEO_EXTS,
)
from models import CardSetting, AudioSettings, ProjectConfig
from video_effects import apply_ken_burns, transition_frames, img_to_np, np_to_img, resize_cover


Log = Callable[[str], None]


# ── Main entry point ──────────────────────────────────────────────────────────

def assemble_reel(config: ProjectConfig, log: Log) -> str:
    """
    Build the final reel MP4 from config.
    Returns path to output file on success, raises on failure.
    """
    log("🎬 Starting reel assembly…")

    tmpdir = tempfile.mkdtemp(prefix="cricreels_")
    try:
        # 1. Render each card segment to a raw video file
        segment_paths = _render_card_segments(config.card_settings, tmpdir, log)

        # 2. Concatenate all segments → silent video
        silent_video = os.path.join(tmpdir, "silent.mp4")
        _concat_segments(segment_paths, silent_video, log)

        # 3. Build audio track
        audio_track = _build_audio(config.audio, config.total_duration, tmpdir, log)

        # 4. Mux video + audio
        _mux(silent_video, audio_track, config.output_path, log)

        log(f"✅ Reel saved to: {config.output_path}")
        return config.output_path

    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


# ── Card segment rendering ─────────────────────────────────────────────────────

def _render_card_segments(
    settings: list[CardSetting],
    tmpdir: str,
    log: Log,
) -> list[str]:
    """Render each CardSetting to an MP4 segment with effects applied."""
    paths = []
    for idx, cs in enumerate(settings):
        log(f"  Rendering card {idx + 1}/{len(settings)}: {cs.card_name}…")
        out_path = os.path.join(tmpdir, f"seg_{idx:03d}.mp4")

        if cs.is_video:
            _render_video_card(cs, out_path, log)
        else:
            _render_image_card(cs, out_path, log)

        paths.append(out_path)

    return paths


def _render_image_card(cs: CardSetting, out_path: str, log: Log) -> None:
    """Animate a still image card with Ken Burns and write to MP4."""
    img = Image.open(cs.card_path).convert("RGB")
    duration = max(cs.duration, 0.2)
    n_frames = max(int(round(duration * OUTPUT_FPS)), 1)

    # Write frames via ffmpeg pipe (avoids storing all frames in RAM)
    cmd = [
        "ffmpeg", "-y",
        "-f", "rawvideo",
        "-vcodec", "rawvideo",
        "-s", f"{OUTPUT_WIDTH}x{OUTPUT_HEIGHT}",
        "-pix_fmt", "rgb24",
        "-r", str(OUTPUT_FPS),
        "-i", "pipe:0",
        "-vcodec", OUTPUT_VIDEO_CODEC,
        "-crf", str(OUTPUT_CRF),
        "-preset", OUTPUT_PRESET,
        "-pix_fmt", "yuv420p",
        "-an",
        out_path,
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)

    for fi in range(n_frames):
        frame = apply_ken_burns(img, fi, n_frames, cs.effect)
        arr = np.array(frame.convert("RGB"))
        proc.stdin.write(arr.tobytes())

    proc.stdin.close()
    proc.wait()


def _render_video_card(cs: CardSetting, out_path: str, log: Log) -> None:
    """
    Trim / re-encode a video card to the required duration and resolution.
    Uses ffmpeg for efficiency.
    """
    duration = max(cs.duration, 0.2)
    vf = (
        f"scale={OUTPUT_WIDTH}:{OUTPUT_HEIGHT}:force_original_aspect_ratio=increase,"
        f"crop={OUTPUT_WIDTH}:{OUTPUT_HEIGHT},"
        f"setsar=1"
    )
    cmd = [
        "ffmpeg", "-y",
        "-i", cs.card_path,
        "-t", str(duration),
        "-vf", vf,
        "-vcodec", OUTPUT_VIDEO_CODEC,
        "-crf", str(OUTPUT_CRF),
        "-preset", OUTPUT_PRESET,
        "-pix_fmt", "yuv420p",
        "-r", str(OUTPUT_FPS),
        "-an",
        out_path,
    ]
    subprocess.run(cmd, check=True, stderr=subprocess.DEVNULL)


# ── Concatenation ──────────────────────────────────────────────────────────────

def _concat_segments(segment_paths: list[str], out_path: str, log: Log) -> None:
    """Write an ffmpeg concat list and join all segments into one silent video."""
    log("  Concatenating segments…")
    list_file = out_path + ".list.txt"
    with open(list_file, "w") as f:
        for p in segment_paths:
            f.write(f"file '{p}'\n")

    cmd = [
        "ffmpeg", "-y",
        "-f", "concat",
        "-safe", "0",
        "-i", list_file,
        "-c", "copy",
        out_path,
    ]
    subprocess.run(cmd, check=True, stderr=subprocess.DEVNULL)
    os.remove(list_file)


# ── Audio track builder ────────────────────────────────────────────────────────

def _build_audio(
    audio: AudioSettings,
    total_duration: float,
    tmpdir: str,
    log: Log,
) -> Optional[str]:
    """
    Mix voiceover + background music into a single audio file.
    Returns path to the mixed audio file, or None if no audio.
    """
    has_vo   = audio.use_voiceover and audio.voiceover_path and os.path.isfile(audio.voiceover_path)
    has_song = audio.song_path and os.path.isfile(audio.song_path)

    if not has_vo and not has_song:
        log("  No audio sources — video will be silent.")
        return None

    out_audio = os.path.join(tmpdir, "mixed_audio.m4a")

    if has_vo and has_song:
        log(f"  Mixing voiceover ({int(audio.vo_volume*100)}%) + music ({int(audio.music_volume*100)}%)…")
        _mix_vo_and_music(
            audio.voiceover_path,
            audio.song_path,
            audio.vo_volume,
            audio.music_volume,
            total_duration,
            out_audio,
        )

    elif has_vo:
        log("  Using voiceover only…")
        _normalize_audio(audio.voiceover_path, out_audio, audio.vo_volume, total_duration)

    else:
        log(f"  Using background music only ({int(audio.music_volume*100)}%)…")
        _normalize_audio(audio.song_path, out_audio, audio.music_volume, total_duration)

    return out_audio


def _mix_vo_and_music(
    vo_path: str,
    music_path: str,
    vo_vol: float,
    music_vol: float,
    duration: float,
    out_path: str,
) -> None:
    """Mix two audio streams with individual volume controls."""
    filter_graph = (
        f"[0:a]volume={vo_vol:.3f}[vo];"
        f"[1:a]volume={music_vol:.3f},aloop=loop=-1:size=2e+09[bg];"
        f"[vo][bg]amix=inputs=2:duration=first:dropout_transition=3[out]"
    )
    cmd = [
        "ffmpeg", "-y",
        "-i", vo_path,
        "-i", music_path,
        "-filter_complex", filter_graph,
        "-map", "[out]",
        "-t", str(duration),
        "-c:a", OUTPUT_AUDIO_CODEC,
        "-b:a", "192k",
        out_path,
    ]
    subprocess.run(cmd, check=True, stderr=subprocess.DEVNULL)


def _normalize_audio(
    audio_path: str,
    out_path: str,
    volume: float,
    duration: float,
) -> None:
    """Re-encode a single audio stream with volume adjustment, trimmed to duration."""
    cmd = [
        "ffmpeg", "-y",
        "-stream_loop", "-1",
        "-i", audio_path,
        "-af", f"volume={volume:.3f}",
        "-t", str(duration),
        "-c:a", OUTPUT_AUDIO_CODEC,
        "-b:a", "192k",
        out_path,
    ]
    subprocess.run(cmd, check=True, stderr=subprocess.DEVNULL)


# ── Mux ───────────────────────────────────────────────────────────────────────

def _mux(video_path: str, audio_path: Optional[str], out_path: str, log: Log) -> None:
    """Combine silent video with audio track."""
    log("  Muxing video + audio…")
    if audio_path is None:
        shutil.copy(video_path, out_path)
        return

    cmd = [
        "ffmpeg", "-y",
        "-i", video_path,
        "-i", audio_path,
        "-c:v", "copy",
        "-c:a", OUTPUT_AUDIO_CODEC,
        "-shortest",
        out_path,
    ]
    subprocess.run(cmd, check=True, stderr=subprocess.DEVNULL)


# ── Duration helper ────────────────────────────────────────────────────────────

def compute_total_duration(settings: list[CardSetting]) -> float:
    if not settings:
        return 0.0
    return max(cs.time_out for cs in settings)
