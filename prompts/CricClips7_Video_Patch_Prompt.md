# 🎬 CricClips7 — Video Patching Prompt
> Paste this at the start of a new chat when you want to remove logos/watermarks from videos.
> Last updated: March 22, 2026

---

## WHAT THIS DOES

Removes text overlays, logos and watermarks from videos by:
1. Extracting all frames as PNG
2. Inpainting each patch region with surrounding pixels
3. Optionally adding new text inside the patch
4. Rebuilding the video at the same or different speed
5. Optionally preserving or dropping original audio

---

## ⚠️ GOLDEN RULES

1. **Always extract one frame first** — show it to user before processing all frames
2. **Always check resolution first** — patch coordinates depend on video resolution
3. **Show the cleaned single frame** — get approval before processing full video
4. **Never assume patch location** — scan pixels to find logos, show user the crop
5. **Always confirm** — speed change, audio yes/no, text overlay content — before rendering

---

## WORKFLOW (follow every time)

```
STEP 1 → Check resolution      ffprobe to get width, height, fps, duration, total frames
STEP 2 → Extract one frame      ffmpeg -ss 1 -vframes 1
STEP 3 → Show frame             Present to user — identify logo/watermark locations
STEP 4 → Scan pixel regions     Find exact x1,y1,x2,y2 of each logo
STEP 5 → Show zoomed crop       Crop and zoom the logo area so user can see clearly
STEP 6 → Apply patch + text     Inpaint ONE frame, show result — wait for approval
STEP 7 → User feedback          Adjust coordinates, text, font size as needed
STEP 8 → Process ALL frames     Only after single frame approved
STEP 9 → Render video           Confirm speed + audio preference before rendering
STEP 10 → Present final video
```

---

## TECHNICAL SETUP

- **ffmpeg path:** `/usr/bin/ffmpeg`
- **ffprobe path:** `/usr/bin/ffprobe`
- **Fonts:**
  - Bold: `/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf`
  - Medium: `/usr/share/fonts/truetype/google-fonts/Poppins-Medium.ttf`
- **Working dir:** `/home/claude/`
- **Outputs:** `/mnt/user-data/outputs/`
- **Uploads:** `/mnt/user-data/uploads/`

---

## STEP 1 — GET VIDEO INFO

```python
import subprocess, json

result = subprocess.run([
    'ffprobe', '-v', 'quiet', '-print_format', 'json', '-show_streams',
    '/mnt/user-data/uploads/YOUR_VIDEO.mp4'
], capture_output=True, text=True)

data = json.loads(result.stdout)
for s in data['streams']:
    if s['codec_type'] == 'video':
        print(f"Resolution: {s['width']}x{s['height']}")
        print(f"Duration:   {s['duration']}s")
        print(f"FPS:        {s['r_frame_rate']}")
        print(f"Frames:     {s['nb_frames']}")
```

---

## STEP 2 — EXTRACT SINGLE FRAME

```python
subprocess.run([
    'ffmpeg', '-y', '-ss', '1', '-i',
    '/mnt/user-data/uploads/YOUR_VIDEO.mp4',
    '-vframes', '1', '-q:v', '1',
    '/home/claude/frame_check.png'
], capture_output=True)
```

---

## STEP 3 — SCAN FOR LOGO LOCATIONS

```python
from PIL import Image
import numpy as np

img = Image.open('/home/claude/frame_check.png').convert('RGB')
W, H = img.size
arr  = np.array(img)

# Scan for white text overlays
print('=== WHITE TEXT (logos/overlays) ===')
for y in range(0, H, 5):
    row = arr[y]
    white = np.sum((row[:,0]>200) & (row[:,1]>200) & (row[:,2]>200))
    if white > 10:
        mask = (row[:,0]>200) & (row[:,1]>200) & (row[:,2]>200)
        xs   = np.where(mask)[0]
        print(f'  y={y}: {white} white px, x={xs[0]}-{xs[-1]}')

# Scan for gold/yellow logos
print('=== GOLD/YELLOW (CSK logo etc) ===')
for y in range(0, H, 5):
    row  = arr[y]
    gold = np.sum((row[:,0]>180) & (row[:,1]>130) & (row[:,2]<80))
    if gold > 5:
        mask = (row[:,0]>180) & (row[:,1]>130) & (row[:,2]<80)
        xs   = np.where(mask)[0]
        print(f'  y={y}: {gold} gold px, x={xs[0]}-{xs[-1]}')
```

