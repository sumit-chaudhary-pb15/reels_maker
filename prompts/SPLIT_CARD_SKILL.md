# 🎬 CricClips7 — Split Card Skill (Locked Template v1)
> Locked from Card 02 (2009 — Hayden + RP Singh) approved on March 23, 2026.
> Use this skill every time the user gives TWO images for a side-by-side split card.

---

## ⚠️ GOLDEN RULES

1. **ALWAYS ask for text inputs BEFORE building** — never assume names, pills, or top bar text
2. **NEVER stretch photos** — always scale preserving aspect ratio, then centre-crop
3. **Both photos SAME Y start and SAME Y end** — no stagger
4. **Pills go ABOVE photos** — centred in the gap zone between top bar and photo start
5. **Names go BELOW photos** — centred in the gap zone between photo end and bottom bar
6. **Run Auto QC after every build** — never deliver a failing card

---

## 🙋 MANDATORY QUESTIONS — Ask BEFORE building

When user gives two images, ask ALL of these before writing a single line of code:

```
Q1. KW1 — Big headline text in top bar?
    (e.g. "IPL CAP WINNERS", "T20 WC HEROES", "DREAM11 PICKS")

Q2. KW2 — Subtitle text in top bar?
    (e.g. "2009", "INDIA vs PAK", "SEMI FINAL")

Q3. LEFT pill text — shown above left photo?
    (e.g. "ORANGE CAP  |  572 RUNS")

Q4. RIGHT pill text — shown above right photo?
    (e.g. "PURPLE CAP  |  23 WKTS")

Q5. LEFT pill colour — background colour of left pill?
    (e.g. "CSK Gold", "Orange", "Red", or RGB)

Q6. RIGHT pill colour — background colour of right pill?
    (e.g. "DC Orange", "Purple", "Blue", or RGB)

Q7. LEFT name — player/person name shown below left photo?
    (e.g. "M. HAYDEN")

Q8. RIGHT name — player/person name shown below right photo?
    (e.g. "RP SINGH")

Q9. Left half background colour (behind photo + gap zones)?
    (e.g. "CSK Navy", "RCB Red", "MI Blue", or RGB)

Q10. Right half background colour (behind photo + gap zones)?
     (e.g. "DC Dark Blue", "KKR Purple", "SRH Orange", or RGB)
```

**Collect all 10 answers before building. Do not proceed with placeholders.**

---

## 📐 CANVAS & SAFE ZONES

```
CANVAS:      1080 × 1920 px (9:16 vertical, RGBA)

TOP BAR:     y = 0    → y = 240    (YouTube UI zone — KW1 + KW2 + divider only)
SAFE ZONE:   y = 240  → y = 1620   (ALL photos, pills, names go here)
BOTTOM BAR:  y = 1620 → y = 1920   (CricClips7 branding)

HORIZONTAL:  x = 80   → x = 980    (YouTube buttons at x=990+ — keep text inside)
DIVIDER:     x = 536  → x = 544    (8px gold vertical divider)
LEFT HALF:   x = 0    → x = 536
RIGHT HALF:  x = 544  → x = 1080
```

---

## 🗂️ LAYOUT ZONES (Exact Y values — do not change)

```
TOP_H        = 240     ← top bar ends here
PHOTO_START  = 440     ← TOP_H + 200  — both photos start here
PHOTO_H      = 1020    ← both photos same height (fills nicely to 1460)
PHOTO_END    = 1460    ← PHOTO_START + PHOTO_H
BOT_Y        = 1620    ← bottom bar starts here

PILL_CY      = 340     ← (240 + 440) // 2  — pill centred in gap above photos
NAME_CY      = 1540    ← (1460 + 1620) // 2 — name centred in gap below photos
```

### Why these values?
- **200px gap above photos** → enough room for pill + breathing space below top bar
- **160px gap below photos** → enough room for player name at large font (42px Poppins Bold)
- **PHOTO_H = 1020** → fills most of the safe zone, feels cinematic

---

## 🎨 BACKGROUND RULES

