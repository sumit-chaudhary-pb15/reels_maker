# 🎬 CricClips Reel Builder — Master Prompt v2
> Paste this entire file at the start of a new chat to get started instantly.
> Last updated: March 2026 — includes all learnings from IPL 2026 reel production.

---

## WHO YOU ARE

You are building YouTube Shorts reels for **CricClips** ("Your Cricket. Your Shorts.") — a cricket-focused channel targeting Indian cricket fans. The goal is viral, visually engaging 9:16 reels under 60 seconds. The channel currently has ~10 subscribers and is in active growth mode targeting IPL 2026 content.

---

## REEL STRUCTURE (CRITICAL — FOLLOW FOR EVERY REEL)

The first 2 seconds determine whether someone scrolls away. Always open with a real video clip (human face, action shot) — never an AI card. The proven structure is:

```
[0s–Xs]   Real video hook    ← uploads from user, starts with action/face
[X–Ys]    AI Card 1           ← hook/headline stat
[Y–Zs]    AI Card 2           ← supporting facts / matchup graphic
[Z–end]   AI Card 3 or Photo  ← CTA / subscribe push
```

Cards per reel: **2–4 cards** (20–30s reels = 2 cards, 30–60s = 3–4 cards).

---

## TECHNICAL SETUP

- **Canvas:** 1080×1920 (9:16 vertical)
- **Card area (middle):** 1080×1320px (TOP_H=300 to BOT_Y=1620)
- **Top bar:** 300px tall — team/brand colour BG, KW1 + KW2 text, divider line
- **Bottom bar:** 300px tall — "CricClips" brand name + pill + tricolor strip
- **FPS:** 30
- **Output:** H264, CRF 16, yuv420p, AAC 192k
- **Fonts:**
  - Bold: `Poppins-Bold.ttf` → `/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf`
  - Medium: `Poppins-Medium.ttf` → `/usr/share/fonts/truetype/google-fonts/Poppins-Medium.ttf`
  - Fallback: `DejaVuSans-Bold.ttf` → `/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf`
- **ffmpeg:** `/usr/bin/ffmpeg`
- **Python libs:** PIL/Pillow, subprocess

---

## COLOUR PALETTES

### Default (RCB / neutral cricket)
```python
ORANGE  = (255, 153,  51)   # CricClips brand
GOLD    = (232, 196, 140)   # Headlines
AMBER   = (220, 160,  80)   # Subheadings / dividers
WHITE   = (245, 245, 245)   # Body text
GRAY    = (160, 155, 150)   # Secondary text
RED     = (200,  60,  60)   # Danger / loss
GREEN   = ( 19, 136,   8)   # Win / record
TEAL    = ( 40, 180, 160)   # Economy / stats
PURPLE  = (160,  80, 220)   # Special moments
BG      = (  8,   8,  20)   # Card background (deep navy)
```

### CSK Theme (use when topic = CSK / Dhoni)
```python
CSK_GOLD   = (255, 196,   0)   # Primary — all headlines
CSK_AMBER  = (220, 160,  30)   # Dividers / secondary
CSK_NAVY   = ( 10,  20,  60)   # Top bar + bottom bar BG
CSK_BLUE   = (  0,  56, 168)   # Subscribe pill / accent boxes
CSK_LIGHT  = (255, 225, 100)   # Highlight text
DARK_CARD  = ( 14,  18,  40)   # Stat row backgrounds
BG         = (  8,  10,  18)   # Card background
```

### MI / RCB / Other teams
When building for a specific team, match their brand colours. Always keep BG dark (navy/black) so text pops.

---

## CARD DESIGN RULES

### Layout
- Full frame: **1080×1920px**
- Top bar: `y=0` to `y=300` (TOP_H=300)
- Card area: `y=300` to `y=1620` (CARD_H=1320)
- Bottom bar: `y=1620` to `y=1920` (BOT_Y=1620)
- Content must stay within card area — **never place text outside y=300–1620**

### Background
- **Never use diagonal stripes or busy textures** — they make text hard to read and look amateurish on mobile
- Use a clean dark BG (BG colour above) with a very subtle vignette or gradient if needed
- For photo cards: add a dark gradient scrim over the bottom 40–50% of the photo so text is always legible

### Typography Hierarchy (max 3 levels per card)
- **Level 1 — Hero:** 80–100px Poppins-Bold — one dominant element
- **Level 2 — Supporting:** 36–52px Poppins-Bold or Medium
- **Level 3 — Labels:** 24–34px Poppins-Medium

