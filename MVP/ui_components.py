# ─────────────────────────────────────────────────────────────────────────────
# ui_components.py  —  Reusable Streamlit widgets and display helpers
# ─────────────────────────────────────────────────────────────────────────────

from __future__ import annotations

import os
import base64
from io import BytesIO
from typing import Optional

import streamlit as st
from PIL import Image

from constants import (
    THUMB_W, THUMB_H, BRAND_ORANGE, CARD_BG,
    KB_DIRECTION_OPTIONS, TRANSITION_OPTIONS,
    DEFAULT_EFFECT, DEFAULT_TRANSITION, DEFAULT_TRANSITION_SECS,
    VIDEO_EXTS,
)
from models import CardSetting, WordTimestamp
from transcription import words_to_dropdown_labels


# ── Thumbnail helpers ──────────────────────────────────────────────────────────

def card_thumbnail(card_path: str, is_video: bool) -> Optional[Image.Image]:
    """Return a thumbnail PIL image for a card."""
    if is_video:
        return _video_thumbnail(card_path)
    else:
        return _image_thumbnail(card_path)


def _image_thumbnail(path: str) -> Optional[Image.Image]:
    try:
        img = Image.open(path).convert("RGB")
        img.thumbnail((THUMB_W, THUMB_H), Image.LANCZOS)
        return img
    except Exception:
        return None


def _video_thumbnail(path: str) -> Optional[Image.Image]:
    try:
        from moviepy import VideoFileClip
        with VideoFileClip(path) as clip:
            frame = clip.get_frame(min(0.5, clip.duration / 2))
        img = Image.fromarray(frame)
        img.thumbnail((THUMB_W, THUMB_H), Image.LANCZOS)
        return img
    except Exception:
        return None


def img_to_b64(img: Image.Image) -> str:
    buf = BytesIO()
    img.save(buf, format="JPEG", quality=80)
    return base64.b64encode(buf.getvalue()).decode()


def show_thumbnail(card_path: str, is_video: bool, caption: str = "") -> None:
    """Display a card thumbnail in the current Streamlit column."""
    thumb = card_thumbnail(card_path, is_video)
    if thumb:
        st.image(thumb, caption=caption, use_container_width=True)
    else:
        st.markdown(
            f"""<div style="background:{CARD_BG};color:#aaa;
                text-align:center;padding:20px;border-radius:8px;
                font-size:12px;">
                {'🎬 Video' if is_video else '🖼 Image'}<br>{caption}
            </div>""",
            unsafe_allow_html=True,
        )


# ── Timing widget ──────────────────────────────────────────────────────────────

def timing_widget(
    cs: CardSetting,
    words: list[WordTimestamp],
    key_prefix: str,
) -> CardSetting:
    """
    Render timing controls for one card.
    Returns updated CardSetting.
    """
    word_labels = words_to_dropdown_labels(words)
    custom_opt  = "✏️  Custom (manual entry)"

    # ── IN point ────────────────────────────────────
    in_options = word_labels + [custom_opt]
    # Determine current selection index
    if cs.timing_mode == "custom" or cs.word_in_index is None:
        in_default_idx = len(in_options) - 1
    else:
        in_default_idx = min(cs.word_in_index, len(word_labels) - 1)

    in_sel = st.selectbox(
        "▶ Start at word",
        options=in_options,
        index=in_default_idx,
        key=f"{key_prefix}_in_sel",
    )

    if in_sel == custom_opt:
        cs.timing_mode   = "custom"
        cs.word_in_index = None
        cs.time_in = st.number_input(
            "Start (seconds)",
            min_value=0.0,
            value=cs.time_in,
            step=0.1,
            format="%.2f",
            key=f"{key_prefix}_in_manual",
        )
    else:
        idx = in_options.index(in_sel)
        cs.timing_mode   = "word"
        cs.word_in_index = idx
        cs.time_in       = words[idx].start

    # time_out is NOT set here — it is inferred in app.py after all cards
    # are collected: each card ends where the next card begins, and the last
    # card ends at the voiceover duration.
    return cs


# ── Effect widget ──────────────────────────────────────────────────────────────