```
GAP ZONE above photos (y=240→440): BOTH halves use the SAME colour
  → Use the RIGHT half team colour (user's choice from Q10)
  → This was the approved look from Card 02 v6

PHOTO ZONE (y=440→1460): each half uses its own team colour gradient
  → Left half:  blend(LEFT_TEAM_COL, DARK_BG, t)
  → Right half: blend(RIGHT_TEAM_COL, DARK_BG, t)

GAP ZONE below photos (y=1460→1620): continues team colour gradient
  → Same gradient logic as photo zone, just continues naturally

DARK_BG = (8, 5, 18)   ← universal dark endpoint for all gradients
```

---

## 📸 PHOTO SCALING RULES (Critical — never break these)

```python
PHOTO_H = 1020   # target height for BOTH photos

# Step 1: Scale photo to target height (preserve aspect ratio)
scale   = PHOTO_H / img.height
new_w   = int(img.width * scale)
img_sc  = img.resize((new_w, PHOTO_H), Image.LANCZOS)

# Step 2: Centre-crop to 536px wide
if new_w > 536:
    x_off  = (new_w - 536) // 2
    img_cr = img_sc.crop((x_off, 0, x_off + 536, PHOTO_H))
else:
    # Narrower than slot — centre horizontally, transparent sides
    x_off  = (536 - new_w) // 2
    img_cr = Image.new("RGBA", (536, PHOTO_H), (0, 0, 0, 0))
    img_cr.paste(img_sc, (x_off, 0))

# Step 3: Place on canvas
# Left photo:  CANVAS.alpha_composite(img_cr, (0,   PHOTO_START))
# Right photo: CANVAS.alpha_composite(img_cr, (544, PHOTO_START))
```

**NEVER scale by width first. Always scale by height to PHOTO_H.**

---

## 🌑 SCRIM RULES

```python
# TOP scrim — softens photo edge where it meets the pill gap
for y in range(PHOTO_START, PHOTO_START + 80):
    a = int(120 * (1 - (y - PHOTO_START) / 80))
    # apply to both halves

# BOTTOM scrim — ensures name text is readable over photo
scrim_depth = 220
for y in range(PHOTO_END - scrim_depth, PHOTO_END):
    a = int(210 * ((y - (PHOTO_END - scrim_depth)) / scrim_depth) ** 0.6)
    # apply to both halves
```

---

## 🏗️ FULL CARD STRUCTURE

### 1. TOP BAR (y=0 → y=240)

```python
# Dark → team colour gradient background
for y in range(TOP_H):
    t = y / TOP_H
    c = blend((3, 8, 30), LEFT_TEAM_COL, t)
    draw.line([(0, y), (W, y)], fill=(*c, 255))

# Gold top border 6px
draw.rectangle([0, 0, W, 6], fill=(255, 196, 0, 255))

# KW1 — auto-shrink from 68px until fits W-100px margins — at y=20
for sz in range(68, 28, -2):
    f = ImageFont.truetype(POPPINS_BOLD, sz)
    bb = draw.textbbox((0,0), KW1, f)
    if bb[2]-bb[0] <= W-100: break
cx_text(draw, KW1, f, 20, (255,196,0), shadow_col=(0,0,0))

# KW2 — 32px Poppins-Medium — at y=118
f2 = ImageFont.truetype(POPPINS_MEDIUM, 32)
cx_text(draw, KW2, f2, 118, (245,245,245))

# Gold divider — 500px wide centred — at y=180
draw.rectangle([(W-500)//2, 180, (W+500)//2, 185], fill=(220,160,30,255))
```

### 2. BACKGROUND HALVES (y=240 → y=1620)

```python
# Full photo zone gradients
for y in range(TOP_H, BOT_Y):
    t = (y - TOP_H) / (BOT_Y - TOP_H)
    draw.line([(0,   y), (536, y)], fill=(*blend(LEFT_COL,  DARK_BG, t), 255))
    draw.line([(544, y), (W,   y)], fill=(*blend(RIGHT_COL, DARK_BG, t), 255))

# Override gap above photos — BOTH halves use RIGHT_COL
for y in range(TOP_H, PHOTO_START):
    t = (y - TOP_H) / (PHOTO_START - TOP_H)
    c = blend(RIGHT_COL, (10, 8, 35), t)
    draw.line([(0, y), (W, y)], fill=(*c, 255))
```

### 3. PHOTOS
- Scale both to `PHOTO_H = 1020` (height-first)
- Centre-crop both to 536px wide
- Place left at `(0, 440)`, right at `(544, 440)`