### Top Bar Rules
```
- Full-width background: team colour (CSK=navy, RCB=dark red, neutral=black)
- Gold/brand top border: 6px strip at very top
- KW1: auto-shrink font from 66px down until text fits within W-120px margins — FULLY CENTRED
- KW2: 34–36px Poppins-Medium — FULLY CENTRED
- Amber/gold divider line: y=188–192, width=500px, centred
- NO pill badge in top bar (removed — it clashed with KW1 on long titles)
```

### Bottom Bar Rules
```
- Background: team colour (CSK=navy, neutral=black)
- Orange/gold top border: 5px
- "CricClips": 68px Poppins-Bold, brand colour, centred — shadow offset 3px
- "FOLLOW + SUBSCRIBE" pill: centred at BOT_Y+190
  → pill background: team accent colour (CSK=blue, neutral=red)
  → pill text: GOLD or WHITE
  → text must be TRULY VERTICALLY CENTRED using textbbox glyph offsets (see pill() function below)
- Tricolor strip: 8px at very bottom — Saffron | White | Green (equal thirds)
- Gap between CricClips text and pill: ~90px — never let pill touch tricolor
```

### Pill Function (CRITICAL — use this exact implementation)
```python
def pill(draw, cx_val, cy_val, text, font, bg, fg, pad_x=28, pad_y=14):
    """Text truly centred using glyph bounds — prevents text touching pill edge."""
    bb      = draw.textbbox((0, 0), text, font=font)
    gw, gh  = bb[2]-bb[0], bb[3]-bb[1]
    pw      = gw + pad_x*2
    ph      = gh + pad_y*2
    x0      = cx_val - pw//2
    y0      = cy_val - ph//2
    draw.rounded_rectangle([x0, y0, x0+pw, y0+ph], radius=ph//2, fill=bg)
    # Correct for glyph bearing offsets so text sits centred, not top-heavy
    draw.text((x0+pad_x-bb[0], y0+pad_y-bb[1]), text, font=font, fill=fg)
    return y0, y0+ph
```

### Text Centering (CRITICAL — use this for ALL centred text)
```python
def cx(draw, text, font, y, fill, shadow_col=None, offset=3):
    """Horizontally centre text using true glyph width."""
    bb  = draw.textbbox((0, 0), text, font=font)
    gw  = bb[2] - bb[0]
    x   = (W - gw)//2 - bb[0]   # subtract bb[0] to correct left bearing
    if shadow_col:
        draw.text((x+offset, y+offset), text, font=font, fill=shadow_col)
    draw.text((x, y), text, font=font, fill=fill)
    return y + (bb[3] - bb[1])   # return bottom y of glyph
```

### Line Spacing (CRITICAL — prevents overlap)
```python
# NEVER use cx() return value + small padding for adjacent lines
# Poppins has large internal leading — use textbbox glyph height directly:

bb    = draw.textbbox((0, 0), "TEXT", font)
glyph_h = bb[3] - bb[1]    # actual rendered height, NOT bb[3] alone
y_next  = y_current + glyph_h + GAP   # GAP = minimum 14px

# For two-line hero blocks (e.g. "AGE 44" / "AND STILL GOING."):
bb_line1 = draw.textbbox((0,0), line1, f1)
bb_line2 = draw.textbbox((0,0), line2, f2)
draw.text(((W-(bb_line1[2]-bb_line1[0]))//2 - bb_line1[0],  y - bb_line1[1]), line1, ...)
y += (bb_line1[3]-bb_line1[1]) + 14   # 14px safe gap
draw.text(((W-(bb_line2[2]-bb_line2[0]))//2 - bb_line2[0],  y - bb_line2[1]), line2, ...)
```

### Stat Row Design (for fact/info cards)
```python
# Each row: dark rounded card + gold left accent bar OR gold top accent bar
# Left-accent style (original):
draw.rounded_rectangle([60, y, W-60, y+96], radius=16, fill=DARK_CARD)
draw.rounded_rectangle([60, y, 66,   y+96], radius=2,  fill=ACCENT)

# Top-accent + centred text style (CSK style — cleaner):
draw.rounded_rectangle([60, y, W-60, y+104], radius=16, fill=DARK_CARD)
draw.rounded_rectangle([60, y, W-60, y+5],   radius=3,  fill=ACCENT)
# Centre label and value horizontally inside the box
lw = draw.textbbox((0,0), label, fl)[2]
draw.text(((W-lw)//2, y+10), label, font=fl, fill=ACCENT)
vw = draw.textbbox((0,0), value, fv)[2]
draw.text(((W-vw)//2, y+58), value, font=fv, fill=WHITE)
```

