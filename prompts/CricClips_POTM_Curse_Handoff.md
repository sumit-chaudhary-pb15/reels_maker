# CricClips — POTM Curse Reel — Session Handoff
### Paste this entire file at the start of a new chat to continue where we left off.
### Last updated: March 17, 2026

---

## PROJECT SUMMARY

Building a 60-75 second YouTube Shorts reel for **CricClips** channel about the "POTM Curse" — no ICC Player of the Tournament winner has EVER won the next IPL season. 17 years, 11 winners, 0 trophies. Now Sanju Samson (T20 WC 2026 POTM) joins CSK for IPL 2026.

---

## VERIFIED DATA TABLE (FACT-CHECKED — DO NOT CHANGE)

| YEAR | PLAYER | ICC EVENT | TEAM (next IPL) | IPL RESULT |
|---|---|---|---|---|
| 2009 | Dilshan | T20 WC | Delhi (IPL 2010) | No Playoffs |
| 2011 | Yuvraj | ODI WC | Pune (IPL 2011) | 9th Place |
| 2012 | Watson | T20 WC | RR (IPL 2013) | No Playoffs |
| 2014 | Kohli | T20 WC | RCB (IPL 2015) | No Playoffs |
| 2016 | Kohli | T20 WC | RCB (IPL 2016) | Final Loss |
| 2019 | Williamson | ODI WC | SRH (IPL 2020) | Eliminator Exit |
| 2021 | Warner | T20 WC | DC (IPL 2022) | No Playoffs |
| 2022 | Curran | T20 WC | PBKS (IPL 2023) | No Playoffs |
| 2024 | Bumrah | T20 WC | MI (IPL 2025) | Qualifier 2 Exit |
| 2025 | Ravindra | CT | CSK (IPL 2025) | LAST (10th) |
| 2026 | Samson | T20 WC | CSK (IPL 2026) | ??? |

**CRITICAL FACTS:**
- Warner was with DELHI CAPITALS in IPL 2022 (NOT SRH — he was released)
- Bumrah's MI finished 4th in IPL 2025, made playoffs, lost in Q2 (NOT last)
- Ravindra won Champions Trophy 2025 POTM (confirmed by ICC)
- Samson scored 321 runs in T20 WC 2026, 89 in the final vs NZ
- CSK finished last (10th) in IPL 2025 with 4 wins from 14 matches
- Samson traded to CSK for Rs 18 crore (Jadeja + Curran went to RR)

---

## CARD TEMPLATE (APPROVED FORMAT)

### Layout — YouTube Safe Zone Aware
All critical text inside safe zone: y=150 to y=1640, x=0 to x=960

```
STRUCTURE:
- y=0 to 150:       YouTube dead zone (just tiny accent line — nothing important)
- y=150 to ~290:     TOP TEXT — "ICC POTM WINNER" pill, Player NAME (team color), 
                     "Event | Year", detail line, gold divider
- y=~290 to ~1280:   PHOTO — scaled to FIT inside zone (no crop ever), 
                     centered horizontally within x=0 to SAFE_RIGHT(960),
                     centered vertically between top_text_end and bot_text_start
- y=~1280 to 1640:   BOTTOM TEXT — red line, "NEXT IPL" pill, Team name, 
                     BIG RESULT (red), "CricClips"
- y=1640 to 1920:    YouTube dead zone (just tricolor strip)
```

### Key Rules
1. Photo scaled with `min(scale_w, scale_h)` — NEVER crop
2. Photo centered BETWEEN top text end and bottom text start (true vertical center)
3. Photo centered horizontally: `px = (SAFE_RIGHT - nw) // 2`
4. Player name color = team color (MI blue, RCB red, CSK gold, SRH orange, etc.)
5. Top accent line = team color
6. Black/dark background images work best — merge seamlessly
7. Light/white backgrounds need removal: pixels > 200 on all channels → replace with (5,5,10)
8. Canvas: 1080x1920, background (5,5,10)

### Fonts
```
Bold:   /usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf
Medium: /usr/share/fonts/truetype/google-fonts/Poppins-Medium.ttf
Light:  /usr/share/fonts/truetype/google-fonts/Poppins-Light.ttf
```

### Team Colors for Player Names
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
```

---

## CARD STATUS

| Card | Player | Status | Image Type | Notes |
|---|---|---|---|---|
| C01 | Hook (Sanju) | NEEDS REBUILD | — | Rebuild in safe-zone format, "THE IPL CURSE" title |
| C02 | Timeline Table | DONE but needs safe-zone check | AI-only | May need rebuild |
| C03 | Dilshan 2009 | DONE | Portrait, dark bg | SL blue name |
| C04 | Yuvraj 2011 | NEEDS NEW IMAGE | — | Previous image had white bg issues |
| C05 | Watson 2012 | DONE | Portrait, dark bg | Aus green name, centered |
| C06 | Kohli 2014 | DONE | Square, black bg | RCB red name |
| C07 | Kohli 2016 | DONE | Square, black bg | RCB red name, "FINAL LOSS" in orange |
| C08 | Williamson 2019 | DONE | Landscape, dark bg | SRH orange name |
| C09 | Warner 2021 | DONE | Square, black bg | DC blue name, centered |
| C10 | Curran 2022 | DONE | Square, dark bg | England red name, centered |
| C11 | Bumrah 2024 | DONE | Square, black bg | MI blue name |
| C12 | Ravindra 2025 | DONE | Square, black bg | CSK gold name, "LAST" in red |
| C13 | Samson Final | DONE | Full-bleed fire bat | "Will Sanju break THE IPL CURSE?" |

**Cards in `/mnt/user-data/outputs/potm_final/`**

---

## VO SCRIPT (Hinglish — for ElevenLabs)

Already recorded. Raw VO = 107s. Sped up versions available:
- 1.15x = 92.8s (at `/home/claude/vo_fast.mp3` or outputs)
- 1.4x = 76.2s (at outputs)

### ElevenLabs transcript:
```
ICC ka Player of the Tournament jeeto — glory milegi, fame milegi. Lekin IPL trophy? Kabhi nahi.

