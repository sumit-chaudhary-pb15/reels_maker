"""
app.py  –  Reels Creator Studio
A Streamlit app to download YouTube videos and edit audio layers for content creation.

Run:  streamlit run app.py
"""

import os
import re
import subprocess
import threading
import time
from pathlib import Path
from typing import Optional

import streamlit as st

# ─────────────────────────────────────────────
# Config
# ─────────────────────────────────────────────
DOWNLOADS_DIR = Path(__file__).parent / "downloads"
DOWNLOADS_DIR.mkdir(exist_ok=True)

# ─────────────────────────────────────────────
# Page config  (must be first Streamlit call)
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="Reels Studio",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ─────────────────────────────────────────────
# Custom CSS
# ─────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=DM+Mono:wght@400;500&display=swap');

:root {
    --bg:        #0a0a0f;
    --surface:   #13131a;
    --border:    #1e1e2e;
    --accent:    #ff4d6d;
    --accent2:   #ff8c42;
    --text:      #e8e8f0;
    --muted:     #6b6b7e;
    --success:   #3ecf8e;
    --warning:   #f5a623;
}

html, body, [data-testid="stAppViewContainer"] {
    background-color: var(--bg) !important;
    font-family: 'Syne', sans-serif;
    color: var(--text);
}

[data-testid="stAppViewContainer"] > .main { background: var(--bg); }
[data-testid="stHeader"] { background: transparent !important; }
[data-testid="stSidebar"] { background: var(--surface) !important; }

button[data-baseweb="tab"] {
    font-family: 'Syne', sans-serif !important;
    font-weight: 700 !important;
    font-size: 0.85rem !important;
    letter-spacing: 0.08em !important;
    text-transform: uppercase;
    color: var(--muted) !important;
    padding: 0.75rem 1.5rem !important;
    transition: all 0.2s;
}
button[data-baseweb="tab"][aria-selected="true"] {
    color: var(--accent) !important;
    border-bottom: 2px solid var(--accent) !important;
}

input, textarea {
    background: var(--surface) !important;
    border: 1px solid var(--border) !important;
    border-radius: 8px !important;
    color: var(--text) !important;
    font-family: 'DM Mono', monospace !important;
}

[data-testid="stButton"] > button {
    background: linear-gradient(135deg, var(--accent), var(--accent2)) !important;
    color: white !important;
    border: none !important;
    border-radius: 8px !important;
    font-family: 'Syne', sans-serif !important;
    font-weight: 700 !important;
    font-size: 0.85rem !important;
    letter-spacing: 0.06em !important;
    text-transform: uppercase;
    padding: 0.6rem 1.4rem !important;
    transition: opacity 0.2s, transform 0.1s !important;
}
[data-testid="stButton"] > button:hover { opacity: 0.88; transform: translateY(-1px); }

.card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 1.25rem 1.5rem;
    margin-bottom: 1rem;
}
.card-accent  { border-left: 3px solid var(--accent); }
.card-success { border-left: 3px solid var(--success); }
.card-warning { border-left: 3px solid var(--warning); }

.label {
    font-size: 0.7rem;
    font-weight: 700;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: var(--muted);
    margin-bottom: 0.3rem;
}

.file-chip {
    display: inline-block;
    background: var(--border);
    border-radius: 20px;
    padding: 0.2rem 0.75rem;
    font-family: 'DM Mono', monospace;
    font-size: 0.78rem;
    color: var(--text);
    margin: 0.2rem;
}
.file-chip.mp4  { border-left: 3px solid var(--accent); }
.file-chip.mp3  { border-left: 3px solid var(--success); }
.file-chip.other{ border-left: 3px solid var(--muted); }

.hero { text-align: center; padding: 2.5rem 1rem 1.5rem; }
.hero h1 {
    font-size: 2.8rem;
    font-weight: 800;
    letter-spacing: -0.02em;
    background: linear-gradient(135deg, var(--accent), var(--accent2));
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin: 0;
}
.hero p { color: var(--muted); font-size: 1rem; margin-top: 0.5rem; }

hr { border-color: var(--border) !important; margin: 1.5rem 0; }

video { border-radius: 10px; border: 1px solid var(--border); }

[data-testid="metric-container"] {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 0.75rem !important;
}
[data-testid="stMetricLabel"] { color: var(--muted) !important; font-size: 0.72rem !important; text-transform: uppercase; letter-spacing: 0.1em; }
[data-testid="stMetricValue"] { color: var(--text) !important; font-family: 'Syne', sans-serif !important; font-weight: 700 !important; }