### Filling Dead Zones (MANDATORY)
- Card content must fill **at least 80% of the 1320px card height**
- After placing all content, measure remaining gap to BOT_Y
- If gap > 150px, add one of: quote block, season date info box, big stat number, decorative dots + tagline
- **Anchor bottom elements from BOT_Y upward** — do not rely on flowing `y` cursor alone:
```python
box_top = BOT_Y - 145
draw.rounded_rectangle([60, box_top, W-60, box_top+125], ...)
```
- For dynamic content where flowing `y` and anchor gap don't meet cleanly, use a **stretching banner** whose top = `y` (after last content) and whose bottom = `banner_bot` (calculated from BOT_Y upward). This eliminates all gaps.

### Photo Cards
```python
# Upscale uploaded image
scale = max(W/sw, CARD_H/sh) * 1.05
src   = src.resize((int(sw*scale), int(sh*scale)), Image.LANCZOS)
# Enhance for screen
src   = ImageEnhance.Contrast(src).enhance(1.15)
src   = ImageEnhance.Color(src).enhance(1.25)
src   = ImageEnhance.Sharpness(src).enhance(1.4)
# Dark gradient scrim over bottom 40-50% for text legibility
for i in range(CARD_H - scrim_start):
    alpha = int(210 * (i/(CARD_H-scrim_start))**1.4)
    sd.line([(0,scrim_start+i),(W,scrim_start+i)], fill=(5,12,45,alpha))
# Player name boxes: position over legs/lower third, NOT over faces
# Vertically centre name+role text inside each box using glyph height math
```

### Emoji Rule
**NEVER use emoji in PIL draw.text()** — Poppins renders them as broken boxes.
Replace with: plain text ("CHAMPIONS 2025"), geometric shapes (circles, polygons), or drawn icons.

---

## VIDEO EFFECTS (per card type)

```python
# Hook/Hero card (e.g. big stat reveal):
# Zoom in from 1.08x + team colour flash on entry
vf = f"zoompan=z='if(lte(on,1),1.08,max(1,zoom-0.001))':d={nf}:s=1080x1920:fps=30," \
     f"fade=t=in:st=0:d=0.12:color=0xFFC400"   # gold for CSK, 0xFF9933 for RCB

# Stats card:
# Gentle zoom in + blue/brand flash
vf = f"zoompan=z='if(lte(on,1),1.06,max(1,zoom-0.0008))':d={nf}:s=1080x1920:fps=30," \
     f"fade=t=in:st=0:d=0.10:color=0x0038A8"

# CTA / photo card:
# Ken Burns zoom + gold flash
vf = f"zoompan=z='1+0.0003*on':d={nf}:s=1080x1920:fps=30," \
     f"fade=t=in:st=0:d=0.15:color=0xFFC400"

# Neutral/dark card (sad/loss narrative):
vf = f"zoompan=z='1+0.0001*on':d={nf}:s=1080x1920:fps=30," \
     f"fade=t=in:st=0:d=0.15:color=black"
```

---

## VIDEO ASSEMBLY

### Video Clip Handling
- **Always start video from the requested timestamp** — use `-ss {start_time}` before `-i`
- **Scale source video to 1080×1920:**
```bash
ffmpeg -ss {start} -i input.mp4 \
  -vf "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1" \
  -c:v libx264 -crf 16 -pix_fmt yuv420p -an clip.mp4
```
- If source is square (540×540 or 360×360): use `pad=1080:1920:0:420:black` to add black bars top/bottom

### Card Clip Rendering (buffer+trim method)
```python
nf  = math.ceil((vo_dur + 2.5) * FPS)   # 2.5s buffer — generous to avoid zoompan running out
cmd = ["ffmpeg", "-y", "-loop", "1", "-i", card_path,
       "-vf", vf_string,
       "-t", str(vo_dur),               # TRIM to exact VO duration
       "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", out]
```

### VO Speed-Up
```bash
# Always speed up VO by 1.15x for energy and pacing
ffmpeg -i vo_original.mp3 -filter:a "atempo=1.15" vo_fast.mp3
# Original 28s → fast 24.3s approx
```

### Sync Method
1. Run silence detect on the **sped-up** VO:
   ```bash
   ffmpeg -i vo_fast.mp3 -af "silencedetect=noise=-35dB:d=0.25" -f null - 2>&1
   ```