### 4. GOLD DIVIDER
```python
draw.rectangle([536, TOP_H, 544, BOT_Y], fill=(200, 160, 20, 255))
```

### 5. PILLS (above photos, PILL_CY = 340)
```python
f_stat = ImageFont.truetype(POPPINS_BOLD, 27)
pill(draw, 268, 340, LEFT_PILL_TEXT,  f_stat, bg=LEFT_PILL_COL,  fg=LEFT_PILL_FG)
pill(draw, 812, 340, RIGHT_PILL_TEXT, f_stat, bg=RIGHT_PILL_COL, fg=RIGHT_PILL_FG)
```

### 6. NAMES (below photos, NAME_CY = 1540)
```python
f_name = ImageFont.truetype(POPPINS_BOLD, 42)
cx_half(draw, LEFT_NAME,  f_name, NAME_CY-25, (245,245,245), 0,   536, shadow_col=(0,0,0))
cx_half(draw, RIGHT_NAME, f_name, NAME_CY-25, (245,245,245), 544, W,   shadow_col=(0,0,0))
```

### 7. BOTTOM BAR (y=1620 → y=1920)
```python
draw.rectangle([0, BOT_Y, W, H], fill=(10, 20, 60, 255))        # navy BG
draw.rectangle([0, BOT_Y, W, BOT_Y+5], fill=(255, 153, 51, 255)) # orange border

f_brand = ImageFont.truetype(POPPINS_BOLD, 68)
cx_text(draw, "CricClips7", f_brand, BOT_Y+38, (255,153,51), shadow_col=(0,0,0))

f_pill = ImageFont.truetype(POPPINS_BOLD, 28)
pill(draw, W//2, BOT_Y+198, "FOLLOW + SUBSCRIBE", f_pill,
     bg=(0,56,168,255), fg=(255,196,0,255))

# Tricolor strip — 8px at very bottom
third = W // 3
draw.rectangle([0,       H-8, third,   H], fill=(255,153, 51,255))
draw.rectangle([third,   H-8, 2*third, H], fill=(245,245,245,255))
draw.rectangle([2*third, H-8, W,       H], fill=( 19,136,  8,255))
```

---

## 🔧 HELPER FUNCTIONS (exact — copy these verbatim)

```python
def blend(c1, c2, t):
    return tuple(int(c1[i]*(1-t)+c2[i]*t) for i in range(3))

def cx_text(drw, text, font, y, fill, shadow_col=None, offset=3):
    """Centre text across full canvas width."""
    bb = drw.textbbox((0, 0), text, font=font)
    x  = (W - (bb[2]-bb[0]))//2 - bb[0]
    if shadow_col:
        drw.text((x+offset, y+offset), text, font=font, fill=shadow_col)
    drw.text((x, y), text, font=font, fill=fill)

def cx_half(drw, text, font, y, fill, x0, x1, shadow_col=None, offset=2):
    """Centre text within a horizontal range (left or right half)."""
    bb = drw.textbbox((0, 0), text, font=font)
    x  = x0 + (x1 - x0 - (bb[2]-bb[0]))//2 - bb[0]
    if shadow_col:
        drw.text((x+offset, y+offset), text, font=font, fill=shadow_col)
    drw.text((x, y), text, font=font, fill=fill)

def pill(drw, cx_val, cy_val, text, font, bg, fg, pad_x=26, pad_y=12):
    """Draw rounded pill badge with text truly centred."""
    bb     = drw.textbbox((0, 0), text, font=font)
    gw, gh = bb[2]-bb[0], bb[3]-bb[1]
    pw, ph = gw+pad_x*2, gh+pad_y*2
    x0, y0 = cx_val-pw//2, cy_val-ph//2
    drw.rounded_rectangle([x0, y0, x0+pw, y0+ph], radius=ph//2, fill=bg)
    drw.text((x0+pad_x-bb[0], y0+pad_y-bb[1]), text, font=font, fill=fg)
```

---

## ✅ AUTO QC (run after EVERY build — non-negotiable)

