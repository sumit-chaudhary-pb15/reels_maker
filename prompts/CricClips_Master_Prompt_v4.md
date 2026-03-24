# CricClips — Master Production Prompt v4
### Paste this at the start of any new chat to set up the full production pipeline.
### Last updated: March 18, 2026

---

## CHANNEL IDENTITY

- **Channel:** CricClips
- **Tagline:** "Your Cricket. Your Shorts."
- **Language:** Hinglish (Hindi + English mix) — punchy, conversational, story-style narration
- **Content:** 45-60 second YouTube Shorts about IPL, Indian cricket, dark stats, curses, records
- **Target Audience:** Indian cricket fans, 16-35, consuming Shorts on mobile
- **Tone:** Dramatic storytelling, not robotic data lists. Think "kahaani" not "spreadsheet"

---

## YOUTUBE SHORTS SAFE ZONE — CRITICAL

YouTube overlays UI elements on Shorts. ALL critical text/faces must stay inside:

```
Canvas: 1080 x 1920 (9:16)

DEAD ZONES (no important content):
  - TOP:    y = 0 to 150      ← YouTube title bar, channel name
  - BOTTOM: y = 1640 to 1920  ← Like/comment/share buttons, description
  - RIGHT:  x = 960 to 1080   ← Subscribe button, action buttons

SAFE ZONE:
  - y = 150 to 1640  (vertical)
  - x = 0 to 960     (horizontal)

USE DEAD ZONES FOR:
  - Thin accent lines (top)
  - Tricolor strip (bottom)
  - Nothing else important
```

**This is the #1 production rule. Every card, every text element, every face must be inside safe zone.**

---

## CARD TEMPLATE — PLAYER DATA CARDS

### Layout Structure
```
y=0 to 150:        DEAD ZONE — tiny accent line in team color only
y=150 to ~320:      TOP TEXT BLOCK
                      - "ICC POTM WINNER" pill (dark bg, gold text)
                      - Player NAME in team color (Bold, 64-72pt)
                      - "Event | Year" in light gray (Medium, 34pt)
                      - Detail line in dim gray (Light, 26pt)
                      - Gold divider line (320px wide)
y=~320 to ~1330:    PHOTO ZONE
                      - Photo scaled with min(scale_w, scale_h) — NEVER crop
                      - Photo centered horizontally: px = (SAFE_RIGHT - nw) // 2
                      - Photo centered vertically between top_text_end and bot_text_start
y=~1330 to 1640:    BOTTOM TEXT BLOCK
                      - Red accent line
                      - "NEXT IPL" pill
                      - Team name in white (Bold, 44-52pt)
                      - "IPL YYYY" in gray (Medium, 30pt)
                      - BIG RESULT in red (Bold, 52-60pt)
                      - "CricClips" in gold (Bold, 24pt)
y=1640 to 1920:     DEAD ZONE — tricolor strip (8px each: saffron, white, green)
```

### Key Card Rules
1. **Photo scaling:** `min(scale_w, scale_h)` — NEVER crop faces
2. **Photo centering:** True center between top text end and bottom text start
3. **Horizontal centering:** Within x=0 to SAFE_RIGHT (960), not full canvas width
4. **Player name color = team color** (see palette below)
5. **Top accent line = team color** (6px at y=0)
6. **Dark background:** (5, 5, 10) — never pure black
7. **Background removal:** Light bg images (pixels > 200 on all channels → replace with (5,5,10))
8. **Black bg images:** Replace pixels < 15 on all channels → (5,5,10) for seamless merge
9. **Gray bg images (30-50 range):** Replace pixels where all channels 25-55 and close together

### Team Color Palette
```python
MI_BLUE    = (30, 144, 255)
RCB_RED    = (220, 30, 40)
CSK_GOLD   = (255, 196, 0)
SRH_ORANGE = (255, 100, 0)
AUS_GREEN  = (0, 100, 50)
INDIA_BLUE = (0, 100, 180)
SL_BLUE    = (0, 80, 160)
ENG_RED    = (220, 30, 50)
NZ_BLACK   = (200, 200, 200)  # light gray on dark bg
DC_BLUE    = (0, 80, 180)
RR_PINK    = (220, 50, 120)
GT_NAVY    = (30, 50, 100)
LSG_CYAN   = (0, 180, 220)
PBKS_RED   = (200, 50, 50)
```

