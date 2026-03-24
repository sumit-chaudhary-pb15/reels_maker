# ─────────────────────────────────────────────────────────────────────────────
# app.py  —  CricReels Assembler — Main Streamlit Application
#
# Run with:
#   cd ~/Desktop/reels
#   source venv_reels/bin/activate
#   streamlit run app.py
# ─────────────────────────────────────────────────────────────────────────────

from __future__ import annotations

import os
import threading
from copy import deepcopy

import streamlit as st

from constants import (
    APP_TITLE, APP_ICON, APP_LAYOUT,
    DEFAULT_DATA_ROOT, DEFAULT_SONGS_ROOT,
    SK_PROJECT_PATH, SK_SONGS_PATH, SK_TIMESTAMPS,
    SK_CARD_SETTINGS, SK_SELECTED_SONG, SK_USE_VOICEOVER,
    SK_VO_SPLIT, SK_GENERATE_LOG,
    DEFAULT_TRANSITION_SECS, DEFAULT_EFFECT, DEFAULT_TRANSITION,
    WHISPER_MODEL,
)
from models import CardSetting, AudioSettings, ProjectConfig
from file_utils import (
    validate_project, validate_songs_root,
    list_cards, list_songs, find_voiceover,
    load_timestamps, save_timestamps,
    get_output_path,
)
from transcription import transcribe_voiceover
from video_assembler import assemble_reel, compute_total_duration
from ui_components import (
    page_header, section_header,
    show_thumbnail, timing_widget, effect_widget,
    audio_player, render_summary_table, build_log_widget,
)

# ─────────────────────────────────────────────────────────────────────────────
# Page config
# ─────────────────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title=APP_TITLE,
    page_icon=APP_ICON,
    layout=APP_LAYOUT,
    initial_sidebar_state="expanded",
)


