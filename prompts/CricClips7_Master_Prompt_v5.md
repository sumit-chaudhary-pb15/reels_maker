# 🎬 CricClips7 — Master Prompt v4
> Import this at the start of every new chat to resume instantly.
> Last updated: March 22, 2026 — post ROAR'26 event day.
> Channel: **CricClips7** | "Your Cricket. Your Shorts."

---

## ⚠️ GOLDEN RULES — READ BEFORE ANYTHING ELSE

1. **NEVER build, render or produce any file (PNG, MP4, script) without explicit user approval**
2. **ALWAYS web search first** — never trust memory for squad, stats, player news
3. **ONE card at a time** — show, wait for feedback, then move to next
4. **ALWAYS ask card style** before building (see Card Style Decision below)
5. **ALWAYS confirm sync map** before touching any file

---

## 🔄 MANDATORY WORKFLOW (never skip steps)

```
STEP 1 → Web search        Verify ALL facts, trending topics, player names
STEP 2 → Plan sync map     Present card plan to user — number of cards, images, text
STEP 3 → Ask card style    Single image OR split card? (see Card Style Decision)
STEP 4 → WAIT              User must say "confirm" / "go" before any file is built
STEP 5 → Build card 1      Show to user. Wait for feedback. Apply all changes.
STEP 6 → Repeat            Only move to next card after current one is approved
STEP 7 → VO script         Only after ALL cards approved
STEP 8 → Metadata          Title, desc, tags — only after VO approved
STEP 9 → Video render      Only after everything above is approved
```

---

## 🎨 CARD STYLE DECISION (ask every time)

Before building ANY card, ask the user:

**Question 1:** How many images do you have for this card?
- One image → **Single Image Card**
- Two images → **Split Card**
- No image → **AI Card** (gradient BG + text/stats only)

**Question 2 (if Split Card):** What layout do you prefer?
- A) Side by side — left and right, gold divider
- B) Offset — right image starts 20px lower and ends 20px earlier than left
- C) Reference style — like the Dhoni+Jadeja card (staggered, dark BG, no divider)

**Never assume the card style. Always ask.**

---

## 📐 YOUTUBE SAFE ZONES — CRITICAL

```
CANVAS:     1080 × 1920 px (9:16 vertical)

TOP BAR:    y = 0   → y = 240    ← YouTube UI overlaps here on some devices
                                   KW1 + KW2 + divider go here — decorative only
SAFE ZONE:  y = 240 → y = 1620   ← ALL photos, text, faces, stat rows go HERE
BOTTOM BAR: y = 1620 → y = 1920  ← YouTube buttons overlap here
                                   CricClips7 + pill + tricolor go here

HORIZONTAL: x = 80  → x = 980    ← YouTube right-side buttons at x=990+
                                   ALL text and badges must stay within this range
```

### Why This Matters
- Content outside `y=240–1620` gets cut by YouTube UI on most phones
- Text outside `x=80–980` gets covered by like/comment/share buttons
- These values were measured directly from production reference cards — not estimates

### Photo Zone Specifics
```
Photo safe area height:  1620 - 240 = 1380px total
Typical text overlay:    Bottom of photo, y=1490–1545
Top text overlay:        y=248–320 (just below top bar)
Gap fill needed when:    Photo height < 1380px after scaling to 1080w
```

---

## 🖼️ SINGLE IMAGE CARD — Rules

```python
# Scale photo to 1080px wide, preserve aspect ratio — NEVER stretch
ph = int(photo.height * (1080 / photo.width))
photo_sc = photo.resize((1080, ph), Image.LANCZOS)

# Crop to safe zone height (1380px max)
crop_h = min(ph, 1380)
canvas.alpha_composite(photo_sc.crop((0, 0, 1080, crop_h)), (0, TOP_H))

# If photo shorter than 1380px → fill gap with team colour gradient
if ph < 1380:
    for y in range(TOP_H + ph, BOT_Y):
        t = (y - TOP_H - ph) / max(1, BOT_Y - TOP_H - ph)
        c = blend(TEAM_COLOUR, DARK_BG, t)
        draw.line([(0,y),(1080,y)], fill=(*c,255))

# Dark scrim — bottom 35-40% of photo (for text legibility)
scrim_start = TOP_H + int(crop_h * 0.62)
for y in range(scrim_start, TOP_H + crop_h):
    alpha = int(220 * ((y - scrim_start) / (TOP_H + crop_h - scrim_start))**0.55)
    sd.line([(0,y),(1080,y)], fill=(0,0,0,alpha))

# Light scrim — top 110px of photo (when text placed at top)
for y in range(TOP_H, TOP_H + 110):
    alpha = int(150 * (1 - (y - TOP_H) / 110))
    sd.line([(0,y),(1080,y)], fill=(0,0,0,alpha))
```