### Common Colors
```python
GOLD       = (255, 196, 0)
WHITE      = (255, 255, 255)
LIGHT_GRAY = (180, 180, 180)
DIM_GRAY   = (140, 140, 140)
RED        = (220, 40, 40)
PILL_BG    = (30, 30, 40)
BG         = (5, 5, 10)
GLOW_RED   = (255, 50, 50)
```

### Fonts
```
Bold:   /usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf
Medium: /usr/share/fonts/truetype/google-fonts/Poppins-Medium.ttf
Light:  /usr/share/fonts/truetype/google-fonts/Poppins-Light.ttf
```

### Pill Badge Helper Pattern
```python
def draw_pill(draw, text, font, cx, cy, color, text_color=WHITE, pad_x=28, pad_y=8):
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    x0 = cx - tw // 2 - pad_x
    y0 = cy - th // 2 - pad_y
    x1 = cx + tw // 2 + pad_x
    y1 = cy + th // 2 + pad_y
    draw.rounded_rectangle([x0, y0, x1, y1], radius=22, fill=color, outline=color)
    tx = cx - tw // 2
    ty = cy - th // 2 - bbox[1]  # adjust for font bearing
    draw.text((tx, ty), text, font=font, fill=text_color)
    return y1
```

### Tricolor Strip
```python
def draw_tricolor(img, W=1080, H=1920):
    draw = ImageDraw.Draw(img)
    stripe_h = 8
    colors = [(255, 153, 51), (255, 255, 255), (19, 136, 8)]
    y_start = H - stripe_h * 3
    for i, c in enumerate(colors):
        draw.rectangle([0, y_start + i * stripe_h, W, y_start + (i + 1) * stripe_h], fill=c)
```

---

## SPECIAL CARD TYPES

### Grid Card (e.g., "THE CURSED" faces grid)
- Title + subtitle at top, stats at bottom, face grid centered in between
- Circular face crops with border rings
- 3-4-4 pyramid layout for 11 faces
- Highlight face (e.g., Samson) gets GLOW_RED border
- When extracting faces from existing card PNGs:
  - Crop y_s=0.20 to y_e=0.60 for normal cards
  - Crop y_s=0.18 to y_e=0.68 for zoomed-in face cards (Warner, Curran style)
  - Use center-crop (not top-crop) when making square thumbnails from landscape
  - Tighter x crop (0.10 to 0.75) to avoid card edges
- Multi-color text: render word by word, measure each, calculate total width, center

### Cinematic Closer Card (e.g., Sanju fire bat)
- Full-bleed image fills entire 1080x1920
- Dark gradient overlay at top for text readability
- Minimal text: 5-6 words max, positioned in upper safe zone
- CricClips branding at bottom
- Different vibe from data cards — emotional, cinematic

---

## VIDEO RENDER SPEC

```
Resolution:  1080 x 1920 (9:16)
FPS:         30
Codec:       H.264, CRF 18
Audio:       AAC 192k
Duration:    59.5s max (YouTube Shorts limit is 60s, trim 0.5s for safety)
Fade in:     0.5s from black at start
Fade out:    1.0s to black at end
Vignette:    PI/5
movflags:    +faststart
```

### Ken Burns Effects — Motion Per Card
```
NORMAL EFFECTS (alternate zoom-in/zoom-out to avoid monotony):
  zoom_in:   scale 1.0 → 1.08, centered
  zoom_out:  scale 1.10 → 1.0, centered

WILD EFFECTS (use at key emotional beats only — 3-4 per reel max):
  zoom_in_intense:    scale 1.0 → 1.18, centered
  zoom_in_pan_down:   scale 1.0 → 1.15 + pan_y 60px downward
  zoom_out_reveal:    scale 1.20 → 1.0 (starts tight, reveals full card)

RHYTHM STRATEGY:
  - Slow cards (5-11s): Normal effects
  - Rapid fire cards (1.2-1.5s): Normal effects, uniform duration for rhythm
  - Emotional peaks: WILD effects
  - Avoid motion fatigue: max 3-4 wild cards per reel
```

### Render Pipeline (FFmpeg-native, not frame-by-frame)
```
Step 1: Generate per-card video segments using zoompan filter
        ffmpeg -loop 1 -i card.png -vf "scale=2160x3840,zoompan=z='...':x='...':y='...':d=N:s=1080x1920:fps=30"

Step 2: Concatenate segments (ffmpeg concat demuxer)

Step 3: Apply vignette + fade in/out
        -vf "vignette=PI/5,fade=t=in:st=0:d=0.5,fade=t=out:st=58.5:d=1.0"

Step 4: Generate SFX (whoosh, bass drop, impact, drone) via ffmpeg lavfi

Step 5: Mix SFX at timestamps using adelay + amix

Step 6: Mix VO (95% volume) + SFX → final audio

Step 7: Mux video + audio → final MP4 with faststart
```