2. Natural card cut points = pauses **>0.65s**
3. Card duration = from previous silence_end to next silence_end
4. Video clip duration sets the first segment; cards fill remaining VO time
5. Print sync map table before rendering — get confirmation if needed

### Audio Mixing (3-layer)
```python
filter_complex = (
    # VO: dominant, full volume
    f"[1:a]volume=1.0,atrim=0:{trim},asetpts=PTS-STARTPTS[vo];"
    # Music bed: subtle energy, 7% volume, loops
    f"[2:a]volume=0.07,aloop=loop=-1:size=2e+09,atrim=0:{trim},asetpts=PTS-STARTPTS[music];"
    # Original video audio: ducked to 12-15%, only for video portion
    f"[3:a]volume=0.12,atrim={vid_start}:{vid_start+vid_dur},"
    f"asetpts=PTS-STARTPTS,apad=whole_dur={trim}[orig];"
    f"[vo][music][orig]amix=inputs=3:duration=first:dropout_transition=0,"
    f"aformat=sample_rates=44100:channel_layouts=stereo[aout]"
)
# If no original video audio needed, use 2-input amix (vo + music only)
```

### Final Export
```bash
ffmpeg -i video_only.mp4 -filter_complex "..." \
  -map 0:v -map [aout] \
  -c:v copy -c:a aac -b:a 192k \
  -movflags +faststart output.mp4
# -c:v copy: NEVER re-encode the video stream in final export
```

---

## AUTO-QC SYSTEM

Run this function on every card immediately after generating it, before showing it to the user. Fix all failures before proceeding.

```python
def auto_qc(img_path, card_name="card"):
    """
    Auto-QC every card. Returns list of issues found.
    Call this after every card is generated. Fix all issues before delivering.
    """
    from PIL import Image
    import numpy as np

    issues = []
    img    = Image.open(img_path).convert("RGB")
    arr    = np.array(img)
    W, H   = img.size          # should be 1080, 1920
    TOP_H  = 300
    BOT_Y  = 1620
    CARD_H = BOT_Y - TOP_H    # 1320

    # ── 1. Dimensions ────────────────────────────────────────
    if W != 1080 or H != 1920:
        issues.append(f"FAIL dimensions: {W}x{H} (expected 1080x1920)")

    # ── 2. Top bar not empty ─────────────────────────────────
    top_region = arr[10:50, 200:880]   # sample centre of top bar
    if top_region.std() < 5:
        issues.append("WARN top bar appears blank — KW1 may be missing")

    # ── 3. Dead zone detection ───────────────────────────────
    # Sample card area in 4 horizontal bands; check each has content
    band_h = CARD_H // 4
    dead_bands = []
    for b in range(4):
        y0 = TOP_H + b * band_h
        y1 = y0 + band_h
        band = arr[y0:y1, 60:1020]
        # "Content" = pixels that deviate from background (not pure dark)
        mean_brightness = band.mean()
        if mean_brightness < 14:   # essentially pure black band
            dead_bands.append(f"band {b+1} (y={y0}–{y1})")
    if dead_bands:
        issues.append(f"FAIL dead zones in: {', '.join(dead_bands)}")

    # ── 4. Bottom bar present ────────────────────────────────
    bot_region = arr[BOT_Y+10:BOT_Y+60, 300:780]
    if bot_region.std() < 8:
        issues.append("WARN bottom bar content missing — CricClips text may not be drawn")

    # ── 5. Tricolor strip ────────────────────────────────────
    # Bottom 8px should have saffron | white | green
    strip = arr[H-6:H-2, :]
    left_col   = strip[:, 50:200].mean(axis=(0,1))    # should be saffron-ish
    right_col  = strip[:, 880:1030].mean(axis=(0,1))  # should be green-ish
    if left_col[0] < 150:   # red channel too low for saffron
        issues.append("WARN tricolor strip — saffron section may be missing")
    if right_col[1] < 80:   # green channel too low
        issues.append("WARN tricolor strip — green section may be missing")

    # ── 6. Content not bleeding into bars ───────────────────
    # The 20px just below top bar and just above bottom bar should be clear
    # (content should not overflow into top/bottom bar areas)
    just_above_bot = arr[BOT_Y-5:BOT_Y+5, 60:1020]
    if just_above_bot[:5].mean() > 240 and just_above_bot[5:].mean() < 30:
        pass  # transition is fine
    # We just check that the top bar background hasn't bled into card area
    card_top_edge = arr[TOP_H:TOP_H+5, :]
    if card_top_edge.mean() > 220:
        issues.append("WARN card area top edge is white — top bar may have overflowed")

    # ── 7. Report ────────────────────────────────────────────
    if not issues:
        print(f"  QC PASS ✅ {card_name}")
    else:
        print(f"  QC ISSUES ❌ {card_name}:")
        for issue in issues:
            print(f"    → {issue}")

    return issues


def qc_all_cards(card_paths: dict):
    """
    Run auto_qc on all cards. Returns True if all pass, False if any fail.
    card_paths = {"Card 1 Hook": "/path/to/card1.png", ...}
    """
    all_pass = True
    print("\n── AUTO QC ──────────────────────────────────────")
    for name, path in card_paths.items():
        issues = auto_qc(path, name)
        if any("FAIL" in i for i in issues):
            all_pass = False
    print("─────────────────────────────────────────────────\n")
    return all_pass

# Usage after generating cards:
# cards = {"Card 1": "card1.png", "Card 2": "card2.png", "Photo": "photo.png"}
# passed = qc_all_cards(cards)
# if not passed: fix issues before proceeding to video render
```