**Text overlay positions:**
- Single bottom line: `y = 1490–1545` (adjust based on photo height)
- Top line only: `y = 248–320`
- Multi-line bottom: work upward from `y = 1555`

**Black vignette detection (Dhoni-type photos):**
```python
# Scan upward from bottom for brightness > 8
for y in range(orig_H-1, 0, -10):
    pixels = [photo.getpixel((x, y)) for x in [200,400,500,700]]
    bright = sum((p[0]+p[1]+p[2])//3 for p in pixels)//4
    if bright > 8:
        crop_top = y  # crop everything above this
        break
```

---

## ✂️ SPLIT CARD — Rules

### Layout Options

**Option A — Side by side with divider:**
```
Left photo:  x=0    to x=540, y=TOP_H to BOT_Y
Right photo: x=540  to x=1080, y=TOP_H to BOT_Y
Gold divider: x=536 to x=544, y=TOP_H to BOT_Y (8px wide)
```

**Option B — Offset (production proven):**
```
Left photo:  starts at PHOTO_ZONE_TOP,      ends at PHOTO_ZONE_BOT
Right photo: starts at PHOTO_ZONE_TOP + 20, ends at PHOTO_ZONE_BOT - 20
NO divider line
```

**Option C — Reference style (Dhoni+Jadeja):**
```
Dark warm BG: DARK_BG = (22, 16, 8)
Left photo:  y=TOP_H+200 (lower start)
Right photo: y=TOP_H+20  (higher start)
Gold vertical divider: x=536-544
Staggered vertical positions — dramatic offset look
```

### Split Card Text Positioning
```python
# Top label — centred across FULL width
TOP_LABEL_Y = TOP_H + 8  # adjust to taste with user feedback

# Photo zone calculation
PHOTO_ZONE_TOP = TOP_H + top_label_height + 20   # 20px gap after label
PHOTO_ZONE_BOT = BOT_Y - name_height - 20 - btm_line_height - 20

# Name labels — 20px after bottom of each photo
sanju_name_y = s_y + s_crop + 20
dube_name_y  = d_y + d_crop + 20

# Bottom line — 20px after name labels
btm_line_y = max(sanju_name_y, dube_name_y) + name_height + 20
```

### Half-centering helper (REQUIRED for split cards)
```python
def cx_text_half(draw, text, font, y, fill, x_start, x_end, shadow_col=None, offset=2):
    """Centre text within a horizontal range."""
    bb = draw.textbbox((0,0), text, font=font)
    x  = x_start + (x_end - x_start - (bb[2]-bb[0]))//2 - bb[0]
    if shadow_col:
        draw.text((x+offset, y+offset), text, font=font, fill=shadow_col)
    draw.text((x, y), text, font=font, fill=fill)
```

---

## 🎨 COLOUR PALETTES

### CSK Theme
```python
CSK_GOLD   = (255, 196,   0)
CSK_AMBER  = (220, 160,  30)
CSK_NAVY   = ( 10,  20,  60)
CSK_BLUE   = (  0,  56, 168)
CSK_LIGHT  = (255, 225, 100)
DARK_CARD  = ( 18,  28,  65)
DARK_BG    = ( 22,  16,   8)   # warm dark — use for split cards
BG         = (  8,  10,  18)
WHITE      = (245, 245, 245)
ORANGE     = (255, 153,  51)
GRAY       = (160, 155, 150)
RED        = (210,  50,  50)
```

### KKR Theme
```python
KKR_PURPLE  = ( 58,  16, 120)
KKR_GOLD    = (180, 140,  30)
KKR_GOLD_LT = (220, 175,  50)
KKR_DARK    = ( 18,   8,  35)
KKR_GRAD1   = ( 35,  10,  80)
DARK_CARD   = ( 28,  10,  58)
```

### RCB / MI / Other Teams
Match team's official primary + secondary colours. Always keep BG dark.

---

## 🏗️ CARD STRUCTURE TEMPLATES

### Top Bar (y=0 → y=240)
```python
TOP_H = 240

# Gradient: dark → team colour
for y in range(TOP_H):
    t = y / TOP_H
    c = blend((3, 8, 30), CSK_NAVY, t)
    draw.line([(0,y),(W,y)], fill=(*c,255))

# Gold top border 6px
draw.rectangle([0, 0, W, 6], fill=(*CSK_GOLD,255))

# KW1 — auto-shrink from 70px until fits W-100px margins — at y=20
for sz in range(70, 28, -2):
    f = ImageFont.truetype(POPPINS_BOLD, sz)
    bb = draw.textbbox((0,0), kw1, f)
    if bb[2]-bb[0] <= W-100: break
cx_text(draw, kw1, f, 20, CSK_GOLD, shadow_col=(0,0,0))

# KW2 — 30px Poppins-Medium — at y=108
f2 = ImageFont.truetype(POPPINS_MEDIUM, 30)
cx_text(draw, kw2, f2, 108, WHITE)

# Gold divider — 500px wide centred — at y=175
draw.rectangle([(W-500)//2, 175, (W+500)//2, 180], fill=(*CSK_AMBER,255))
```