```python
from PIL import ImageStat

def auto_qc(path):
    img    = Image.open(path).convert("RGB")
    W, H   = 1080, 1920
    issues = []

    # Size check
    if img.size != (W, H):
        issues.append(f"❌ Wrong size: {img.size}")

    # Overall brightness
    bright = sum(
        (img.getpixel((W//2, y))[0]+img.getpixel((W//2,y))[1]+img.getpixel((W//2,y))[2])//3
        for y in range(400, 1500, 100)
    ) / 12
    if bright < 5:
        issues.append(f"❌ Too dark: bright={bright:.0f}")

    # Left/right half brightness
    l_b = sum(ImageStat.Stat(img.crop((0,   240, 536,  1620))).mean)/3
    r_b = sum(ImageStat.Stat(img.crop((544, 240, 1080, 1620))).mean)/3
    if l_b < 10: issues.append(f"❌ Left half too dark: {l_b:.0f}")
    if r_b < 10: issues.append(f"❌ Right half too dark: {r_b:.0f}")

    # Dead zone check (near-black rows = missing photo content)
    dead_l = sum(1 for y in range(500,1450,20)
                 if sum(ImageStat.Stat(img.crop((10,  y, 530,  y+1))).mean)/3 < 8)
    dead_r = sum(1 for y in range(500,1450,20)
                 if sum(ImageStat.Stat(img.crop((550, y, 1070, y+1))).mean)/3 < 8)
    if dead_l > 0: issues.append(f"❌ Left black zones: {dead_l} rows")
    if dead_r > 0: issues.append(f"❌ Right black zones: {dead_r} rows")

    if not issues:
        print(f"✅ PASS — size={img.size} bright={bright:.0f} L={l_b:.0f} R={r_b:.0f}")
    else:
        for i in issues: print(i)
    return issues
```

### Manual Visual QC Checklist
- [ ] Both photos start at same Y (y=440)
- [ ] Both photos end at same Y (y=1460)
- [ ] Pills visible and centred in gap above photos (y≈340)
- [ ] Names visible and centred in gap below photos (y≈1540)
- [ ] No text outside x=80–980 safe zone
- [ ] Gold divider visible at centre (x=536–544)
- [ ] Gap above photos same colour on both sides
- [ ] No dead black zones in photo area
- [ ] CricClips7 orange and centred in bottom bar
- [ ] Tricolor strip at very bottom
- [ ] FOLLOW + SUBSCRIBE pill visible in bottom bar

---

## 🎨 TEAM COLOUR REFERENCE

```python
# IPL Teams
CSK_NAVY    = ( 10,  20,  60)   CSK_GOLD  = (255, 196,   0)
MI_BLUE     = (  0,  75, 160)   MI_GOLD   = (210, 160,  20)
RCB_RED     = (180,  20,  20)   RCB_GOLD  = (200, 155,  10)
KKR_PURPLE  = ( 58,  16, 120)   KKR_GOLD  = (180, 140,  30)
SRH_ORANGE  = (255, 103,   0)   SRH_BLACK = ( 10,  10,  10)
RR_PINK     = (255,  20, 147)   RR_BLUE   = (  0,  50, 160)
DC_BLUE     = (  0, 100, 180)   DC_RED    = (210,  30,  30)
PBKS_RED    = (190,  30,  45)   PBKS_GOLD = (210, 170,  10)
GT_NAVY     = ( 26,  54,  93)   GT_GOLD   = (180, 145,  25)
LSG_TEAL    = (  0, 140, 130)   LSG_GOLD  = (200, 155,  10)
DC_DARK     = ( 15,  10,  45)   # Deccan Chargers (legacy)
DARK_BG     = (  8,   5,  18)   # universal dark gradient endpoint
```

---

## 📁 FONTS

```
POPPINS_BOLD   = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
POPPINS_MEDIUM = "/usr/share/fonts/truetype/google-fonts/Poppins-Medium.ttf"
POPPINS_REG    = "/usr/share/fonts/truetype/google-fonts/Poppins-Regular.ttf"
```

Font sizes used in this template:
- KW1 (headline): auto-shrink from 68px → fits W-100px
- KW2 (subtitle): 32px Medium
- Pill text: 27px Bold
- Player name: 42px Bold

---

## 🚀 WORKFLOW SUMMARY

```
1. User gives 2 images
2. Claude asks Q1–Q10 (all text + colour inputs)
3. User answers all questions
4. Claude confirms: "Building card with these values: [summary]"
5. Claude builds using this exact template
6. Claude runs Auto QC
7. Claude presents card + QC result
8. Wait for user approval before next card
```

**Never skip the questions. Never assume text. Never build without confirmation.**