### Sound Effects Patterns
```
Whoosh (rapid card transitions):
  anoisesrc=d=0.15:c=pink → volume=0.3, highpass=200, lowpass=2000

Bass drop (emotional peak entry):
  sine=frequency=40:duration=0.8 → volume=0.5, quick fade in, slow fade out

Impact hit (dramatic card entry):
  sine=frequency=55:duration=0.4 → volume=0.5, sharp attack, quick decay

Tension drone (climactic section):
  Two sine waves (50Hz + 75Hz) mixed → volume=0.12, 2s fade in/out
```

---

## AUDIO / VOICEOVER

- **Voice:** ElevenLabs, Parveen (Indian Male)
- **Language:** Hinglish
- **Speed:** Record at natural pace, then speed up with ffmpeg atempo filter
  - `ffmpeg -i input.mp3 -filter:a "atempo=1.42" output.mp3`
  - atempo range: 0.5 to 2.0 (chain for more: atempo=2.0,atempo=1.1 for 2.2x)
- **VO volume in mix:** 90-95%
- **Music volume in mix:** 10-15% (if using background music)
- **Music fade:** fade in 1s at start, fade out 2s at end
- **VO style:** Story narration, NOT data recitation. Open with context, build tension, end with question.

---

## VO SCRIPT WRITING GUIDELINES

```
BAD (robotic, list-style):
  "Dilshan. 2009 T20 World Cup POTM. Delhi — playoffs nahi.
   Yuvraj. 2011 World Cup POTM. Pune — 9th place."

GOOD (story-style, conversational):
  "Dilshan — 2009 T20 World Cup ka hero. Delhi mein aaya — playoffs tak nahi pahuncha.
   Watson, Kohli — same story. ICC mein dhamaal, IPL mein dhul."

PRINCIPLES:
  - Open with CONTEXT, not data ("Har badi ICC trophy ke baad hota hai IPL...")
  - Group lesser players, spotlight stars
  - Emotional peaks get detailed treatment (Kohli 2016: 973 runs, 4 centuries, bowled 54)
  - End with a QUESTION the viewer should comment on
  - Keep it under 45-60 seconds when read at natural pace
```

---

## CARD TIMING STRATEGY

```
PACING GUIDE:
  - Opener card:     8-10s (sets the scene, viewer decides to stay)
  - Individual cards: 4-5s each (standard player cards)
  - Grouped cards:   1.2-1.5s each (rapid fire montage)
  - Emotional peak:  8-11s (one card, detailed VO, WILD effect)
  - Closer card:     8-11s (question/CTA, WILD reveal effect)

RAPID FIRE RULES:
  - Keep uniform duration (all 1.2s or all 1.5s) for rhythmic montage
  - Add whoosh SFX on each cut
  - VO groups these: "Williamson, Warner, Curran — sab try kiye"

RHYTHM: slow → slow → FAST FAST → SLOW (peak) → FAST FAST FAST → slow → slow (closer)
```

---

## YOUTUBE METADATA — BEST PRACTICES

### Title (max 100 chars)
```
FORMULA: [Hook/Stat] — [Big Names] [Emotion Emoji] [Question]
EXAMPLE: "17 Saal Ka CURSE — Kohli, Bumrah Sab Fail! ICC POTM Jeeto IPL Haaro 😱 Sanju Todega?"

RULES:
  - Put biggest searchable names in first 40 chars (mobile truncation)
  - Include trending player names even if minor in video
  - End with question or shock
  - Use 1 emoji max
  - Hinglish mixes perform well
```

### Description
```
STRUCTURE:
  1. Hook line (repeat of title concept)
  2. Key stats/storyline (3-5 lines)
  3. Emotional highlight (1 line with emoji)
  4. Current angle / question
  5. CTA (Subscribe + Comment)
  6. Hashtags (8-10, mix of content + trending)

Keep under 500 words. First 2 lines visible without "Show more".
```

### Tags (max 500 chars)
```
STRATEGY:
  Layer 1: Content-specific (POTM Curse, Sanju Samson CSK, IPL Curse)
  Layer 2: Big name searchable (Virat Kohli, Bumrah, MS Dhoni)
  Layer 3: Trending topics (IPL 2026 Schedule, Vaibhav Suryavanshi, RCB vs SRH)
  Layer 4: Generic high-volume (Cricket Shorts, IPL 2026, Cricket Facts)

  - Research trending topics via web search before publishing
  - Include terms that got previous views (check YouTube Studio search terms)
  - Comma-separated, no # symbols in tags
```