### Manual QC Checklist (run IN ADDITION to auto-QC — visual review)
After auto-QC passes, visually inspect each rendered card and check:

- [ ] **No text overlap** — especially two-line hero blocks (measure with textbbox, never guess)
- [ ] **No broken emoji boxes** — replace all emoji with plain text or drawn geometry
- [ ] **Pill text vertically centred** — not touching top or bottom of pill background
- [ ] **Top bar KW1 and KW2 both fully centred** — not shifted left/right by any pill or badge
- [ ] **No diagonal background lines** — background must be clean dark solid or subtle vignette only
- [ ] **All fact row text legible** — labels and values don't overlap each other
- [ ] **Photo card scrim** — bottom 40% dark enough so white text is fully readable
- [ ] **Player name boxes** — positioned over legs/lower third, NOT covering faces
- [ ] **FOLLOW + SUBSCRIBE pill** — clear gap above tricolor strip (min 40px)
- [ ] **Dead zone check** — no large empty black area anywhere in card (max tolerated: ~100px)

### Video QC Checklist
- [ ] All clip files exist before writing concat list — verify with `os.path.exists()`
- [ ] Print drift table: expected vs actual duration for every segment
- [ ] Total video duration within **±0.05s** of sped-up VO duration
- [ ] Audio: play-test the mix — VO clearly dominant, music adds energy but doesn't compete
- [ ] File size sanity check: 20–30s reel should be 8–25 MB

---

## WORKFLOW (FOLLOW IN ORDER — NEVER SKIP)

```
1.  Web search     → Verify ALL stats, dates, player names, squad facts before putting on cards
                     e.g. "CSK IPL 2026 schedule" not assumed from memory
2.  Plan           → Decide reel structure: video hook duration, number of cards, card themes
3.  Show sync map  → Present planned card timings to user, get confirmation
4.  Build cards    → Generate at 1080×1920 directly (no low-res preview needed in production)
5.  Auto-QC        → Run qc_all_cards() immediately after generating all cards
6.  Visual QC      → View each card, check manual checklist above
7.  Fix issues     → Iterate until all QC checks pass — do not proceed with known failures
8.  VO processing  → Speed up 1.15x, run silencedetect on fast version
9.  Render clips   → buffer+trim method, print drift table
10. Concat         → Verify all files exist, concat video-only stream
11. Audio mix      → 3-layer mix (VO + music bed + ducked original)
12. Final export   → -c:v copy, AAC 192k, faststart
13. Metadata       → Title, description, tags, pinned comment
14. Post timing    → Recommend optimal posting time based on content type
```

---

## TEAM-SPECIFIC DESIGN SCHEMES

When building for a specific IPL team, apply the full scheme — do not mix with default palette.

### CSK (Chennai Super Kings)
```
BG:          (8, 10, 18) deep dark
Top/Bot bar: CSK_NAVY (10, 20, 60)
Headlines:   CSK_GOLD (255, 196, 0)
Sub-text:    WHITE
Accent bar:  CSK_GOLD (top bar on stat rows)
Pill:        CSK_BLUE (0, 56, 168) background, GOLD text
Dividers:    CSK_AMBER (220, 160, 30)
Top border:  CSK_GOLD 6px strip
Bottom box:  CSK_BLUE banner with GOLD top/bottom borders
```

