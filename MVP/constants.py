# ─────────────────────────────────────────────────────────────────────────────
# constants.py  —  All application-wide constants for CricReels Assembler
# ─────────────────────────────────────────────────────────────────────────────

import os

# ── App meta ──────────────────────────────────────────────────────────────────
APP_TITLE       = "CricReels Assembler"
APP_ICON        = "🏏"
APP_VERSION     = "1.0.0"
APP_LAYOUT      = "wide"

# ── Default paths (user can override in sidebar) ──────────────────────────────
DEFAULT_DATA_ROOT   = os.path.expanduser("~/Desktop/reels/data")
DEFAULT_SONGS_ROOT  = os.path.expanduser("~/Desktop/reels/songs")

# ── Folder / file conventions inside each reel project ───────────────────────
CARDS_SUBFOLDER     = "cards"           # <project>/cards/  ← images + video clips
VOICEOVER_FILENAME  = "voiceover"       # <project>/voiceover.mp3 / .wav / .m4a
TIMESTAMPS_FILENAME = "timestamps.json" # <project>/timestamps.json  (whisper output)
OUTPUT_FILENAME     = "reel_output.mp4" # <project>/reel_output.mp4

# ── Supported file extensions ──────────────────────────────────────────────────
IMAGE_EXTS   = {".jpg", ".jpeg", ".png", ".webp"}
VIDEO_EXTS   = {".mp4", ".mov", ".mkv", ".avi", ".webm"}
AUDIO_EXTS   = {".mp3", ".wav", ".m4a", ".aac", ".ogg", ".flac"}
CARD_EXTS    = IMAGE_EXTS | VIDEO_EXTS   # cards can be images OR video clips

# ── Output video settings ─────────────────────────────────────────────────────
OUTPUT_WIDTH        = 1080
OUTPUT_HEIGHT       = 1920
OUTPUT_FPS          = 30
OUTPUT_VIDEO_CODEC  = "libx264"
OUTPUT_AUDIO_CODEC  = "aac"
OUTPUT_CRF          = 23          # 0=lossless … 51=worst; 18–23 is visually lossless
OUTPUT_PRESET       = "fast"      # ultrafast / superfast / veryfast / faster / fast / medium

# ── Ken Burns / effect defaults ────────────────────────────────────────────────
KB_ZOOM_RANGE       = (1.0, 1.12)   # (start_scale, end_scale)
KB_DIRECTION_OPTIONS = [
    "Zoom In (centre)",
    "Zoom Out (centre)",
    "Pan Left → Right",
    "Pan Right → Left",
    "Pan Top → Bottom",
    "Pan Bottom → Top",
    "Zoom In + Pan Right",
    "Zoom In + Pan Left",
    "None (static)",
]
DEFAULT_EFFECT      = "Zoom In (centre)"

TRANSITION_OPTIONS  = [
    "None",
    "Fade to Black",
    "Cross Dissolve",
    "Slide Left",
    "Slide Right",
]
DEFAULT_TRANSITION       = "Fade to Black"
DEFAULT_TRANSITION_SECS  = 0.4     # seconds

# ── Whisper settings ───────────────────────────────────────────────────────────
WHISPER_MODEL       = "base"        # tiny / base / small / medium / large
WHISPER_LANGUAGE    = "en"
WHISPER_TASK        = "transcribe"

# ── Audio mix defaults ─────────────────────────────────────────────────────────
DEFAULT_VOICEOVER_SPLIT = 80        # % of voiceover in final mix
DEFAULT_BG_MUSIC_SPLIT  = 40        # % of bg music (remainder after VO attenuated)
MAX_VOICEOVER_SPLIT     = 100
MIN_VOICEOVER_SPLIT     = 0

# ── UI colours (used in st.markdown / card previews) ──────────────────────────
BRAND_ORANGE    = "#FF6B00"
BRAND_DARK      = "#0D0D0D"
CARD_BG         = "#1A1A2E"
ACCENT_GOLD     = "#FFD700"

# ── Thumbnail preview dimensions (pixels, for display in Streamlit) ───────────
THUMB_W = 180
THUMB_H = 320

# ── Session-state keys ────────────────────────────────────────────────────────
SK_PROJECT_PATH     = "project_path"
SK_SONGS_PATH       = "songs_path"
SK_TIMESTAMPS       = "timestamps"        # list[WordTimestamp]
SK_CARD_SETTINGS    = "card_settings"     # dict[card_name → CardSetting]
SK_SELECTED_SONG    = "selected_song"
SK_USE_VOICEOVER    = "use_voiceover"
SK_VO_SPLIT         = "vo_split"
SK_GENERATE_LOG     = "generate_log"