def effect_widget(cs: CardSetting, key_prefix: str) -> CardSetting:
    """Render effect/transition controls for one card."""
    effect_idx = KB_DIRECTION_OPTIONS.index(cs.effect) if cs.effect in KB_DIRECTION_OPTIONS else 0
    cs.effect = st.selectbox(
        "🎥 Motion Effect",
        options=KB_DIRECTION_OPTIONS,
        index=effect_idx,
        key=f"{key_prefix}_effect",
    )

    trans_idx = TRANSITION_OPTIONS.index(cs.transition) if cs.transition in TRANSITION_OPTIONS else 1
    cs.transition = st.selectbox(
        "✨ Transition (into next card)",
        options=TRANSITION_OPTIONS,
        index=trans_idx,
        key=f"{key_prefix}_transition",
    )

    if cs.transition != "None":
        cs.transition_secs = st.slider(
            "Transition duration (s)",
            min_value=0.1,
            max_value=1.5,
            value=cs.transition_secs,
            step=0.1,
            key=f"{key_prefix}_trans_dur",
        )
    return cs


# ── Audio player ──────────────────────────────────────────────────────────────

def audio_player(song_path: str) -> None:
    """Embed an HTML5 audio player for the selected song."""
    try:
        with open(song_path, "rb") as f:
            data = f.read()
        ext = os.path.splitext(song_path)[1].lower().lstrip(".")
        mime_map = {"mp3": "audio/mpeg", "wav": "audio/wav", "m4a": "audio/mp4",
                    "aac": "audio/aac", "ogg": "audio/ogg", "flac": "audio/flac"}
        mime = mime_map.get(ext, "audio/mpeg")
        b64 = base64.b64encode(data).decode()
        st.markdown(
            f'<audio controls style="width:100%">'
            f'<source src="data:{mime};base64,{b64}" type="{mime}"></audio>',
            unsafe_allow_html=True,
        )
    except Exception as e:
        st.warning(f"Cannot preview audio: {e}")


# ── Summary table ──────────────────────────────────────────────────────────────

def render_summary_table(settings: list[CardSetting]) -> None:
    """Display a styled summary of all card timings."""
    if not settings:
        return

    rows = [cs.summary_row() for cs in settings]
    st.dataframe(
        rows,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Card":         st.column_config.TextColumn("Card Name", width="large"),
            "In (s)":       st.column_config.TextColumn("In (s)", width="small"),
            "Out (s)":      st.column_config.TextColumn("Out (s)", width="small"),
            "Duration (s)": st.column_config.TextColumn("Duration (s)", width="small"),
            "Effect":       st.column_config.TextColumn("Effect"),
            "Transition":   st.column_config.TextColumn("Transition"),
        },
    )


# ── Progress log ──────────────────────────────────────────────────────────────

def build_log_widget() -> tuple:
    """Return (container, log_fn) for streaming log output."""
    container = st.empty()
    lines = []

    def log(msg: str):
        lines.append(msg)
        container.code("\n".join(lines[-30:]), language=None)

    return container, log


# ── Styled header ─────────────────────────────────────────────────────────────

def page_header() -> None:
    st.markdown(
        f"""
        <div style="background:linear-gradient(90deg,#0D0D0D,#1A1A2E);
            padding:20px 28px; border-radius:12px; margin-bottom:8px;
            border-left: 5px solid {BRAND_ORANGE};">
            <span style="font-size:28px; font-weight:900; color:white; letter-spacing:2px;">
                🏏 CricReels Assembler
            </span>
            <span style="font-size:13px; color:#aaa; margin-left:16px;">
                Build • Animate • Export
            </span>
        </div>
        """,
        unsafe_allow_html=True,
    )


def section_header(title: str, icon: str = "") -> None:
    st.markdown(
        f"""<div style="border-left:4px solid {BRAND_ORANGE};
            padding:6px 14px; margin:18px 0 10px 0;
            background:rgba(255,107,0,0.07); border-radius:0 8px 8px 0;">
            <strong style="font-size:16px;">{icon}  {title}</strong>
        </div>""",
        unsafe_allow_html=True,
    )
