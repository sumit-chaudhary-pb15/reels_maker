# ─────────────────────────────────────────────────────────────────────────────
# file_utils.py  —  Filesystem helpers: scanning, validation, path resolution
# ─────────────────────────────────────────────────────────────────────────────

import os
import json
from pathlib import Path
from typing import Optional

from constants import (
    CARDS_SUBFOLDER, VOICEOVER_FILENAME, TIMESTAMPS_FILENAME,
    CARD_EXTS, IMAGE_EXTS, VIDEO_EXTS, AUDIO_EXTS, OUTPUT_FILENAME,
)
from models import WordTimestamp


# ── Project structure helpers ─────────────────────────────────────────────────

def get_cards_dir(project_path: str) -> str:
    return os.path.join(project_path, CARDS_SUBFOLDER)


def get_output_path(project_path: str) -> str:
    return os.path.join(project_path, OUTPUT_FILENAME)


def get_timestamps_path(project_path: str) -> str:
    return os.path.join(project_path, TIMESTAMPS_FILENAME)


def find_voiceover(project_path: str) -> Optional[str]:
    """Return path to the first voiceover file found in project_path, or None."""
    for ext in AUDIO_EXTS:
        candidate = os.path.join(project_path, VOICEOVER_FILENAME + ext)
        if os.path.isfile(candidate):
            return candidate
    # Fallback: scan for any audio file directly in project_path
    for f in sorted(os.listdir(project_path)):
        if Path(f).suffix.lower() in AUDIO_EXTS:
            return os.path.join(project_path, f)
    return None


# ── Card scanning ─────────────────────────────────────────────────────────────

def list_cards(project_path: str) -> list[dict]:
    """
    Returns sorted list of card dicts:
      {"name": str, "path": str, "is_video": bool, "ext": str}
    """
    cards_dir = get_cards_dir(project_path)
    if not os.path.isdir(cards_dir):
        return []

    results = []
    for fname in sorted(os.listdir(cards_dir)):
        ext = Path(fname).suffix.lower()
        if ext in CARD_EXTS:
            results.append({
                "name":     fname,
                "path":     os.path.join(cards_dir, fname),
                "is_video": ext in VIDEO_EXTS,
                "ext":      ext,
            })
    return results


# ── Song scanning ─────────────────────────────────────────────────────────────

def list_songs(songs_root: str) -> list[dict]:
    """
    Recursively scan songs_root for audio files.
    Returns list of {"name": str, "path": str}
    """
    if not songs_root or not os.path.isdir(songs_root):
        return []

    results = []
    for root, _dirs, files in os.walk(songs_root):
        for fname in sorted(files):
            if Path(fname).suffix.lower() in AUDIO_EXTS:
                results.append({
                    "name": fname,
                    "path": os.path.join(root, fname),
                })
    return results


# ── Timestamp persistence ─────────────────────────────────────────────────────

def save_timestamps(project_path: str, words: list[WordTimestamp]) -> None:
    ts_path = get_timestamps_path(project_path)
    data = [{"word": w.word, "start": w.start, "end": w.end} for w in words]
    with open(ts_path, "w") as f:
        json.dump(data, f, indent=2)


def load_timestamps(project_path: str) -> list[WordTimestamp]:
    ts_path = get_timestamps_path(project_path)
    if not os.path.isfile(ts_path):
        return []
    with open(ts_path) as f:
        data = json.load(f)
    return [WordTimestamp(d["word"], d["start"], d["end"]) for d in data]


# ── Validation ────────────────────────────────────────────────────────────────

def validate_project(project_path: str) -> tuple[bool, str]:
    """Returns (ok: bool, message: str)."""
    if not project_path or not os.path.isdir(project_path):
        return False, "Project folder does not exist."
    cards_dir = get_cards_dir(project_path)
    if not os.path.isdir(cards_dir):
        return False, f"No 'cards' subfolder found inside: {project_path}"
    cards = list_cards(project_path)
    if not cards:
        return False, "The 'cards' folder exists but contains no supported image/video files."
    return True, f"✅ Found {len(cards)} card(s)."


def validate_songs_root(songs_root: str) -> tuple[bool, str]:
    if not songs_root or not os.path.isdir(songs_root):
        return False, "Songs folder does not exist."
    songs = list_songs(songs_root)
    if not songs:
        return False, "No audio files found in songs folder."
    return True, f"✅ Found {len(songs)} song(s)."


# ── Misc ──────────────────────────────────────────────────────────────────────

def ensure_dir(path: str) -> None:
    os.makedirs(path, exist_ok=True)


def short_name(path: str) -> str:
    """Return just the filename from a full path."""
    return os.path.basename(path)
