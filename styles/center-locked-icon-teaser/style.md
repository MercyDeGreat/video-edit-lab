# Style Card: Center-Locked Icon Teaser (`center-locked-icon-teaser`)

**Category:** Brand Launch Teaser
**Aspect Ratios:** 16:9, 9:16, 1:1 | **Frame Rate:** 60 fps CFR

9-second 60 fps precision brand teaser with a pixel-locked center mark cycling through 2D motion typography and 3D cinema plates on a decelerating mechanical click ramp.

---

## 1. Measured Targets (Quantitative DNA)

| Metric | Target |
|---|---|
| **Average Shot Length (ASL)** | 0.90s overall (0.267s -> 0.500s decelerating ramp across shots 1 to 9, 3.0s finale hold) |
| **Cuts Per Minute (CPM)** | 66 cuts/min |
| **Tempo / BPM Range** | Variable decelerating ramp (16 frames -> 30 frames at 60 fps) |
| **Integrated Loudness** | -15.0 LUFS |
| **True Peak Ceiling** | <= -1.9 dBTP |
| **Loudness Range (LRA)** | 7.0 to 8.5 LU (verified benchmark: 7.5 LU) |
| **Beat / Rhythm Alignment** | 100.0% (0-frame drift on 60 fps timeline) |
| **LUT Preset** | `dark_minimal_ui` |

### Color Palette
- **Background:** `#0A0A0C`
- **Surface:** `#F2EFE9`
- **Primary Text:** `#F2EFE9`
- **Accent:** `#D99B38`
- **Secondary Accent:** `#26262E`
- **Color Notes:** Strict 3-color discipline (obsidian, bone white, warm amber-gold); invert light/dark grounds cleanly between adjacent shots.

---

## 2. How It Is Achieved (Production Recipe)

1. Design a strict 3-color palette and lock the logo/icon at exact pixel center (960, 540 on 1080p) across all 10 shots.
2. Build shots 1 to 5 as 60 fps coded 2D motion graphics (halftone grids, Swiss display typography, clean hairline UI bars, graphic inversions).
3. Pair shots 6 to 10 with smoothly dollying 3D studio environment plates lit to match the same 3-color palette and finished with matching subtle grain.
4. Program a decelerating cut ramp from 0.267s (16 frames) up to 0.500s (30 frames) at 60 fps, firing a rotated real mechanical click aligned on its first strong transient at every cut.
5. Drop everything to dead silence for 150 ms before shot 10, then hit a 60 Hz sub-drop and warm impact as the final 3D hero scene holds for 3 seconds.

---

## 3. Caption & Typography Spec

- **Headline Font:** Syne (800 ExtraBold display, 500 Medium technical labels)
- **Body Font:** Space Grotesk
- **Mono / Accent Font:** IBM Plex Mono
- **Casing:** UPPERCASE poster type behind or flanking the locked center icon
- **Typography Notes:** Oversized Swiss editorial type on 2D shots; zero rounded pill badges or floating UI tooltips.

### Caption Look
- **Captions Enabled by Default:** No (title cards only unless VO is added)
- **Font / Weight / Size (1080p):** Syne, 800, 84 px
- **Base / Highlight Color:** `#F2EFE9` / `#D99B38`
- **Letter Spacing / Line Height:** `-0.03em` / `0.96`
- **Shadow:** `none`
- **Alignment & Safe Zone:** center, 50% (integrated with center-locked icon composition)
- **Grouping & Pause Break:** 1 to 2 words per graphic shot; break on pauses >= 150 ms
- **Exit Behavior:** Instant hard cut on exact frame boundary

---

## 4. Motion & Transitions

- **Arrival Easing:** `cubic-bezier(0.12, 1, 0.24, 1) crisp snap arrival`
- **Exit Easing:** `Hard cut on exact 60 fps frame boundary (no crossfades)`
- **Element Overlap:** 0% across cuts; 30% stagger inside individual 2D plates
- **Landed State:** Icon remains pixel-locked at exact frame center (x=50%, y=50%) with zero wobble
- **Motion Blur:** 12 to 18 px on sweeping 2D graphic wipes, 0 px on locked icon
- **Signature Transitions:**
  - Hard cut at decelerating intervals (16f, 18f, 20f, 22f, 24f, 26f, 28f, 30f at 60 fps)
  - 150 ms dead-silence notch immediately before final 3D reveal
  - Sub-drop impact lock into slow forward dolly finale

---

## 5. Audio & Foley Recipe

- **Dialogue Target:** N/A (pure foley and impact design)
- **Music Bed Under VO:** Low tension drone at -16 dB rising toward pre-drop notch
- **SFX Headroom Over Bed:** +4 to +6 dB above tension bed on every mechanical cut
- **Pre-Drop Silence Notch:** 150 ms
- **Transient Alignment:** Every cut click aligned to its first strong transient; rotate 3 distinct click takes so no two adjacent cuts sound robotic
- **Real Foley Families:** mechanical switch clicks (3 rotated takes), camera shutter snaps, rising tension swells, 60 Hz sub-drop, cinematic low-end impact

---

## 6. Recommended Skills

- `skills/kinetic-typography-and-lyric-depth-editing/SKILL.md`
- `skills/cinematic-sound-design-and-foley-mixing/SKILL.md`
- `skills/adaptive-audio-visual-rhythm-and-beat-sync-director/SKILL.md`
- `skills/ai-hybrid-footage-integration-zero-ai-slop/SKILL.md`
- `skills/visual-storyboard-pre-render-qa-gate/SKILL.md`

---

## 7. Anti-Slop Checklist

- [ ] Keep the brand mark pixel-locked at identical scale and center coordinates across every single cut.
- [ ] Rotate at least 3 real recorded mechanical click takes to eliminate machine-gun audio repetition.
- [ ] Maintain >= 6.5 LU loudness range so the 150 ms silence notch and finale sub-drop hit with real weight.
- [ ] Split cleanly between 2D coded motion plates (first half) and lit 3D cinema plates (second half) with unified grain.

---

## 8. 1-Line Invocation

**With your AI assistant (Claude Code, Cursor, Codex, Grok Bot):**
> "Build a 9-second 60 fps center-locked-icon-teaser for my brand mark using our 3-color palette, 5 coded 2D motion shots + 5 3D studio plates, rotated mechanical click foley, 150 ms silence notch, and a 60 Hz sub-drop finale."

**From the terminal:**
```bash
python3 scripts/run_pipeline.py --clips ./teaser_plates --aspect 16:9 --fps 60 --lut-preset dark_minimal_ui --target-lufs -15.0 --max-duration 9 --out-dir ./out_icon_teaser
```

---

## Refinement Log

- *2026-12-26:* Initial verified preset created from studio craft measurements. Add dated general rules here whenever user review feedback refines this look.