Satrah saal. Gyaarah winners. Zero trophies. Yeh koi coincidence nahi hai — yeh ek curse hai.

Dilshan. 2009 T20 World Cup POTM. Delhi — playoffs bhi nahi.

Yuvraj. 2011 World Cup POTM. Pune Warriors — nawvein jagah.

Watson. 2012 T20 World Cup POTM. Rajasthan Royals — playoffs nahi.

Kohli. 2014 T20 World Cup POTM. RCB — playoffs nahi.

Phir 2016. Kohli ne 973 runs banaye. Chaar century. Home final. Lekin Kohli bowled — 54 pe. RCB haari — sirf aath run se.

Williamson. 2019 ODI World Cup POTM. SRH — eliminator mein out.

Warner. 2021 T20 World Cup POTM. Delhi Capitals — playoffs nahi.

Curran. 2022 T20 World Cup POTM. Punjab Kings — playoffs nahi.

Bumrah. 2024 T20 World Cup POTM. MI — qualifier two mein bahar.

Ravindra. Champions Trophy 2025 POTM. CSK — last position. Dasvi jagah.

Aur ab 2026 ka POTM — Sanju Samson — wahi CSK join kar raha hai jo pichhle saal last finish hui thi. Kya Samson yeh curse todega? Comment karo. Subscribe karo. CricClips pe milte hain.
```

---

## CARD TIMESTAMPS (for 1.4x VO — 76s total)

| Card | Start (s) |
|---|---|
| c01_hook | 0 |
| c02_timeline | 8 |
| c03_dilshan | 10 |
| c04_yuvraj | 15 |
| c05_watson | 21 |
| c06_kohli_2014 | 27 |
| c07_kohli_2016 | 32 |
| c08_williamson | 40 |
| c09_warner | 45 |
| c10_curran | 51 |
| c11_bumrah | 56 |
| c12_ravindra | 62 |
| c13_samson_final | 68 |

---

## AUDIO

- **VO file:** User will re-upload the ElevenLabs MP3
- **Music:** Illuminati Song (instrumental) — 33 seconds, loop for full duration
- **Mix:** VO at 90-95% volume, music at 10% volume
- **Music fade:** fade in 1s at start, fade out 2s at end

---

## VIDEO RENDER SPEC

```
- Resolution: 1080x1920 (9:16)
- FPS: 30
- Codec: H.264, CRF 18
- Audio: AAC 192k
- Ken Burns effects: alternate zoom-in, zoom-out, slight pan per card
- Fade in: 0.5s from black at start
- Fade out: 1.0s to black at end
- Vignette: PI/5
- movflags: +faststart
```

---

## YOUTUBE METADATA

### Title (pick one):
```
POTM Curse: 17 Saal, 0 Trophy — Sanju Todega? 😱 #IPL2026 #CSK
```

### Description:
```
ICC ka Player of the Tournament jeeto — glory milegi. Lekin IPL trophy? 17 saal mein ek bhi baar nahi.

Dilshan, Yuvraj, Kohli, Warner, Bumrah — sabke saath yahi hua. Ab Sanju Samson CSK mein hai. Kya woh yeh curse todega?

Comment karo — Curse real hai ya coincidence?

Subscribe karo CricClips — cricket ka best breakdown, sirf 60 seconds mein!

#IPL2026 #CSK #SanjuSamson #POTMCurse #IPLCurse #Cricket #Shorts #CricClips #Kohli #Bumrah #T20WorldCup #ChennaiSuperKings #IPL #CricketShorts
```

### Pinned Comment:
```
Kya Samson POTM Curse todega?
🔥 = Haan, CSK champion 2026!
💀 = Nahi, curse is REAL
👇 Comment karo!
```

---

## PENDING TASKS FOR NEW SESSION

1. **C04 Yuvraj** — User will provide new image. Build card with same template.
2. **C01 Hook** — Rebuild in safe-zone format (Sanju image + "THE IPL CURSE" text)
3. **C02 Timeline** — Check if it needs safe-zone rebuild
4. **Render final MP4** — Once all cards approved:
   - Use 1.4x VO
   - Timestamps provided above
   - Ken Burns + music mix + fade in/out + vignette
5. **Re-upload to YouTube** with new title/description/tags

---

## REFERENCE FILES THE USER WILL RE-UPLOAD

- All player card PNGs (already built, in outputs)
- VO MP3 from ElevenLabs
- Illuminati music MP4
- Any new player images (Yuvraj replacement)
- Sanju hook image and Sanju fire bat final image

---

## PRODUCTION RULES (from CricClips Master Prompt)

- Channel: CricClips | Tagline: "Your Cricket. Your Shorts."
- Language: Hinglish
- Never crop faces
- All text in YouTube safe zone (y=150 to y=1640, x=0 to x=960)
- Team colors for player names
- Dark background (5,5,10) — never pure black
- Tricolor strip (8px) at very bottom
- "CricClips" branding in gold inside safe zone
- Verify ALL facts via web search before putting on cards
