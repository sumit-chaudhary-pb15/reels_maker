# 🎬 CricClips7 — Master Prompt v6
> Import this at the start of every new chat to resume instantly.
> Last updated: March 24, 2026 — MI Captaincy reel session.
> Channel: **CricClips7** | "Your Cricket. Your Shorts."

---

## ⚠️ GOLDEN RULES — READ BEFORE ANYTHING ELSE

1. **NEVER build, render or produce any file (PNG, MP4, script) without explicit user approval**
2. **ALWAYS web search first** — never trust memory for squad, stats, player news
3. **ONE card at a time** — show, wait for feedback, then move to next
4. **ALWAYS ask card style** before building (see Card Style Decision below)
5. **ALWAYS confirm sync map** before touching any file
6. **ALWAYS check image dimensions** after user uploads — if too small or wrong aspect, ASK before building (see Image Dimension Check below)
7. **ALWAYS visually inspect** (`view` tool) your own output before showing to user — catch problems yourself, don't waste user's time

---

## 🔄 MANDATORY WORKFLOW (never skip steps)

```
STEP 1 → Web search        Verify ALL facts, trending topics, player names
STEP 2 → Plan sync map     Present card plan to user — number of cards, images, text
STEP 3 → Ask card style    Single image OR split card? (see Card Style Decision)
STEP 4 → WAIT              User must say "confirm" / "go" before any file is built
STEP 4b → Image check      When user uploads image, CHECK dimensions. If problematic, ASK.
STEP 5 → Build card 1      Show to user. Wait for feedback. Apply all changes.
STEP 5b → Self-QC          ALWAYS `view` the built card yourself. Fix issues BEFORE showing user.
STEP 6 → Repeat            Only move to next card after current one is approved
STEP 7 → VO script         Only after ALL cards approved
STEP 8 → Metadata          Title, desc, tags — only after VO approved
STEP 9 → Video render      Only after everything above is approved
```

---

## 📏 IMAGE DIMENSION CHECK (mandatory before building)

When the user uploads an image, **immediately check dimensions** before building anything:

```python
from PIL import Image
img = Image.open(uploaded_path)
w, h = img.size
scale = 1080 / w
scaled_h = int(h * scale)
print(f"Original: {w}x{h} | Scaled to 1080w: 1080x{scaled_h}")
print(f"Zone needs: 1380px height")
if scaled_h < 1380:
    print(f"⚠️ SHORT by {1380 - scaled_h}px — will need gradient fill or different image")
else:
    print(f"✅ FULL BLEED OK — {scaled_h - 1380}px excess, will center-crop")
```

### Decision tree:
- **Scaled height ≥ 1380px** → Full bleed mode. Proceed to build.
- **Scaled height 1100–1379px** → ASK user: "Image is X px short for full bleed. Options: A) Gradient fill below photo B) Send a taller image C) Scale by height (will crop sides)"
- **Scaled height < 1100px** → WARN user: "Image too small for a clean card. Please send a higher resolution or taller image."

**NEVER silently build with a short image and hope it looks fine. ALWAYS ask.**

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
Typical text overlay:    Bottom of photo, y=1480–1555
Top text overlay:        y=248–320 (just below top bar)
```

---

## 🖼️ SINGLE IMAGE CARD — Rules

### DEFAULT MODE: Full Bleed (photo covers entire zone)

This is the **preferred** mode. Photo must fill the entire zone from y=240 to y=1620 with **zero gaps**.

```python
PHOTO_ZONE_H = BOT_Y - TOP_H  # 1380px

photo = Image.open(path).convert("RGBA")
orig_w, orig_h = photo.size

# Scale to 1080px wide
scale = 1080 / orig_w
new_w = 1080
new_h = int(orig_h * scale)
photo_sc = photo.resize((new_w, new_h), Image.LANCZOS)