::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-track { background: var(--bg); }
::-webkit-scrollbar-thumb { background: var(--border); border-radius: 3px; }
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────
# Utilities
# ─────────────────────────────────────────────

def check_ffmpeg() -> bool:
    try:
        subprocess.run(["ffmpeg", "-version"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        return False


def check_ytdlp() -> bool:
    try:
        import yt_dlp  # noqa
        return True
    except ImportError:
        return False


def validate_youtube_url(url: str) -> bool:
    youtube_regex = re.compile(
        r'(https?://)?(www\.|m\.)?'
        r'(youtube\.com/(watch\?v=|embed/|v/|shorts/|live/)|youtu\.be/)'
        r'[\w-]+',
        re.IGNORECASE
    )
    return bool(youtube_regex.match(url))


def list_mp4_files() -> list:
    return sorted(DOWNLOADS_DIR.glob("*.mp4"))


def list_all_media() -> list:
    exts = ["*.mp4", "*.mp3", "*.m4a", "*.wav", "*.mkv", "*.webm"]
    files = []
    for ext in exts:
        files.extend(DOWNLOADS_DIR.glob(ext))
    return sorted(files)


def human_size(path: Path) -> str:
    try:
        s = path.stat().st_size
        for unit in ["B", "KB", "MB", "GB"]:
            if s < 1024:
                return f"{s:.1f} {unit}"
            s /= 1024
        return f"{s:.1f} GB"
    except Exception:
        return "—"


def time_to_seconds(t: str) -> Optional[float]:
    t = t.strip()
    if not t:
        return None
    if ":" in t:
        parts = t.split(":")
        try:
            if len(parts) == 3:
                return int(parts[0]) * 3600 + int(parts[1]) * 60 + float(parts[2])
            elif len(parts) == 2:
                return int(parts[0]) * 60 + float(parts[1])
        except ValueError:
            return None
    try:
        return float(t)
    except ValueError:
        return None


def get_video_duration(path: Path) -> Optional[float]:
    try:
        result = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration",
             "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
            capture_output=True, text=True, timeout=10
        )
        return float(result.stdout.strip())
    except Exception:
        return None


def format_duration(secs: Optional[float]) -> str:
    if secs is None:
        return "—"
    secs = int(secs)
    h, rem = divmod(secs, 3600)
    m, s = divmod(rem, 60)
    if h:
        return f"{h}:{m:02d}:{s:02d}"
    return f"{m}:{s:02d}"


# ─────────────────────────────────────────────
# Download logic (background thread)
# ─────────────────────────────────────────────

def run_download(url: str, quality: str, audio_only: bool):
    import yt_dlp

    st.session_state["dl_status"] = "running"
    st.session_state["dl_log"] = []

    def log(msg):
        st.session_state["dl_log"].append(msg)

    outtmpl = str(DOWNLOADS_DIR / "%(title)s.%(ext)s")

    if audio_only:
        ydl_opts = {
            "format": "bestaudio/best",
            "outtmpl": outtmpl,
            "quiet": True,
            "postprocessors": [{"key": "FFmpegExtractAudio", "preferredcodec": "mp3", "preferredquality": "192"}],
        }
    else:
        if quality == "best":
            fmt = "best[ext=mp4]/best"
        elif quality in ["1080p", "720p", "480p", "360p"]:
            h = quality[:-1]
            fmt = f"bestvideo[height<={h}]+bestaudio/best[height<={h}]/best"
        else:
            fmt = "best"
        ydl_opts = {
            "format": fmt,
            "outtmpl": outtmpl,
            "quiet": True,
            "merge_output_format": "mp4",
        }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            log(f"📋  Title: {info.get('title', 'Unknown')}")
            log(f"⏱  Duration: {format_duration(info.get('duration'))}")
            log(f"👁  Views: {info.get('view_count', 0):,}")
            log("⬇️  Downloading…")
            ydl.download([url])
            log("✅  Download complete!")
            st.session_state["dl_status"] = "done"
    except Exception as e:
        log(f"❌  Error: {str(e)}")
        st.session_state["dl_status"] = "error"


# ─────────────────────────────────────────────
# Audio edit functions
# ─────────────────────────────────────────────

def mute_outside_range(input_path: Path, start: str, end: str, output_path: Path):
    audio_filter = (
        f"volume=enable='between(t,{start},{end})':volume=1,"
        f"volume=enable='not(between(t,{start},{end}))':volume=0"
    )
    cmd = ["ffmpeg", "-y", "-i", str(input_path), "-af", audio_filter, "-c:v", "copy", "-c:a", "aac", str(output_path)]
    result = subprocess.run(cmd, capture_output=True, text=True)
    return result.returncode == 0, result.stderr


def trim_clip(input_path: Path, start: str, end: str, output_path: Path):
    cmd = ["ffmpeg", "-y", "-i", str(input_path), "-ss", start, "-to", end, "-c", "copy", str(output_path)]
    result = subprocess.run(cmd, capture_output=True, text=True)
    return result.returncode == 0, result.stderr


def extract_audio_segment(input_path: Path, start: str, end: str, output_path: Path):
    cmd = ["ffmpeg", "-y", "-i", str(input_path), "-ss", start, "-to", end, "-vn", "-acodec", "libmp3lame", "-q:a", "2", str(output_path)]
    result = subprocess.run(cmd, capture_output=True, text=True)
    return result.returncode == 0, result.stderr


def remove_audio(input_path: Path, output_path: Path):
    cmd = ["ffmpeg", "-y", "-i", str(input_path), "-c:v", "copy", "-an", str(output_path)]
    result = subprocess.run(cmd, capture_output=True, text=True)
    return result.returncode == 0, result.stderr


# ─────────────────────────────────────────────
# Session state init
# ─────────────────────────────────────────────

for key, default in {"dl_status": "idle", "dl_log": []}.items():
    if key not in st.session_state:
        st.session_state[key] = default


# ─────────────────────────────────────────────
# HERO
# ─────────────────────────────────────────────

st.markdown("""
<div class="hero">
    <h1>🎬 REELS STUDIO</h1>
    <p>Download · Edit · Export — your full content pipeline in one place</p>
</div>
""", unsafe_allow_html=True)

ffmpeg_ok = check_ffmpeg()
ytdlp_ok  = check_ytdlp()
if not ffmpeg_ok or not ytdlp_ok:
    missing = []
    if not ffmpeg_ok: missing.append("`brew install ffmpeg`")
    if not ytdlp_ok:  missing.append("`pip install yt-dlp`")
    st.warning(f"⚠️  Missing dependencies: {', '.join(missing)}")

# ─────────────────────────────────────────────
# TABS
# ─────────────────────────────────────────────

tab_dl, tab_edit, tab_library = st.tabs(["⬇  Download", "✂  Edit Audio", "📁  Library"])


# ══════════════════════════════════════════════
# TAB 1 — DOWNLOAD
# ══════════════════════════════════════════════

with tab_dl:
    col_form, col_log = st.columns([1, 1], gap="large")

    with col_form:
        st.markdown('<div class="label">YouTube URL</div>', unsafe_allow_html=True)
        url = st.text_input("url", placeholder="https://youtube.com/watch?v=...", label_visibility="collapsed")

        c1, c2 = st.columns(2)
        with c1:
            st.markdown('<div class="label">Quality</div>', unsafe_allow_html=True)
            quality = st.selectbox("quality", ["best", "1080p", "720p", "480p", "360p"], label_visibility="collapsed")
        with c2:
            st.markdown('<div class="label">Mode</div>', unsafe_allow_html=True)
            mode = st.selectbox("mode", ["Video + Audio", "Audio only (MP3)"], label_visibility="collapsed")

        audio_only = mode == "Audio only (MP3)"
        st.markdown("<br>", unsafe_allow_html=True)

        if st.button("⬇  Download Now", use_container_width=True):
            if not url.strip():
                st.error("Please enter a URL.")
            elif not validate_youtube_url(url.strip()):
                st.error("❌ Not a valid YouTube URL.")
            elif not ytdlp_ok:
                st.error("yt-dlp not installed.")
            else:
                st.session_state["dl_status"] = "running"
                st.session_state["dl_log"] = ["🔍 Fetching video info…"]
                t = threading.Thread(target=run_download, args=(url.strip(), quality, audio_only), daemon=True)
                t.start()
                st.rerun()

        if st.session_state["dl_status"] == "running":
            with st.spinner("Downloading…"):
                time.sleep(1.5)
                st.rerun()

    with col_log:
        st.markdown('<div class="label">Download Log</div>', unsafe_allow_html=True)
        if st.session_state["dl_log"]:
            log_html = '<div class="card" style="font-family:\'DM Mono\',monospace;font-size:0.82rem;line-height:2;">'
            for line in st.session_state["dl_log"]:
                log_html += f"{line}<br>"
            log_html += "</div>"
            st.markdown(log_html, unsafe_allow_html=True)
        else:
            st.markdown('<div class="card" style="color:var(--muted);font-size:0.85rem;">Log will appear here once you start a download.</div>', unsafe_allow_html=True)

        if st.session_state["dl_status"] == "done":
            st.success("✅ Ready — head to the Edit or Library tab!")
            if st.button("Reset", key="reset_dl"):
                st.session_state["dl_status"] = "idle"
                st.session_state["dl_log"] = []
                st.rerun()


# ══════════════════════════════════════════════
# TAB 2 — EDIT AUDIO
# ══════════════════════════════════════════════

with tab_edit:
    mp4_files = list_mp4_files()

    if not mp4_files:
        st.markdown('<div class="card card-warning" style="color:var(--muted);">No .mp4 files found in <code>downloads/</code>. Download a video first.</div>', unsafe_allow_html=True)
    else:
        col_pick, col_preview = st.columns([1, 1], gap="large")

        with col_pick:
            st.markdown('<div class="label">Select Video</div>', unsafe_allow_html=True)
            file_names    = [f.name for f in mp4_files]
            selected_name = st.selectbox("video", file_names, label_visibility="collapsed")
            selected_path = DOWNLOADS_DIR / selected_name
            duration      = get_video_duration(selected_path)

            ic1, ic2, ic3 = st.columns(3)
            ic1.metric("Duration", format_duration(duration))
            ic2.metric("Size",     human_size(selected_path))
            ic3.metric("Format",   selected_path.suffix.upper().strip("."))

            st.markdown("---")

            st.markdown('<div class="label">Operation</div>', unsafe_allow_html=True)
            operation = st.selectbox(
                "operation",
                [
                    "🔇 Mute outside range  (keep full video)",
                    "✂️  Trim clip  (cut to range only)",
                    "🎵 Extract audio only  (MP3)",
                    "🔕 Remove all audio  (silent video)",
                ],
                label_visibility="collapsed",
            )

            needs_range = "Remove" not in operation

            if needs_range:
                st.markdown("---")
                st.markdown('<div class="label">Time Range  (HH:MM:SS or plain seconds)</div>', unsafe_allow_html=True)
                tc1, tc2 = st.columns(2)
                with tc1:
                    st.markdown('<div class="label">Start</div>', unsafe_allow_html=True)
                    start_t = st.text_input("start", placeholder="e.g. 00:00:10 or 10", label_visibility="collapsed")
                with tc2:
                    st.markdown('<div class="label">End</div>', unsafe_allow_html=True)
                    end_t = st.text_input("end", placeholder="e.g. 00:00:30 or 30", label_visibility="collapsed")

                s_secs = time_to_seconds(start_t) if start_t else None
                e_secs = time_to_seconds(end_t)   if end_t   else None
                if s_secs is not None and e_secs is not None:
                    if e_secs <= s_secs:
                        st.warning("⚠️ End time must be after start time.")
                    elif duration and e_secs > duration:
                        st.warning(f"⚠️ End time exceeds video duration ({format_duration(duration)}).")
                    else:
                        clip_len = e_secs - s_secs
                        st.markdown(
                            f'<div class="card card-success" style="font-size:0.82rem;">'
                            f'Clip length: <strong>{format_duration(clip_len)}</strong> '
                            f'— {format_duration(s_secs)} → {format_duration(e_secs)}'
                            f'</div>',
                            unsafe_allow_html=True
                        )
            else:
                start_t, end_t = "", ""

            st.markdown("---")

            if st.button("▶  Process", use_container_width=True):
                ok = True
                err_msg = ""

                if needs_range:
                    if not start_t.strip() or not end_t.strip():
                        ok = False; err_msg = "Please enter both start and end times."
                    else:
                        s = time_to_seconds(start_t)
                        e = time_to_seconds(end_t)
                        if s is None or e is None:
                            ok = False; err_msg = "Invalid time format."
                        elif e <= s:
                            ok = False; err_msg = "End time must be after start time."

                if not ok:
                    st.error(err_msg)
                else:
                    base     = selected_path.stem
                    time_tag = f"{start_t.replace(':', '-')}_to_{end_t.replace(':', '-')}" if needs_range else "no_audio"

                    with st.spinner("Processing with ffmpeg…"):
                        if "Mute outside" in operation:
                            out = DOWNLOADS_DIR / f"{base}__muted_{time_tag}.mp4"
                            success, err = mute_outside_range(selected_path, start_t, end_t, out)
                        elif "Trim clip" in operation:
                            out = DOWNLOADS_DIR / f"{base}__clip_{time_tag}.mp4"
                            success, err = trim_clip(selected_path, start_t, end_t, out)
                        elif "Extract audio" in operation:
                            out = DOWNLOADS_DIR / f"{base}__audio_{time_tag}.mp3"
                            success, err = extract_audio_segment(selected_path, start_t, end_t, out)
                        else:
                            out = DOWNLOADS_DIR / f"{base}__silent.mp4"
                            success, err = remove_audio(selected_path, out)

                    if success:
                        st.success(f"✅ Saved → `{out.name}`")
                        st.session_state["last_output"] = str(out)
                    else:
                        st.error(f"❌ ffmpeg error:\n```\n{err[:500]}\n```")

        with col_preview:
            st.markdown('<div class="label">Source Preview</div>', unsafe_allow_html=True)
            try:
                st.video(str(selected_path))
            except Exception:
                st.markdown('<div class="card" style="color:var(--muted);">Preview unavailable.</div>', unsafe_allow_html=True)

            if "last_output" in st.session_state and Path(st.session_state["last_output"]).exists():
                out_path = Path(st.session_state["last_output"])
                st.markdown("---")
                st.markdown('<div class="label">Output Preview</div>', unsafe_allow_html=True)
                if out_path.suffix == ".mp4":
                    st.video(str(out_path))
                elif out_path.suffix == ".mp3":
                    st.audio(str(out_path))
                st.markdown(
                    f'<div class="card card-success" style="font-size:0.8rem;">'
                    f'📁 <code>{out_path.name}</code> &nbsp;·&nbsp; {human_size(out_path)}'
                    f'</div>',
                    unsafe_allow_html=True
                )


# ══════════════════════════════════════════════
# TAB 3 — LIBRARY
# ══════════════════════════════════════════════

with tab_library:
    all_files = list_all_media()

    if not all_files:
        st.markdown('<div class="card card-warning" style="color:var(--muted);">No media files in <code>downloads/</code> yet.</div>', unsafe_allow_html=True)
    else:
        mp4s     = [f for f in all_files if f.suffix == ".mp4"]
        mp3s     = [f for f in all_files if f.suffix == ".mp3"]
        total_mb = sum(f.stat().st_size for f in all_files) / (1024 * 1024)

        s1, s2, s3, s4 = st.columns(4)
        s1.metric("Total Files",   len(all_files))
        s2.metric("Videos (.mp4)", len(mp4s))
        s3.metric("Audio (.mp3)",  len(mp3s))
        s4.metric("Total Size",    f"{total_mb:.1f} MB")

        st.markdown("---")
        st.markdown('<div class="label">All Files</div>', unsafe_allow_html=True)

        for f in all_files:
            col_name, col_size, col_dur, col_action = st.columns([4, 1, 1, 1])
            ext = f.suffix.lower().strip(".")

            with col_name:
                chip_class = "mp4" if ext == "mp4" else ("mp3" if ext == "mp3" else "other")
                st.markdown(
                    f'<span class="file-chip {chip_class}">.{ext}</span> '
                    f'<span style="font-size:0.85rem;">{f.name}</span>',
                    unsafe_allow_html=True
                )
            with col_size:
                st.markdown(f'<span style="color:var(--muted);font-size:0.82rem;">{human_size(f)}</span>', unsafe_allow_html=True)
            with col_dur:
                if ext in ["mp4", "mkv", "webm", "mp3"]:
                    d = get_video_duration(f)
                    st.markdown(f'<span style="color:var(--muted);font-size:0.82rem;">{format_duration(d)}</span>', unsafe_allow_html=True)
            with col_action:
                if st.button("🗑", key=f"del_{f.name}", help=f"Delete {f.name}"):
                    f.unlink()
                    st.rerun()

        st.markdown("---")
        if st.button("🗑  Clear Library"):
            for f in all_files:
                f.unlink()
            st.success("Library cleared.")
            st.rerun()