---

## STEP 4 — INPAINT FUNCTION

```python
def inpaint_region(arr, x1, y1, x2, y2, sample_px=8):
    """Replace region with averaged pixels from surrounding area."""
    result = arr.copy()
    for y in range(y1, y2):
        for x in range(x1, x2):
            samples = []
            for d in range(1, sample_px+1):
                if y1-d >= 0:            samples.append(arr[y1-d, x])
                if y2+d < arr.shape[0]:  samples.append(arr[y2+d, x])
                if x1-d >= 0:            samples.append(arr[y,    x1-d])
                if x2+d < arr.shape[1]:  samples.append(arr[y,    x2+d])
            if samples:
                result[y, x] = np.mean(samples, axis=0)
    return result
```

---

## STEP 5 — APPLY PATCH + OPTIONAL TEXT (single frame test)

```python
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np

img = Image.open('/home/claude/frame_check.png').convert('RGB')
W, H = img.size
arr  = np.array(img, dtype=np.float32)

# Define patches — adjust these based on scan results
patches = [
    (x1, y1, x2, y2),   # PATCH 1 — top logo
    (x1, y1, x2, y2),   # PATCH 2 — bottom watermark
]

for patch in patches:
    arr = inpaint_region(arr, *patch)

result = Image.fromarray(np.uint8(arr.clip(0, 255)))

# Blur seams
mask = Image.new('L', (W, H), 0)
md   = ImageDraw.Draw(mask)
for patch in patches:
    md.rectangle(list(patch), fill=200)
blurred = result.filter(ImageFilter.GaussianBlur(radius=1))
result  = Image.composite(blurred, result, mask)
draw    = ImageDraw.Draw(result)

# ── OPTIONAL: Add text inside patch ───────────────────────────────────────
POPPINS_BOLD   = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
POPPINS_MEDIUM = "/usr/share/fonts/truetype/google-fonts/Poppins-Medium.ttf"

def cx_text(draw, text, font, y, fill, W, shadow=True):
    """Centre text horizontally."""
    bb = draw.textbbox((0,0), text, font=font)
    x  = (W - (bb[2]-bb[0]))//2 - bb[0]
    if shadow:
        draw.text((x+2, y+2), text, font=font, fill=(0,0,0))
    draw.text((x, y), text, font=font, fill=fill)
    return bb[3] - bb[1]   # return text height

def place_text_centred_in_patch(draw, lines, patch_y1, patch_y2, W, fonts, colours, gap=6):
    """Vertically centre multiple text lines inside a patch."""
    total_h = sum(
        draw.textbbox((0,0), text, font)[3] - draw.textbbox((0,0), text, font)[1]
        for text, font in zip(lines, fonts)
    ) + gap * (len(lines)-1)
    y = (patch_y1 + patch_y2)//2 - total_h//2
    for text, font, colour in zip(lines, fonts, colours):
        bb = draw.textbbox((0,0), text, font)
        h  = bb[3]-bb[1]
        cx_text(draw, text, font, y, colour, W)
        y += h + gap

# Example — customise for your video:
f_big = ImageFont.truetype(POPPINS_BOLD,   28)
f_sub = ImageFont.truetype(POPPINS_MEDIUM, 16)
f_csk = ImageFont.truetype(POPPINS_BOLD,   20)

# Top patch text (vertically centred inside patch)
PATCH1_Y1, PATCH1_Y2 = 25, 108   # adjust to your patch
place_text_centred_in_patch(
    draw,
    lines   = ["THAT HUG",     "Dhoni & Raina"],
    fonts   = [f_big,           f_sub],
    colours = [(255,196,0),     (245,245,245)],
    patch_y1 = PATCH1_Y1,
    patch_y2 = PATCH1_Y2,
    W = W
)

# Bottom text — above bottom patch
PATCH3_Y1 = 600   # adjust to your patch top
cx_text(draw, "CSK Forever", f_csk, PATCH3_Y1 - 30, (255,196,0), W)

result.save('/home/claude/frame_patched_test.png')
```

---

## STEP 6 — PROCESS ALL FRAMES