# ─────────────────────────────────────────────────────────────────────────────
# Session-state initialisation
# ─────────────────────────────────────────────────────────────────────────────
def _init_state() -> None:
    defaults = {
        SK_PROJECT_PATH:  "",
        SK_SONGS_PATH:    DEFAULT_SONGS_ROOT,
        SK_TIMESTAMPS:    [],
        SK_CARD_SETTINGS: {},
        SK_SELECTED_SONG: None,
        SK_USE_VOICEOVER: False,
        SK_VO_SPLIT:      80,
        SK_GENERATE_LOG:  [],
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


_init_state()


# ─────────────────────────────────────────────────────────────────────────────
# SIDEBAR  —  Paths & global settings
# ─────────────────────────────────────────────────────────────────────────────
def render_sidebar() -> None:
    with st.sidebar:
        st.markdown(f"## {APP_ICON} {APP_TITLE}")
        st.divider()

        # ── Project folder ─────────────────────────────────────────────────
        st.markdown("### 📁 Project Folder")
        st.caption("Path to a subfolder inside `data/`  e.g.  `~/Desktop/reels/data/ipl_reel`")

        project_input = st.text_input(
            "Project path",
            value=st.session_state[SK_PROJECT_PATH],
            placeholder=os.path.join(DEFAULT_DATA_ROOT, "my_reel"),
            key="sidebar_project_input",
        )

        if st.button("✅ Load Project", use_container_width=True):
            ok, msg = validate_project(project_input)
            if ok:
                # Only reset card settings if the project changed
                if project_input != st.session_state[SK_PROJECT_PATH]:
                    st.session_state[SK_PROJECT_PATH]  = project_input
                    st.session_state[SK_CARD_SETTINGS] = {}
                    st.session_state[SK_TIMESTAMPS]    = load_timestamps(project_input)
                else:
                    st.session_state[SK_PROJECT_PATH] = project_input
                st.success(msg)
            else:
                st.error(msg)

        if st.session_state[SK_PROJECT_PATH]:
            st.caption(f"**Active:** `{st.session_state[SK_PROJECT_PATH]}`")

        st.divider()

        # ── Songs master folder ────────────────────────────────────────────
        st.markdown("### 🎵 Songs Master Folder")
        songs_input = st.text_input(
            "Songs folder path",
            value=st.session_state[SK_SONGS_PATH],
            placeholder=DEFAULT_SONGS_ROOT,
            key="sidebar_songs_input",
        )
        if st.button("✅ Load Songs", use_container_width=True):
            ok, msg = validate_songs_root(songs_input)
            if ok:
                st.session_state[SK_SONGS_PATH] = songs_input
                st.success(msg)
            else:
                st.error(msg)

        st.divider()

        # ── Whisper model picker ───────────────────────────────────────────
        st.markdown("### 🧠 Whisper Model")
        st.selectbox(
            "Model size",
            options=["tiny", "base", "small", "medium", "large"],
            index=["tiny", "base", "small", "medium", "large"].index(WHISPER_MODEL),
            key="whisper_model_choice",
            help="Larger = more accurate but slower. 'base' is a good balance.",
        )

        st.divider()
        st.caption("CricReels Assembler v1.0")


# ─────────────────────────────────────────────────────────────────────────────
# STEP 1  —  Transcription
# ─────────────────────────────────────────────────────────────────────────────
def render_transcription_section() -> None:
    section_header("Step 1 — Voiceover Transcription", "🎙️")

    project = st.session_state[SK_PROJECT_PATH]
    if not project:
        st.info("Load a project folder from the sidebar first.")
        return

    vo_path = find_voiceover(project)
    if not vo_path:
        st.warning(
            "No voiceover file found in the project folder.  "
            "Expected a file named `voiceover.mp3` (or `.wav`, `.m4a`, etc.)"
        )
        return

    st.success(f"🎤 Voiceover found: `{os.path.basename(vo_path)}`")
    st.audio(vo_path)

    existing = st.session_state[SK_TIMESTAMPS]
    col_btn, col_status = st.columns([2, 5])

    with col_btn:
        run_transcription = st.button(
            "🔍 Generate Word Timestamps",
            use_container_width=True,
            help="Runs Whisper on your voiceover. Takes ~20–60 s on first run.",
        )

    if existing:
        with col_status:
            st.success(f"✅ {len(existing)} words loaded (from cache or previous run)")

    if run_transcription:
        model_name = st.session_state.get("whisper_model_choice", WHISPER_MODEL)
        progress_placeholder = st.empty()
        log_lines = []

        def _progress(msg: str):
            log_lines.append(msg)
            progress_placeholder.info("\n".join(log_lines))

        with st.spinner("Transcribing voiceover…"):
            try:
                words = transcribe_voiceover(vo_path, model_name=model_name, progress_cb=_progress)
                save_timestamps(project, words)
                st.session_state[SK_TIMESTAMPS] = words
                progress_placeholder.success(f"✅ Done — {len(words)} words extracted and saved.")
            except Exception as e:
                progress_placeholder.error(f"Transcription failed: {e}")

    # Preview word table
    words = st.session_state[SK_TIMESTAMPS]
    if words:
        with st.expander(f"📋 Preview word timestamps ({len(words)} words)", expanded=False):
            st.dataframe(
                [{"#": i, "Word": w.word, "Start (s)": f"{w.start:.3f}", "End (s)": f"{w.end:.3f}"}
                 for i, w in enumerate(words)],
                use_container_width=True,
                hide_index=True,
            )


# ─────────────────────────────────────────────────────────────────────────────
# STEP 2  —  Card timing + effects
# ─────────────────────────────────────────────────────────────────────────────
def _get_or_create_card_setting(card: dict, idx: int, n_cards: int) -> CardSetting:
    """Return existing CardSetting from session state or create a sensible default."""
    settings: dict = st.session_state[SK_CARD_SETTINGS]
    name = card["name"]
    if name not in settings:
        step = 5.0
        settings[name] = CardSetting(
            card_name   = name,
            card_path   = card["path"],
            is_video    = card["is_video"],
            time_in     = round(idx * step, 2),
            time_out    = round((idx + 1) * step, 2),
            timing_mode = "custom",
        )
    return settings[name]


def render_card_settings_section() -> None:
    section_header("Step 2 — Card Timing & Effects", "🎞️")

    project = st.session_state[SK_PROJECT_PATH]
    if not project:
        st.info("Load a project folder first.")
        return

    cards = list_cards(project)
    if not cards:
        st.warning("No cards found in the `cards/` subfolder.")
        return

    words = st.session_state[SK_TIMESTAMPS]
    if not words:
        st.info("💡 Run **Step 1** to generate word timestamps — then you can use them for timing. "
                "You can also set timings manually without timestamps.")

    st.caption(f"Found **{len(cards)}** card(s). Set timing and motion effect for each.")

    for idx, card in enumerate(cards):
        cs = _get_or_create_card_setting(card, idx, len(cards))

        with st.container():
            st.markdown(
                f"""<div style="background:#12121f; border:1px solid #333;
                    border-radius:12px; padding:14px 18px; margin-bottom:14px;">
                    <span style="color:#FF6B00;font-weight:800;font-size:15px;">
                        {idx + 1}. {card['name']}
                    </span>
                    {'&nbsp;&nbsp;<span style="background:#1a1a6e;color:#88aaff;'
                     'font-size:11px;padding:2px 8px;border-radius:4px;">VIDEO</span>'
                     if card['is_video'] else ''}
                </div>""",
                unsafe_allow_html=True,
            )

            col_preview, col_timing, col_effect = st.columns([1.5, 3, 2.5])

            # ── Column 1: Thumbnail ──────────────────────────────────────
            with col_preview:
                show_thumbnail(card["path"], card["is_video"], caption=card["name"])

            # ── Column 2: Timing ─────────────────────────────────────────
            with col_timing:
                st.markdown("**⏱ Timing**")
                if words:
                    cs = timing_widget(cs, words, key_prefix=f"card_{idx}")
                else:
                    # Manual-only mode — start time only; end inferred from next card
                    cs.time_in = st.number_input(
                        "Start (s)",
                        min_value=0.0,
                        value=cs.time_in,
                        step=0.1,
                        format="%.2f",
                        key=f"card_{idx}_in_manual",
                    )
                    cs.timing_mode = "custom"
                    st.caption("⏱ End time auto-inferred from next card's start")

            # ── Column 3: Effects ─────────────────────────────────────────
            with col_effect:
                st.markdown("**✨ Effects**")
                cs = effect_widget(cs, key_prefix=f"card_{idx}")

            # Persist updated settings
            st.session_state[SK_CARD_SETTINGS][card["name"]] = cs

        st.divider()



# ─────────────────────────────────────────────────────────────────────────────
# Time-out inference
# ─────────────────────────────────────────────────────────────────────────────
def infer_time_outs(settings: list, voiceover_path=None) -> list:
    """
    Set each card's time_out = next card's time_in.
    The last card's time_out = voiceover duration (if available) or time_in + 5s fallback.
    Modifies in-place and returns the list.
    """
    if not settings:
        return settings

    for i in range(len(settings) - 1):
        settings[i].time_out = settings[i + 1].time_in

    # Last card
    last = settings[-1]
    if voiceover_path and voiceover_path and __import__("os").path.isfile(voiceover_path):
        try:
            from moviepy import AudioFileClip
            with AudioFileClip(voiceover_path) as clip:
                last.time_out = clip.duration
        except Exception:
            last.time_out = last.time_in + 5.0
    else:
        last.time_out = last.time_in + 5.0

    return settings


# ─────────────────────────────────────────────────────────────────────────────
# STEP 3  —  Summary
# ─────────────────────────────────────────────────────────────────────────────
def render_summary_section() -> None:
    section_header("Step 3 — Timeline Summary", "📋")

    settings_dict: dict = st.session_state[SK_CARD_SETTINGS]
    if not settings_dict:
        st.info("Configure your cards in Step 2 to see the summary.")
        return

    settings = list(settings_dict.values())

    # Sort by time_in, then infer time_outs
    settings_sorted = sorted(settings, key=lambda cs: cs.time_in)
    vo_path = find_voiceover(st.session_state[SK_PROJECT_PATH])
    infer_time_outs(settings_sorted, vo_path)

    render_summary_table(settings_sorted)

    total = compute_total_duration(settings_sorted)
    st.markdown(
        f"""<div style="background:rgba(255,107,0,0.1);border:1px solid #FF6B00;
            padding:10px 18px;border-radius:8px;margin-top:8px;">
            <strong>Total reel duration: {total:.2f}s</strong>
        </div>""",
        unsafe_allow_html=True,
    )


# ─────────────────────────────────────────────────────────────────────────────
# STEP 4  —  Audio settings
# ─────────────────────────────────────────────────────────────────────────────
def render_audio_section() -> None:
    section_header("Step 4 — Audio & Music", "🎵")

    songs_root = st.session_state[SK_SONGS_PATH]
    songs = list_songs(songs_root) if songs_root else []

    # ── Song picker ────────────────────────────────────────────────────────
    if not songs:
        st.warning(
            "No songs found. Set your **Songs Master Folder** in the sidebar "
            "and click **Load Songs**."
        )
    else:
        song_names = [s["name"] for s in songs]
        song_paths = {s["name"]: s["path"] for s in songs}

        prev_song = st.session_state[SK_SELECTED_SONG]
        default_idx = song_names.index(prev_song) if prev_song in song_names else 0

        selected_name = st.selectbox(
            "🎶 Select background music",
            options=song_names,
            index=default_idx,
            key="audio_song_select",
        )
        st.session_state[SK_SELECTED_SONG] = selected_name

        selected_path = song_paths[selected_name]

        # Preview player
        col_player, col_vol = st.columns([3, 2])
        with col_player:
            audio_player(selected_path)
        with col_vol:
            music_vol_pct = st.slider(
                "🎚 Music volume %",
                min_value=0,
                max_value=100,
                value=40,
                step=5,
                key="music_vol_slider",
            )

    st.divider()

    # ── Voiceover toggle ───────────────────────────────────────────────────
    use_vo = st.checkbox(
        "🎤 Mix in voiceover",
        value=st.session_state[SK_USE_VOICEOVER],
        key="use_vo_checkbox",
    )
    st.session_state[SK_USE_VOICEOVER] = use_vo

    if use_vo:
        project = st.session_state[SK_PROJECT_PATH]
        vo_path = find_voiceover(project) if project else None
        if not vo_path:
            st.error("No voiceover file found in the project folder.")
        else:
            st.success(f"Voiceover: `{os.path.basename(vo_path)}`")

        col_vo, col_bg = st.columns(2)
        with col_vo:
            vo_split = st.slider(
                "🎤 Voiceover volume %",
                min_value=0,
                max_value=100,
                value=st.session_state[SK_VO_SPLIT],
                step=5,
                key="vo_split_slider",
            )
            st.session_state[SK_VO_SPLIT] = vo_split
        with col_bg:
            if songs:
                remaining = max(0, 100 - vo_split)
                st.metric("🎵 Music blends at", f"{remaining}%",
                          help="Music volume auto-adjusts to complement the voiceover")

    # Return audio settings object
    return _build_audio_settings()


def _build_audio_settings() -> AudioSettings:
    project   = st.session_state[SK_PROJECT_PATH]
    songs_root= st.session_state[SK_SONGS_PATH]
    songs     = list_songs(songs_root) if songs_root else []
    song_paths= {s["name"]: s["path"] for s in songs}

    selected_song = st.session_state[SK_SELECTED_SONG]
    song_path = song_paths.get(selected_song) if selected_song else None

    use_vo  = st.session_state[SK_USE_VOICEOVER]
    vo_path = find_voiceover(project) if project else None
    vo_vol  = st.session_state.get("vo_split_slider", 80) / 100.0
    bg_vol  = st.session_state.get("music_vol_slider", 40) / 100.0

    return AudioSettings(
        song_path      = song_path,
        use_voiceover  = use_vo and bool(vo_path),
        voiceover_path = vo_path,
        vo_volume      = vo_vol,
        music_volume   = bg_vol,
    )


# ─────────────────────────────────────────────────────────────────────────────
# STEP 5  —  Generate
# ─────────────────────────────────────────────────────────────────────────────
def render_generate_section(audio: AudioSettings) -> None:
    section_header("Step 5 — Generate Reel", "🚀")

    project = st.session_state[SK_PROJECT_PATH]
    settings_dict: dict = st.session_state[SK_CARD_SETTINGS]

    if not project or not settings_dict:
        st.info("Complete Steps 1–4 before generating.")
        return

    settings_sorted = sorted(settings_dict.values(), key=lambda cs: cs.time_in)
    vo_path = find_voiceover(project)
    infer_time_outs(settings_sorted, vo_path)
    total_dur = compute_total_duration(settings_sorted)
    output_path = get_output_path(project)

    st.markdown(
        f"Will generate a **{total_dur:.1f}s** reel with **{len(settings_sorted)}** cards.  \n"
        f"Output: `{output_path}`"
    )

    col_btn, col_warn = st.columns([2, 5])
    with col_btn:
        generate_clicked = st.button(
            "🎬 Generate MP4 Reel",
            use_container_width=True,
            type="primary",
        )

    if generate_clicked:
        config = ProjectConfig(
            project_path   = project,
            cards_dir      = os.path.join(project, "cards"),
            voiceover_path = find_voiceover(project),
            output_path    = output_path,
            card_settings  = settings_sorted,
            audio          = audio,
            total_duration = total_dur,
        )

        log_container, log_fn = build_log_widget()
        progress_bar = st.progress(0, text="Starting…")

        def _run():
            try:
                n = len(settings_sorted)
                step = 1.0 / max(n + 2, 1)
                _progress_val = [0.0]

                def _log(msg: str):
                    log_fn(msg)
                    _progress_val[0] = min(_progress_val[0] + step, 0.95)
                    progress_bar.progress(_progress_val[0], text=msg[:80])

                result = assemble_reel(config, _log)
                progress_bar.progress(1.0, text="Done!")
                st.session_state[SK_GENERATE_LOG] = ["✅ Reel generated: " + result]

            except Exception as e:
                log_fn(f"❌ ERROR: {e}")
                import traceback
                log_fn(traceback.format_exc())
                progress_bar.progress(0.0, text="Failed")

        # Run synchronously (Streamlit is single-threaded per session)
        _run()

    # Download / open button if output exists
    if os.path.isfile(output_path):
        st.success(f"✅ Output ready: `{output_path}`")
        with open(output_path, "rb") as f:
            st.download_button(
                label="⬇️ Download Reel",
                data=f,
                file_name=os.path.basename(output_path),
                mime="video/mp4",
                use_container_width=True,
            )


# ─────────────────────────────────────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────────────────────────────────────
def main() -> None:
    render_sidebar()
    page_header()

    if not st.session_state[SK_PROJECT_PATH]:
        st.info(
            "👈 **Start by entering your project folder path in the sidebar** and clicking "
            "**Load Project**.  \n\n"
            "Your folder should look like:\n"
            "```\n"
            "~/Desktop/reels/data/my_reel/\n"
            "    cards/          ← put your 9×16 images or video clips here\n"
            "    voiceover.mp3   ← your voiceover audio\n"
            "```"
        )
        return

    # ── Main page tabs ─────────────────────────────────────────────────────
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "🎙️ 1 · Transcribe",
        "🎞️ 2 · Cards & Timing",
        "📋 3 · Summary",
        "🎵 4 · Audio",
        "🚀 5 · Generate",
    ])

    with tab1:
        render_transcription_section()

    with tab2:
        render_card_settings_section()

    with tab3:
        render_summary_section()

    with tab4:
        audio = render_audio_section()

    with tab5:
        # Re-build audio settings since tab4 may not have run this render pass
        audio = _build_audio_settings()
        render_generate_section(audio)


if __name__ == "__main__":
    main()
