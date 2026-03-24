# ─────────────────────────────────────────────────────────────────────────────
# transcription.py  —  Whisper-based word-level timestamp generation
# ─────────────────────────────────────────────────────────────────────────────

from __future__ import annotations

import os
import traceback
from typing import Callable, Optional

from models import WordTimestamp
from constants import WHISPER_MODEL, WHISPER_LANGUAGE, WHISPER_TASK


def _load_whisper():
    """Lazy import so the app starts fast even if whisper is slow to load."""
    try:
        import whisper
        return whisper
    except ImportError:
        raise ImportError(
            "openai-whisper is not installed. "
            "Run: pip install openai-whisper"
        )


def _load_stable_whisper():
    """Try to use stable-ts for better word alignment."""
    try:
        import stable_whisper
        return stable_whisper
    except ImportError:
        return None


def transcribe_voiceover(
    audio_path: str,
    model_name: str = WHISPER_MODEL,
    language: str   = WHISPER_LANGUAGE,
    progress_cb: Optional[Callable[[str], None]] = None,
) -> list[WordTimestamp]:
    """
    Transcribe an audio file and return word-level timestamps.

    Tries stable-ts first (better word alignment), falls back to vanilla Whisper.

    Args:
        audio_path:  Path to the audio file.
        model_name:  Whisper model size (tiny/base/small/medium/large).
        language:    ISO language code, e.g. "en".
        progress_cb: Optional callback(msg: str) for progress updates.

    Returns:
        List of WordTimestamp objects sorted by start time.
    """
    if not os.path.isfile(audio_path):
        raise FileNotFoundError(f"Audio file not found: {audio_path}")

    def _log(msg: str):
        if progress_cb:
            progress_cb(msg)

    _log(f"Loading Whisper model '{model_name}'…")

    stable = _load_stable_whisper()

    if stable is not None:
        return _transcribe_stable(audio_path, model_name, language, _log, stable)
    else:
        return _transcribe_vanilla(audio_path, model_name, language, _log)


def _transcribe_stable(
    audio_path: str,
    model_name: str,
    language: str,
    log: Callable,
    stable,
) -> list[WordTimestamp]:
    """Use stable-ts for precise word-level alignment."""
    log("Using stable-whisper for word-level alignment…")
    model = stable.load_model(model_name)
    log("Transcribing (this may take 20–60 s)…")
    result = model.transcribe(audio_path, language=language, word_timestamps=True)
    words: list[WordTimestamp] = []
    for segment in result.segments:
        for w in segment.words:
            text = w.word.strip()
            if text:
                words.append(WordTimestamp(word=text, start=float(w.start), end=float(w.end)))
    log(f"Done — {len(words)} words extracted.")
    return words


def _transcribe_vanilla(
    audio_path: str,
    model_name: str,
    language: str,
    log: Callable,
) -> list[WordTimestamp]:
    """Vanilla Whisper with segment-level → approximated word timestamps."""
    whisper = _load_whisper()
    log("Loading vanilla Whisper (no stable-ts)…")
    model = whisper.load_model(model_name)
    log("Transcribing…")
    result = model.transcribe(
        audio_path,
        language=language,
        task=WHISPER_TASK,
        word_timestamps=True,     # Whisper ≥ 1.x supports this
        verbose=False,
    )
    words: list[WordTimestamp] = []
    for segment in result.get("segments", []):
        seg_words = segment.get("words", [])
        if seg_words:
            for w in seg_words:
                text = w.get("word", "").strip()
                if text:
                    words.append(WordTimestamp(
                        word=text,
                        start=float(w["start"]),
                        end=float(w["end"]),
                    ))
        else:
            # Fallback: distribute segment time evenly across words
            text_words = segment["text"].strip().split()
            if not text_words:
                continue
            seg_start = float(segment["start"])
            seg_end   = float(segment["end"])
            step = (seg_end - seg_start) / len(text_words)
            for i, tw in enumerate(text_words):
                words.append(WordTimestamp(
                    word=tw,
                    start=round(seg_start + i * step, 3),
                    end=round(seg_start + (i + 1) * step, 3),
                ))
    log(f"Done — {len(words)} words extracted.")
    return words


def words_to_dropdown_labels(words: list[WordTimestamp]) -> list[str]:
    """Return list of human-readable labels for the word-timestamp dropdowns."""
    return [f"[{i:03d}]  {w.word}  ({w.start:.2f}s)" for i, w in enumerate(words)]