```python
import os

# Extract all frames
subprocess.run([
    'ffmpeg', '-y', '-i',
    '/mnt/user-data/uploads/YOUR_VIDEO.mp4',
    '-q:v', '1',
    '/home/claude/frames_raw/frame_%04d.png'
], capture_output=True)

# Process each frame
frames_in  = '/home/claude/frames_raw'
frames_out = '/home/claude/frames_clean'
os.makedirs(frames_out, exist_ok=True)

frames = sorted([f for f in os.listdir(frames_in) if f.endswith('.png')])
for i, fname in enumerate(frames):
    # apply same inpaint + text as single frame test
    process_frame(
        os.path.join(frames_in,  fname),
        os.path.join(frames_out, fname)
    )
    if (i+1) % 20 == 0:
        print(f"  {i+1}/{len(frames)} done")

print(f"All {len(frames)} frames processed!")
```

---

## STEP 7 — RENDER FINAL VIDEO

```python
# Speed calculation:
# Original FPS = total_frames / original_duration
# New FPS      = total_frames / target_duration
# e.g. 160 frames, want 8s → 160/8 = 20fps

TARGET_DURATION = 8   # seconds — adjust as needed
TOTAL_FRAMES    = 160  # from ffprobe
NEW_FPS         = TOTAL_FRAMES / TARGET_DURATION

# WITHOUT audio
subprocess.run([
    'ffmpeg', '-y',
    '-framerate', str(NEW_FPS),
    '-i', '/home/claude/frames_clean/frame_%04d.png',
    '-c:v', 'libx264', '-crf', '16',
    '-pix_fmt', 'yuv420p',
    '-movflags', '+faststart',
    '/home/claude/final_clean.mp4'
], capture_output=True)

# WITH original audio (extract first, then mux)
subprocess.run([
    'ffmpeg', '-y', '-i',
    '/mnt/user-data/uploads/YOUR_VIDEO.mp4',
    '-vn', '-acodec', 'copy',
    '/home/claude/original_audio.aac'
], capture_output=True)

subprocess.run([
    'ffmpeg', '-y',
    '-framerate', str(NEW_FPS),
    '-i', '/home/claude/frames_clean/frame_%04d.png',
    '-i', '/home/claude/original_audio.aac',
    '-c:v', 'libx264', '-crf', '16',
    '-pix_fmt', 'yuv420p',
    '-c:a', 'aac', '-b:a', '192k',
    '-shortest', '-movflags', '+faststart',
    '/home/claude/final_clean_with_audio.mp4'
], capture_output=True)
```

---

## REFERENCE — Hug Video Patch Coordinates (360×640)

These were the final approved coordinates from the Dhoni-Raina hug video:

```
Video resolution: 360 x 640

PATCH 1 — Top (ROAR'26 logo removal):
  x1=0, y1=25, x2=360, y2=108   ← full width, 83px tall

PATCH 2 — Bottom (watermark removal):
  x1=0, y1=600, x2=360, y2=640  ← full width, 40px tall

TOP TEXT (vertically centred in Patch 1):
  "THAT HUG"      → Poppins-Bold 28px,   gold  (255,196,0)   — y=47
  "Dhoni & Raina" → Poppins-Medium 16px, white (245,245,245) — y=73

BOTTOM TEXT (above Patch 2):
  "CSK Forever"   → Poppins-Bold 20px,   gold  (255,196,0)   — y=578
```

---

## SCALING TO OTHER RESOLUTIONS

If your new video is a different resolution, scale all coordinates:

```python
ORIG_W, ORIG_H = 360, 640   # reference resolution
NEW_W,  NEW_H  = ???, ???   # your video resolution

scale_x = NEW_W / ORIG_W
scale_y = NEW_H / ORIG_H

# Scale a coordinate:
new_x1 = int(x1 * scale_x)
new_y1 = int(y1 * scale_y)
new_x2 = int(x2 * scale_x)
new_y2 = int(y2 * scale_y)
```

---

## QUICK CHECKLIST

- [ ] Check video resolution before using any coordinates
- [ ] Extract + show single frame before processing all
- [ ] Show patched single frame — get user approval
- [ ] Confirm: speed change needed? (target duration)
- [ ] Confirm: keep audio or drop?
- [ ] Confirm: text inside patches? what text?
- [ ] Process all frames only after approval
- [ ] Copy final to `/mnt/user-data/outputs/`