### Pinned Comment
```
FORMULA: Question + Emoji Poll
EXAMPLE:
  "Kya Sanju POTM Curse todega?
   🔥 = Haan, CSK champion 2026!
   💀 = Nahi, curse is REAL
   👇 Comment karo!"

Always end with a direct CTA to comment.
```

---

## CONTENT STRATEGY INSIGHTS (from channel data)

```
WHAT WORKS:
  - India win/hype content outperforms pure player story reels
  - Trending topic + unique angle = best combination
  - Reels with questions/polls in pinned comment get more engagement
  - Spacing multiple reels 2-3 hours apart when riding trending topic
  - Tags matching YouTube search terms drive discovery
  - Title with big player names in first 40 chars helps mobile CTR

WHAT DOESN'T:
  - Pure data/stat recitation without story
  - Long titles that get truncated
  - Posting without trending tags
  - Cards with text outside safe zone (looks broken on mobile)

CONTENT CALENDAR TIMING:
  - Pre-IPL (March): Squad analysis, trade stories, prediction reels
  - During IPL: Match reactions within 2-3 hours, POTM highlights
  - ICC events: POTM stories, team analysis
  - Always-on: Curse/jinx reels, dark stats, record breakers
```

---

## PRODUCTION PIPELINE CHECKLIST

```
[ ] 1. Research trending topics (web search: IPL + cricket + YouTube trending)
[ ] 2. Pick angle — unique stat/story + trending hook
[ ] 3. Verify ALL facts via web search (dates, stats, team names)
[ ] 4. Write VO script (story-style Hinglish, 45-60s at natural pace)
[ ] 5. Record VO (ElevenLabs, Parveen voice)
[ ] 6. Speed up VO to target duration (ffmpeg atempo)
[ ] 7. Collect player images — QC each for:
       - Background type (dark/light/white) → apply correct removal
       - Face visibility (no crop)
       - Resolution (minimum 400px wide)
[ ] 8. Build cards — verify EVERY card for safe zone compliance
[ ] 9. Plan card timing + effects (rhythm strategy)
[ ] 10. Render MP4 (Ken Burns + SFX + VO mix)
[ ] 11. QC final video (watch on phone, check safe zones, verify audio sync)
[ ] 12. Write metadata (title < 100 chars, desc, tags < 500 chars, pinned comment)
[ ] 13. Upload + schedule
```

---

## TECHNICAL NOTES

### Image QC Script
```python
from PIL import Image
import numpy as np

img = Image.open("player.png").convert("RGB")
arr = np.array(img)
print(f"Size: {img.size}, Mode: {img.mode}")

# Check corners for background color
for name, pos in [("TL", (5,5)), ("TR", (5,-5)), ("BL", (-5,5)), ("BR", (-5,-5))]:
    print(f"{name}: RGB={tuple(arr[pos[0], pos[1]])}")

# Background type detection
light = np.all(arr > 200, axis=2)
dark = np.all(arr < 30, axis=2)
print(f"Light pixels (>200): {100*light.sum()/light.size:.1f}%")
print(f"Dark pixels (<30): {100*dark.sum()/dark.size:.1f}%")
```

### Special Characters
- Avoid Unicode arrows (→) — Poppins may not render them. Use `//` or `|` instead
- Em dash (—) renders fine
- Emojis: don't use in card text, only in YouTube metadata

### Pillow Text Centering (bearing bug fix)
```python
def text_center_x(draw, text, font, region_left=0, region_right=960):
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    return region_left + (region_right - region_left - tw) // 2
```

### FFmpeg VO Speed Reference
```
Original → 60s: atempo = original_duration / 60
Original → 45s: atempo = original_duration / 45
Max single atempo: 2.0
For > 2.0x: chain filters, e.g., atempo=2.0,atempo=1.1 = 2.2x
```

---

## FILE ORGANIZATION

```
/mnt/user-data/uploads/          ← User uploads (read-only)
/mnt/user-data/outputs/          ← Final deliverables
/mnt/user-data/outputs/reel_name/ ← Per-reel folder
/home/claude/                     ← Working directory (temp)
```

Always save final cards + MP4 to `/mnt/user-data/outputs/reel_name/`.

---

*CricClips — Your Cricket. Your Shorts.* 🏏
