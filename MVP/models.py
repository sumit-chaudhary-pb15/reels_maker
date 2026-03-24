# ─────────────────────────────────────────────────────────────────────────────
# models.py  —  Typed dataclasses shared across all modules
# ─────────────────────────────────────────────────────────────────────────────

from dataclasses import dataclass, field
from typing import Optional
from constants import KB_DIRECTION_OPTIONS, DEFAULT_EFFECT, DEFAULT_TRANSITION, DEFAULT_TRANSITION_SECS


@dataclass
class WordTimestamp:
    """Single word with its start/end time from Whisper."""
    word:  str
    start: float   # seconds
    end:   float   # seconds

    def label(self) -> str:
        return f"{self.word}  [{self.start:.2f}s – {self.end:.2f}s]"


@dataclass
class CardSetting:
    """All configuration for a single card (image or video clip)."""
    card_name:          str
    card_path:          str
    is_video:           bool

    # Timing — set either via word timestamp pick or manual entry
    time_in:            float = 0.0    # seconds into the final reel
    time_out:           float = 5.0   # seconds into the final reel
    timing_mode:        str   = "word" # "word" | "custom"

    # Word-timestamp references (indices into WordTimestamp list)
    word_in_index:      Optional[int] = None
    word_out_index:     Optional[int] = None

    # Visual effect
    effect:             str   = DEFAULT_EFFECT
    transition:         str   = DEFAULT_TRANSITION
    transition_secs:    float = DEFAULT_TRANSITION_SECS

    @property
    def duration(self) -> float:
        return max(0.0, self.time_out - self.time_in)

    def summary_row(self) -> dict:
        return {
            "Card":         self.card_name,
            "In (s)":       f"{self.time_in:.2f}",
            "Out (s)":      f"{self.time_out:.2f}",
            "Duration (s)": f"{self.duration:.2f}",
            "Effect":       self.effect,
            "Transition":   self.transition,
        }


@dataclass
class AudioSettings:
    """Music + voiceover mix configuration."""
    song_path:        Optional[str] = None
    use_voiceover:    bool          = False
    voiceover_path:   Optional[str] = None
    vo_volume:        float         = 0.80   # 0.0 – 1.0
    music_volume:     float         = 0.40   # 0.0 – 1.0


@dataclass
class ProjectConfig:
    """Top-level project config assembled from the UI before generation."""
    project_path:   str
    cards_dir:      str
    voiceover_path: Optional[str]
    output_path:    str
    card_settings:  list = field(default_factory=list)   # list[CardSetting]
    audio:          AudioSettings = field(default_factory=AudioSettings)
    total_duration: float = 0.0
