---
name: "Documentary Collage, Map & Data Animation"
description: "Use when turning research, history, finance, or explainer scripts into gripping visual essays using 2.5D photo parallax, animated maps, newspaper highlights, and data charts."
---

## When to use
Use this skill when editing video essays, mini-documentaries, finance/business breakdowns, geopolitics, investigative stories, or tech explainers (3–25 min) where abstract facts, timelines, and archival documents must stay visually hypnotic.

## Technique Families
- **F-COLOR-BLOCK-ARC** — Distinct archival vs. modern color palettes separating past events from present analysis.
- **F-DOODLE-OVERLAY** — Tactile hand-drawn arrows, circles, underlines, and film-scratch textures over research assets.
- **F-OVERLAY-CARRY-CUT** — Continuous paper/grain texture overlay unifying disparate photos, maps, and charts into one cohesive world.

## Key Techniques
- **2.5D / 3D Archival Photo Parallax:**
  - Never leave a still photo frozen on screen. Separate foreground subject, midground, and background into 2–3 PNG layers (via AI cutout/roto + content-aware background fill).
  - Push foreground scale `100% -> 114%` and background `100% -> 104%` (with subtle `1–2°` rotation or 3D camera dolly) over `3–5 seconds`, adding subtle `2–4 px` Gaussian blur to the background layer for natural depth of field.
- **Newspaper, Article & Document Highlighter Sweeps:**
  - Tilt source documents `2–6°` in 3D space with a shallow vignette and soft drop shadow over a dark textured desk/paper background (`#141518` or warm archival `#ECE7DC`).
  - Animate a translucent yellow/amber/crimson highlighter bar (`Multiply` blend mode, `65–80%` opacity) sweeping left-to-right across the exact quote in `350–600 ms` (ease-out), synced to a subtle **marker-stroke or paper-slide foley** (`-14 dB`).
  - Zoom smoothly (`100% -> 135%`) onto the highlighted sentence as the narrator reads it—never force viewers to squint at a full wall of tiny text.
- **Animated Map Routes & Geopolitical Zooms:**
  - Style maps with minimal clutter (muted land `#1E2229` or `#D9D2C5`, darker oceans `#0E1116`, high-contrast accent route `#E63946` or `#F59E0B`).
  - Animate path lines via Trim Paths (`0% -> 100%` over `1.0–2.5s`, cubic ease-in-out) with a subtle leading dot and city label pop (`150 ms` ease-out). Follow the line tip with a smooth camera pan/zoom so the viewer's eye stays locked center-frame.
- **Data Charts & Stat Counters:**
  - Show **one metric or trend per card** (max 3–5 data points readable at a glance). Animate bar growth or line draws over `600–1200 ms` synced to the exact spoken number, using crisp tabular numerals (`font-variant-numeric: tabular-nums`) so rolling counters don't jitter horizontally.
- **Tactile Unification Layer:**
  - Place a subtle animated **paper/collage texture (`Overlay` or `Soft Light` at `6–12%` opacity)** and light `12 fps` posterized frame-rate feel on collage stickers so mixed web screenshots, photos, and vectors feel hand-crafted in one studio.

## Retention Rules
- **Visual movement every 2.0–4.0s:** Even during dense narration, either the camera drifts, a highlight sweeps, a map zooms, or a new cutout enters on beat.
- **One focal fact per frame:** Dim or blur surrounding paragraphs by `40–60%` whenever highlighting a quote or chart peak.
- **Sound-design every paper/map/data move:** Pair cutouts with crisp paper rips/slides, map zooms with low filtered air swells, and stat counters with subtle mechanical ticks (`-16` to `-12 dB`).

## Common Mistakes to Avoid
- Showing uncropped full-page news screenshots where text is unreadable on phones.
- Using bright default map screenshots with messy business pins and road clutter.
- Applying robotic linear keyframes on 2.5D parallax or map zooms instead of smooth cubic ease-in/out.
- Overloading a single frame with 6 charts, 4 callouts, and moving captions simultaneously.

## Output Format
1. **Visual Essay Storyboard:** `Timestamp | Narration Line | Visual Asset Type (Parallax/Map/Highlight/Chart) | Camera/Layer Motion | Accent Color | Tactile Foley`.
2. **After Effects / DaVinci Fusion / CapCut / Code-Motion Recipe:** Layer Z-depth/scale ratios, `Multiply` highlighter blend settings, Trim Path timing, paper-texture opacity, and foley levels.
3. **Pre-Flight Checklist:**
   - [ ] Zero static un-animated stills held longer than 1.5s.
   - [ ] Every highlighted quote and chart number is legible at 360 px mobile width.
   - [ ] Unified paper/grain texture ties all mixed archival assets together.
   - [ ] Every highlight, map draw, and cutout entrance has matched subtle foley.