### Bottom Bar (y=1620 → y=1920)
```python
BOT_Y = 1620

draw.rectangle([0, BOT_Y, W, H], fill=(*CSK_NAVY,255))
draw.rectangle([0, BOT_Y, W, BOT_Y+5], fill=(*ORANGE,255))  # orange border

# CricClips7 — 68px Poppins-Bold, orange, y=BOT_Y+38
f_brand = ImageFont.truetype(POPPINS_BOLD, 68)
cx_text(draw, "CricClips7", f_brand, BOT_Y+38, ORANGE, shadow_col=(0,0,0))

# FOLLOW+SUBSCRIBE pill — y=BOT_Y+198
f_pill = ImageFont.truetype(POPPINS_BOLD, 30)
pill(draw, W//2, BOT_Y+198, "FOLLOW + SUBSCRIBE", f_pill, bg=CSK_BLUE, fg=CSK_GOLD)

# Tricolor strip — 8px at very bottom
third = W // 3
draw.rectangle([0,       H-8, third,   H], fill=(255,153,51))
draw.rectangle([third,   H-8, 2*third, H], fill=(245,245,245))
draw.rectangle([2*third, H-8, W,       H], fill=(19,136,8))
```

---

## 🔧 HELPER FUNCTIONS (exact — prevents all centering bugs)

```python
def cx_text(draw, text, font, y, fill, shadow_col=None, offset=3):
    """Horizontally centre text using true glyph width."""
    bb  = draw.textbbox((0, 0), text, font=font)
    gw  = bb[2] - bb[0]
    x   = (W - gw)//2 - bb[0]
    if shadow_col:
        draw.text((x+offset, y+offset), text, font=font, fill=shadow_col)
    draw.text((x, y), text, font=font, fill=fill)
    return y + (bb[3] - bb[1])

def cx_text_half(draw, text, font, y, fill, x_start, x_end, shadow_col=None, offset=2):
    """Centre text within a horizontal range (for split cards)."""
    bb = draw.textbbox((0,0), text, font=font)
    x  = x_start + (x_end - x_start - (bb[2]-bb[0]))//2 - bb[0]
    if shadow_col:
        draw.text((x+offset, y+offset), text, font=font, fill=shadow_col)
    draw.text((x, y), text, font=font, fill=fill)

def pill(draw, cx_val, cy_val, text, font, bg, fg, pad_x=28, pad_y=14):
    """Draw pill badge with text truly vertically centred."""
    bb      = draw.textbbox((0, 0), text, font=font)
    gw, gh  = bb[2]-bb[0], bb[3]-bb[1]
    pw, ph  = gw + pad_x*2, gh + pad_y*2
    x0, y0  = cx_val - pw//2, cy_val - ph//2
    draw.rounded_rectangle([x0, y0, x0+pw, y0+ph], radius=ph//2, fill=bg)
    draw.text((x0+pad_x-bb[0], y0+pad_y-bb[1]), text, font=font, fill=fg)

def blend(c1, c2, t):
    return tuple(int(c1[i]*(1-t)+c2[i]*t) for i in range(3))

def auto_shrink_text(draw, text, max_w, start_sz=48, min_sz=24, font_path=POPPINS_BOLD):
    """Auto-shrink font until text fits within max_w."""
    for sz in range(start_sz, min_sz, -2):
        f = ImageFont.truetype(font_path, sz)
        bb = draw.textbbox((0,0), text, f)
        if bb[2]-bb[0] <= max_w:
            return f
    return ImageFont.truetype(font_path, min_sz)
```

---

## ✅ AUTO QC (run after EVERY card — non-negotiable)

```python
def auto_qc(path):
    img    = Image.open(path)
    rgb    = img.convert("RGB")
    W, H   = 1080, 1920
    issues = []

    if img.size != (W, H):
        issues.append(f"FAIL: Wrong size {img.size}")

    bright = sum(
        (rgb.getpixel((W//2, y))[0]+rgb.getpixel((W//2,y))[1]+rgb.getpixel((W//2,y))[2])//3
        for y in range(400, 1500, 100)
    ) / 12

    if bright < 5:
        issues.append("FAIL: Content zone too dark — content missing")

    name = path.split("/")[-1]
    if not issues:
        print(f"  [PASS] {name} — {img.size} bright={bright:.0f}")
    else:
        for i in issues:
            print(f"  [FAIL] {name}: {i}")
    return issues
```

