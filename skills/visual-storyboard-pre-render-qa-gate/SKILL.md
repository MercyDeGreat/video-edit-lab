---
name: Visual Storyboard Pre-Render QA Gate
description: Use before rendering any AI-assisted, code-based (Remotion/ffmpeg), or complex CapCut edit to visually audit for AI-slop overlays, typography craft, caption safe zones, contrast, and pacing in seconds before committing render time.
---

# Visual Storyboard Pre-Render QA Gate

Fixing a still preview takes seconds; fixing a rendered video wastes minutes and compounds errors. Run this visual gate before every full render.

## Step 1 — Generate the Multi-Panel Preview Sheet
Render 4 to 8 representative still frames (1 per major scene/template type: Hook, Proof Wipe, Product/UI Frame, PiP Screen Recording, Caption Beat, End Card) into a single labeled contact sheet (`2x3` or `2x4` grid with timecodes and scene labels).

## Step 2 — Run the 7-Point Visual & Anti-AI-Slop Audit
Inspect the contact sheet directly with `Read` (never assume layout from code or timeline tracks alone):
1. **Anti-AI-Slop Check (Hard Fail):** Reject immediately if ANY frame contains glowing green/cyan/purple neon pills, outlined status badges (`● AFTER · ...`), monospace telemetry (`FRAME 0038`, `RETENTION 87%`, `SYNC OK`, fake BPM/LUFS stat cards), sci-fi HUD corner brackets/grids, opaque dark rounded boxes behind every caption, flat pastel name blocks over a face, or fake coded dashboard rectangles in place of real product captures.
2. **Face & Mouth Safe Zone:** Confirm captions, lower-thirds, and overlays never touch the speaker's eyes, nose, mouth, or chin (place lower-thirds low-left with a thin editorial rule; keep 9:16 captions around `66–70%` height).
3. **Frame Margin & Platform Safe Zones:** Keep all text and UI inside `>= 8%` margins (for 9:16 shorts, keep bottom `20%` and right `15%` clear of platform UI chrome).
4. **Typography Craft & Contrast:** Verify real creator/editorial fonts (`Inter`, `Geist`, `Montserrat`, `Instrument Serif`, `DM Sans`, `Manrope`, `Libre Baskerville` — never default system fonts or gradient text), `>= 4.5:1` contrast via soft multi-pass drop shadows or clean editorial canvas, max 2 font families, and mobile readability (`>= 76 px` captions at `1080x1920`).
5. **Real UI & Depth Check:** On product/UI frames, confirm real `2x` captures (large enough to read at phone scale, `85–90%` width on 9:16) with soft layered shadow depth and generous whitespace — never coloured glow.
6. **Color Restraint:** Confirm at most one restrained accent color (drawn from the product or creator brand) used sparingly on key words or focal points (`1–10%` of frame).
7. **Visual Variety Check:** Verify consecutive panels alternate framing/layout naturally rather than repeating the same static shot.

## Step 3 — Targeted Revision Loop & Approval
- List every defect by panel number + exact coordinate/style fix.
- Re-render ONLY the preview sheet to confirm every defect is fixed, then proceed to full video render once all 7 checks pass.

## Pre-Flight Checklist
- [ ] Preview contact sheet generated and visually inspected before full render.
- [ ] Hard-fail Anti-AI-Slop check passed (zero neon pills, HUD grids, telemetry, dark caption boxes, or fake UI rectangles).
- [ ] Zero caption/lower-third collisions with speaker face or platform UI zones.
- [ ] Real installed fonts, clean whitespace, soft layered shadows, and mobile-readable UI verified.