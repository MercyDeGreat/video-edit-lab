---
name: "Visual Storyboard Pre-Render QA Gate"
description: "Use before rendering any AI-assisted, code-based (Remotion/ffmpeg), or complex CapCut edit to visually audit layout, caption safe zones, contrast, and pacing in seconds before committing render time."
---

# Visual Storyboard Pre-Render QA Gate

Fixing a still preview takes seconds; fixing a rendered video wastes minutes and compounds errors. Run this visual gate before every full render.

## Step 1 — Generate the Multi-Panel Preview Sheet
Render 4 to 8 representative still frames (1 per major scene/template type: Hook, Proof Wipe, Motion/UI Card, PiP Screen Recording, Caption Heavy Beat, CTA/End Card) into a single labeled contact sheet (`2x3` or `2x4` grid with timecodes and scene labels).

## Step 2 — Run the 6-Point Visual Collision Audit
Inspect the contact sheet directly (never assume layout from code or timeline tracks alone):
1. **Face & Mouth Safe Zone:** Do captions, badges, or pop-ups touch the speaker's eyes, nose, or mouth? (Minimum 12% vertical clearance below chin for bottom captions; top-right/left clear for floating props.)
2. **Frame Margin & Platform Safe Zones:** Keep all text and UI cards inside >= 6% horizontal and >= 8% vertical margins (for 9:16 shorts, keep bottom 20% and right 15% clear of platform UI chrome).
3. **PiP & UI Overlap:** On screen recordings, verify the speaker PiP never blocks tap targets, buttons, or highlighted focus rings.
4. **Typography & Contrast:** Verify >= 4.5:1 text-to-background contrast, max 2 font families, and readable size on a 6-inch phone screen (>= 42 px at 1080p for captions, >= 64 px for display cards).
5. **Color & Accent Discipline:** Confirm the primary brand accent stays focused on active elements (1–10% of frame) rather than flooding every box.
6. **Visual Variety Check:** Verify consecutive panels alternate layout/framing (e.g., speaker -> graphic -> UI -> live proof) rather than repeating the same static shot.

## Step 3 — Targeted Revision Loop & Approval
- List every defect by panel number + exact coordinate/style fix (e.g., `Panel 3: move caption down 80 px; Panel 5: shrink PiP from 26% to 19% width`).
- Re-render ONLY the preview sheet to confirm fixes, then proceed to full video render once every check passes.

## Pre-Flight Checklist
- [ ] Preview contact sheet generated and visually inspected before full render.
- [ ] Zero caption/pop-up collisions with speaker face or UI buttons.
- [ ] All text readable at mobile thumbnail scale with >= 4.5:1 contrast.
- [ ] Consistent PiP coordinates, font hierarchy, and brand accent hex across all panels.