### Manual Visual QC Checklist
- [ ] No text outside `y=240–1620` safe zone
- [ ] No text outside `x=80–980` safe zone
- [ ] No text overlapping faces
- [ ] No photo stretching — natural aspect ratio preserved
- [ ] Gap between photo bottom and BOT_Y filled with gradient (not hard black line)
- [ ] Dark scrim applied — bottom text fully readable over photo
- [ ] CricClips7 in bottom bar — orange, bold, centred
- [ ] Tricolor strip at very bottom
- [ ] Pill text vertically centred
- [ ] KW1 and KW2 fully centred in top bar

---

## 🎙️ VO SCRIPT RULES (ElevenLabs ready)

- **No emoji** — ElevenLabs reads them as text
- **No ₹ symbol** — write as words: "aththareh crore" (18cr)
- **No special characters:** %, #, @, &
- **Hinglish** — Hindi + English natural mix
- **Pace:** Fast, aggressive — like sports news anchor
- **ElevenLabs settings:**
  - Voice: Raj / Arjun
  - Speed: 1.05–1.1x
  - Stability: 35%
  - Clarity: 78%
  - Style Exaggeration: 65%
- "ROAR'26" → always say "ROAR twenty six"
- Pause after emotional peaks — e.g. "Thala..." (half second) "...one last dance"

---

## 📱 YOUTUBE METADATA RULES

### Title
- First **60 characters** = all that shows on mobile search — pack the most searched names here
- Lead with: Dhoni / Raina / Sanju / AR Rahman — NOT event names (ROAR'26 = nobody searches this)
- Max 95 characters total
- Hinglish emotional punch

### Tags — Always Include These Categories
```
1. Player names         → Dhoni, Thala, Raina, SanjuSamson, ShivamDube, ARRahman
2. CSK core             → CSK, ChennaiSuperKings, WhistlePodu, Yellove, YellowArmy
3. IPL 2026             → IPL2026, TataIPL, IPL, IndianPremierLeague
4. Event-specific       → Roar26, CSKRoar26, CSKEvent2026 (secondary)
5. Retirement angle     → DhoniRetirement, DhoniLastIPL, ThalaLastDance, AakhriIPL
6. Cricket Shorts algo  → CricketShorts, IPLShorts, Shorts, Cricket, CricClips7
7. Tamil/Chennai        → Tamil, Chennai, CaptainCool
```

### Posting Timing
- **Emotional/hype reels:** 6–7 PM IST
- **Breaking news:** 9–10 AM IST
- **Live event reels:** Within 30 minutes of event ending — maximum search traffic
- Reply to EVERY comment in hour 1 — even one word — signals engagement to algorithm

### Pinned Comment (post within 2 mins of going live)
- Debate question related to reel topic
- 3–4 options fans will argue over
- "Comment karo + CricClips7 subscribe karo" CTA

---

## 🗃️ REEL LIBRARY (built so far)

### Reel 1 — ROAR'26 Preview (pre-event, AI cards)
- Cards: Hook / CSK Legends Graphic / Dhoni "Thala One Last Dance" / Poll A-B-C-D
- Status: Posted (0 views — being reposted with updated metadata)

### Reel 2 — ROAR'26 Event Recap (real event photos)
- Cards: CSK Stage → Raina smiling → Hussey nets → AR Rahman piano → AR Rahman stage
- VO: "Chepauk ne aaj raat roar kiya..."
- Status: Posted

### Reel 3 — CSK Practice Session
- Cards: Prashant Veer / Sanju+Dube split (offset, no divider) / Sanju+Rutu / Dhoni+Sanju / Dhoni COMEBACK
- Split card: no divider, top label "T20 World Cup 2024 Hero", names 20px after photos
- Status: Built, pending post

---

## ⚡ TRENDING CONTEXT (March 22, 2026)

- **IPL 2026 starts:** March 28, 2026 (6 days away)
- **CSK:** Bottom finish in IPL 2025 — big comeback narrative
- **Dhoni:** Retirement debate hot — Robin Uthappa: "last yellow jersey"
- **Sanju Samson:** Traded from RR → CSK for 18 crore — T20 WC 2024 hero
- **Shivam Dube:** CSK — T20 WC 2024 hero
- **Vaibhav Suryavanshi:** Teen sensation at RR — massive youth search traffic
- **KKR:** Harshit Rana + Akash Deep both out injured — crisis reel opportunity
- **ROAR'26:** Completed tonight — Raina, Hussey, Hayden, Bravo, Vijay, Badrinath + AR Rahman live at Chepauk

---

## 🚀 HOW TO START A NEW SESSION

Say what topic/reel you want. Claude will:
1. Web search first — verify all facts
2. Present sync map — number of cards, photos, text
3. **Ask card style** — single / split / AI card
4. **Wait for your confirmation** before building anything
5. Build one card at a time with your feedback at each step

**Never assume. Never build without approval. Always ask.**