if new_h >= PHOTO_ZONE_H:
    # ✅ FULL BLEED — crop vertically to fit zone exactly
    # Bias crop toward top (30%) to keep faces visible
    excess = new_h - PHOTO_ZONE_H
    top_crop = int(excess * 0.30)
    photo_final = photo_sc.crop((0, top_crop, 1080, top_crop + PHOTO_ZONE_H))
else:
    # ⚠️ SHOULD HAVE ASKED USER FIRST — see Image Dimension Check
    # Fallback: scale by height to cover width, center-crop horizontally
    scale_h = PHOTO_ZONE_H / orig_h
    new_w2 = int(orig_w * scale_h)
    photo_sc2 = photo.resize((new_w2, PHOTO_ZONE_H), Image.LANCZOS)
    left_crop = (new_w2 - 1080) // 2
    photo_final = photo_sc2.crop((left_crop, 0, left_crop + 1080, PHOTO_ZONE_H))

# Paste DIRECTLY at y=TOP_H — MUST touch top bar, no gap
canvas.paste(photo_final, (0, TOP_H))
```

### CRITICAL FULL-BLEED RULES:
1. **Photo MUST start at exactly y=240** — no gap between top bar and photo
2. **Photo MUST end at exactly y=1620** — no gap between photo and bottom bar
3. **No gradient fill below photo** in full-bleed mode — the photo IS the background
4. **Crop bias**: default 30% from top (keeps faces). Adjust if face is at bottom of image.
5. **Use `canvas.paste()` not `canvas.alpha_composite()`** to avoid offset bugs
6. **Scrims go ON TOP of the photo** using an RGBA overlay composited after paste

### FALLBACK MODE: Gradient Fill (only when image is too short AND user approves)

```python
# Scale photo to 1080px wide, preserve aspect ratio — NEVER stretch
ph = int(photo.height * (1080 / photo.width))
photo_sc = photo.resize((1080, ph), Image.LANCZOS)

# Place photo at top of zone
canvas.alpha_composite(photo_sc.crop((0, 0, 1080, min(ph, PHOTO_ZONE_H))), (0, TOP_H))

# Fill gap below photo with team colour gradient
if ph < PHOTO_ZONE_H:
    for y in range(TOP_H + ph, BOT_Y):
        t = (y - TOP_H - ph) / max(1, BOT_Y - TOP_H - ph)
        c = blend(TEAM_COLOUR, DARK_BG, t)
        draw.line([(0,y),(1080,y)], fill=(*c,255))
```

### Scrim Application (for BOTH modes)

```python
# IMPORTANT: Draw scrims on a separate RGBA overlay, then composite
overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
od = ImageDraw.Draw(overlay)

# Dark scrim — bottom 40% of photo zone
scrim_start = TOP_H + int(PHOTO_ZONE_H * 0.58)
for y in range(scrim_start, BOT_Y):
    t = (y - scrim_start) / (BOT_Y - scrim_start)
    alpha = int(235 * t**0.45)
    od.line([(0, y), (W, y)], fill=(0, 0, 0, alpha))

# Light scrim — top 80px for blend with top bar
for y in range(TOP_H, TOP_H + 80):
    alpha = int(100 * (1 - (y - TOP_H) / 80))
    od.line([(0, y), (W, y)], fill=(0, 0, 0, alpha))

canvas = Image.alpha_composite(canvas, overlay)
draw = ImageDraw.Draw(canvas)  # refresh draw handle
```

**Text overlay positions:**
- Single bottom line: `y = 1480–1550` (on scrim, inside safe zone)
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

### MI Theme
```python
MI_BLUE    = (  0, 102, 178)
MI_DARK    = (  0,  30,  70)
MI_GOLD    = (211, 175,  55)
MI_LIGHT   = (120, 190, 255)
```

### RCB Theme
```python
RCB_RED    = (200,  20,  20)
RCB_GOLD   = (195, 155,  50)
RCB_BLACK  = ( 15,  15,  15)
```

### Common
```python
BG         = (  5,   5,  10)
WHITE      = (245, 245, 245)
ORANGE     = (255, 153,  51)
```

Match team's official primary + secondary colours. Always keep BG dark.

---

## 🏗️ CARD STRUCTURE TEMPLATES

### Top Bar (y=0 → y=240)
```python
TOP_H = 240