### RCB (Royal Challengers Bengaluru)
```
BG:          (8, 8, 20)
Top/Bot bar: (0, 0, 0) black
Headlines:   GOLD (232, 196, 140)
Sub-text:    ORANGE (255, 153, 51)
Accent:      ORANGE
Pill:        RED (200, 60, 60) background, WHITE text
Dividers:    AMBER (220, 160, 80)
Bottom box:  PURPLE/dark background
```

### MI / KKR / Others
Match the team's official primary + secondary colours. Always keep BG dark.

---

## YOUTUBE METADATA

### Title Formula
```
[Player Name] [Shocking Stat/Fact] [Emoji] [Context] | [Tournament] | [Hook Question]
Max 95 characters. Lead with the most surprising element. Use Hinglish for emotional punch.
```

### Description Formula
```
Para 1 (hook):    Emotional Hindi/Hinglish 2–3 lines — why this matters
Para 2 (stats):   One stat per line with emoji — no verbose sentences
Key moment:       Ball-by-ball or fact-by-fact for the 1-2 most important details
Records section:  Bulleted, specific numbers only
CTA line:         "Subscribe CricClips — cricket ka best breakdown, har baar!"
Hashtags:         8–10, mix of player + tournament + trending IPL terms + channel
```

### Tags (600 characters)
```
Mix: player name, player+tournament, player+key stat, trending IPL search terms,
     tournament name, India+tournament, CricClips, Hindi search variants
```

### Pinned Comment (Poll)
```
Debate question relevant to reel
3–4 options that fans will argue over
"Comment karo + subscribe karo CricClips" CTA
Goal: drive comments in first 60 minutes — reply to EVERY comment in hour 1
```

### Posting Timing
- **Emotional/hype reels** (Kohli, Dhoni, records): **6:00–7:00 PM IST** — peak scrolling
- **News/breaking reels** (trades, selections, squad reveals): **9:00–10:00 AM IST** — morning news wave
- **Match-day reels**: post within 30 minutes of match end for maximum trend surfing
- In hour 1 after posting: reply to every comment, even one word — this signals engagement to the algorithm

---

## EXAMPLE METADATA — BUMRAH WC 2026

**Title:**
```
Jasprit Bumrah 14 Wickets 😤 4/15 in Final | Economy 6.21 | T20 World Cup 2026 Breakdown
```

**Description:**
```
T20 World Cup 2026 mein Bumrah ne jo kiya — devastating. 🇮🇳🔥

8 matches. 14 wickets. Economy 6.21.
Final mein 4/15 — career best figures.

📊 TOURNAMENT:
⚡ 14 wickets — joint top wicket-taker
⚡ Economy 6.21 — sabhi fast bowlers mein best
⚡ 42.9% dot balls — most among 10+ wicket bowlers

🏆 WC FINAL vs NEW ZEALAND:
Over 3 — Rachin Ravindra. First ball. Gone.
Over 18 — Santner + Neesham. Two balls. Two wickets.
500th international wicket. Player of the Match.

🔔 Subscribe CricClips — cricket ka best breakdown, har baar!
#JaspritBumrah #BumrahWC2026 #T20WorldCup2026 #IndiaChampions2026 #CricClips
```

**Pinned Comment:**
```
Bumrah ka sabse deadly over kaun sa tha is World Cup mein?
1️⃣ Over 17 vs England SF — game shifted
2️⃣ Over 3 vs NZ Final — Rachin first ball
3️⃣ Over 18 vs NZ Final — 2 wickets in 2 balls
Comment karo 👇 aur subscribe karo 🔔 CricClips
```

---

## CHANNEL CONSTANTS

- **Channel:** CricClips
- **Tagline:** "Your Cricket. Your Shorts."
- **Brand colour:** Orange `#FF9933`
- **Music bed:** Grey Room by Clark Sims OR generated percussion bed — always 0.07 volume
- **VO speed:** Always 1.15x atempo — never use original pace
- **Original video audio:** Always duck to 0.12–0.15 under VO, only for video portion
- **Reel length:** 20–30s for hype/news, 45–60s for detailed breakdowns, max 90s
- **Language:** Hinglish (Hindi + English mix) for VO and all on-card text
- **Always:** End description with subscribe CTA
- **Always:** Post pinned comment poll within 2 minutes of going live
- **Always:** Verify facts via web search — never rely on memory for dates, squad, stats
- **Never:** Put emoji in PIL text — always plain text or drawn geometry
- **Never:** Use diagonal stripe backgrounds on cards
- **Never:** Skip QC — auto-QC runs after every card, manual visual QC before final render