# Gradient: dark → team colour
for y in range(TOP_H):
    t = y / TOP_H
    c = blend((3, 8, 30), TEAM_DARK, t)
    draw.line([(0,y),(W,y)], fill=(*c,255))

# Team colour top border 6px
draw.rectangle([0, 0, W, 6], fill=(*TEAM_PRIMARY,255))

# KW1 — auto-shrink from 70px until fits W-100px margins — at y=20
f_kw1 = auto_shrink(draw, kw1, W-100, start_sz=70, min_sz=28)
cx_text(draw, kw1, f_kw1, 20, TEAM_PRIMARY, shadow_col=(0,0,0))

# KW2 — 30px Medium — at y=108
f_kw2 = ImageFont.truetype(POPPINS_MEDIUM, 30)
cx_text(draw, kw2, f_kw2, 108, WHITE)

# Team colour divider — 500px wide centred — at y=175
draw.rectangle([(W-500)//2, 175, (W+500)//2, 180], fill=(*TEAM_PRIMARY,255))
```

### Bottom Bar (y=1620 → y=1920)
```python
BOT_Y = 1620

draw.rectangle([0, BOT_Y, W, H], fill=(*TEAM_DARK,255))
draw.rectangle([0, BOT_Y, W, BOT_Y+5], fill=(*TEAM_PRIMARY,255))  # team colour border

# CricClips7 — 68px Bold, team accent colour, y=BOT_Y+38
f_brand = ImageFont.truetype(POPPINS_BOLD, 68)
cx_text(draw, "CricClips7", f_brand, BOT_Y+38, TEAM_ACCENT, shadow_col=(0,0,0))

# FOLLOW+SUBSCRIBE pill — y=BOT_Y+198
f_pill = ImageFont.truetype(POPPINS_BOLD, 30)
pill(draw, W//2, BOT_Y+198, "FOLLOW + SUBSCRIBE", f_pill, bg=TEAM_PRIMARY, fg=TEAM_ACCENT)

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

def auto_shrink(draw, text, max_w, start_sz=48, min_sz=24, font_path=POPPINS_BOLD):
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
    TOP_H, BOT_Y = 240, 1620
    issues = []

    if img.size != (W, H):
        issues.append(f"FAIL: Wrong size {img.size}")

    # Content brightness check
    bright = sum(
        (rgb.getpixel((W//2, y))[0]+rgb.getpixel((W//2,y))[1]+rgb.getpixel((W//2,y))[2])//3
        for y in range(400, 1500, 100)
    ) / 12
    if bright < 5:
        issues.append("FAIL: Content zone too dark — content missing")

    # Full-bleed junction checks
    px_top = rgb.getpixel((W//2, TOP_H + 2))
    px_bot = rgb.getpixel((W//2, BOT_Y - 5))
    top_b = (px_top[0]+px_top[1]+px_top[2])//3
    bot_b = (px_bot[0]+px_bot[1]+px_bot[2])//3
    if top_b < 3:
        issues.append(f"WARN: Possible gap at top bar (bright={top_b})")
    if bot_b < 3:
        issues.append(f"WARN: Possible gap at bottom bar (bright={bot_b})")

    name = path.split("/")[-1]
    if not issues:
        print(f"  [PASS] {name} — {img.size} bright={bright:.0f}")
    else:
        for i in issues:
            print(f"  [{'FAIL' if 'FAIL' in i else 'WARN'}] {name}: {i}")
    return issues
```

### Manual Visual QC Checklist
- [ ] **Full bleed**: Photo touches y=240 at top and y=1620 at bottom — NO black gaps
- [ ] No text outside `y=240–1620` safe zone
- [ ] No text outside `x=80–980` safe zone
- [ ] No text overlapping faces
- [ ] No photo stretching — natural aspect ratio preserved
- [ ] Dark scrim applied — bottom text fully readable over photo
- [ ] CricClips7 in bottom bar — team accent colour, bold, centred
- [ ] Tricolor strip at very bottom
- [ ] Pill text vertically centred
- [ ] KW1 and KW2 fully centred in top bar

### Self-QC Rule (MANDATORY)
After building any card, Claude MUST:
1. Run `auto_qc()` programmatically
2. Use `view` tool to visually inspect the PNG
3. If ANY issue is visible (gaps, misalignment, cut faces, unreadable text) → fix it BEFORE showing to user
4. Only present the card after both checks pass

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
- Lead with: Dhoni / Kohli / Surya / Sanju — NOT event names (ROAR'26 = nobody searches this)
- Max 95 characters total
- Hinglish emotional punch

### Tags — Always Include These Categories
```
1. Player names         → match the reel's players
2. Team core            → match the reel's team hashtags
3. IPL 2026             → IPL2026, TataIPL, IPL, IndianPremierLeague
4. Topic-specific       → match the reel's angle
5. Cricket Shorts algo  → CricketShorts, IPLShorts, Shorts, Cricket, CricClips7
```

### Posting Timing
- **Emotional/hype reels:** 6–7 PM IST
- **Breaking news:** 9–10 AM IST
- **Controversy/debate reels:** 12–2 PM IST (lunch scroll time)
- **Live event reels:** Within 30 minutes of event ending — maximum search traffic
- Reply to EVERY comment in hour 1 — even one word — signals engagement to algorithm
- Space multiple reels 2–3 hours apart when riding a trending topic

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

### Reel 4 — MI Captaincy War: Surya vs Hardik (IN PROGRESS)
- Cards: Surya hook (full bleed) / Surya vs Hardik split / Hardik record / MI MIX event / Poll
- Theme: MI Blue/Gold
- Status: Card 1 approved, building remaining cards

---

## ⚡ TRENDING CONTEXT (March 24, 2026)

- **IPL 2026 starts:** March 28, 2026 (4 days away)
- **Opener:** RCB vs SRH at Chinnaswamy, Bengaluru
- **MI captaincy debate:** Ashwin + Srikkanth publicly backing Surya over Hardik. MI MIX event — Rohit said "Number 6". MI vs KKR on March 29.
- **Dhoni:** "I'll try to play till 60" at ROAR'26 + Uthappa/Pathan say "last season". CSK vs RR March 30.
- **Virat Kohli:** Chartered flight London rumour debunked with laughing emoji. 29 off 12 in practice. Chasing 9000 IPL runs.
- **Ishan Kishan:** Named SRH interim captain (Cummins injured). Send-off drama in practice. Captains meeting March 25.
- **KKR crisis:** Harshit Rana + Akash Deep OUT for full season. Pathirana mid-April. Only 4 pacers left.
- **Vaibhav Suryavanshi:** 14-year-old RR sensation. 35-ball IPL century, U19 WC POTM. Bowlers studying him.
- **PSL vs IPL:** TTP warning to foreign players. PSL behind closed doors. Muzarabani + Shanaka ditched PSL for IPL. Naqvi threatening legal action.
- **RCB tickets:** ₹3,750 to ₹65,800. Dynamic pricing. Tickets on sale today. Chinnaswamy capacity reduced to 28K after stampede.
- **CSK:** Bottom finish 2025, Sanju Samson traded from RR (18cr), Nathan Ellis OUT injured.

---

## 🚀 HOW TO START A NEW SESSION

Say what topic/reel you want. Claude will:
1. Web search first — verify all facts
2. Present sync map — number of cards, photos, text
3. **Ask card style** — single / split / AI card
4. **Wait for your confirmation** before building anything
5. **Check image dimensions** when you upload — ask if there's an issue
6. Build one card at a time with your feedback at each step
7. **Self-inspect every card** before showing you

**Never assume. Never build without approval. Always ask. Always self-QC.**
