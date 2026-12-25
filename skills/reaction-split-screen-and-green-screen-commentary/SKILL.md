---
name: "Reaction, Split-Screen & Green-Screen Commentary"
description: "Use when editing commentary, breakdown, duet, or reaction videos with green-screen cutouts, picture-in-picture alternation, freeze-frame pointers, and dual-audio ducking."
---

## When to use
Use this skill when a creator is reacting to, analyzing, fact-checking, or breaking down another video, post, chart, or news clip—across TikTok/Reels green-screen breakdowns, YouTube commentary, or X video threads (20s–5 min).

## Technique Families
- **F-PIP-CANVAS-ALTERNATION** — Alternating full-frame commentator shots with source evidence anchored by a rounded-square or cutout PiP.
- **F-FAKE-FEED-FRAME** — Opening inside a recognizable social post/screenshot frame, then expanding into the full breakdown.
- **F-GLOWING-ARROW-GUIDE** — Drawing animated arrows, circles, or spotlights onto frozen source frames to direct viewer focus.

## Key Techniques
- **Green-Screen Cutout Proportions & Placement:**
  - Scale the cutout creator to **`22%–34%` of frame height**, anchored in the **bottom-left or bottom-center** (just above the `76%` bottom safe zone on 9:16), so the background evidence (tweet, article, chart, video) occupies `65%+` of the upper visual field completely unobstructed.
  - Apply clean edge keying/AI cutout with `1–2 px` edge feather and subtle drop shadow (`opacity 35%`, `blur 15 px`) so the commentator separates cleanly from bright or busy screenshots.
- **Freeze-Frame & Animated Callout Breakdowns:**
  - When highlighting a specific detail inside a moving source clip, **freeze-frame** the source (`hold 1.5–3.0s`), dim the background by `25–35%`, and draw an animated glowing circle/arrow (`200–350 ms` Trim Path ease-out, accent color `#EF4444` or `#FACC15`) synced to a crisp subtle pen/pop foley (`-14 dB`).
- **Split-Screen Hierarchy (Top/Bottom & Side-by-Side):**
  - On `9:16`, use a **60/40 or 65/35 vertical split** (source clip on top `60%` for clear viewing, creator reaction on bottom `40%`—never tiny postage-stamp source clips).
  - Alternate layouts every `4–8 seconds` (e.g., Full-Frame Hook -> Green-Screen over Tweet -> 60/40 Video Split -> Full-Frame Punchline) to keep visual momentum high.
- **Dual-Audio Ducking & Hand-Offs:**
  - Never let the source video's audio fight the commentator's voice. When the commentator speaks, duck source clip audio to **`-22` to `-28 dB`** (or mute completely during freeze-frames) with fast `120–200 ms` ducking ramps.
  - When letting the source clip play a key line, cut the commentator's mic cleanly and bring source audio up to **`-14 LUFS`** so the viewer hears the exact quote effortlessly.

## Retention Rules
- **Transformative value every 3–6 seconds:** Never sit silently nodding for 15 seconds while a source clip plays—interject with a zoom, freeze-frame pointer, reaction cut, or crisp commentary beat.
- **Point directly at the evidence:** If using a green screen, position the creator's eyeline/gesture toward the highlighted section of the background asset.
- **Zoom screenshots to readability:** Crop every tweet, headline, or chart to the 1–2 lines that matter; never paste an uncropped full-page screenshot behind a talking head.

## Common Mistakes to Avoid
- Making the green-screen cutout huge (`60%` of the frame) so it blocks the exact video or text being discussed.
- Leaving source clip music and dialogue blaring at `-10 dB` underneath the commentator's voice.
- Using a static green-screen background for 60 seconds straight with zero zooms, highlights, or layout switches.
- Forgetting platform UI safe zones on the right edge, letting TikTok/Reels icons cover the source clip's text.

## Output Format
1. **Commentary Layout & Audio Cue Sheet:** `Timestamp | Layout Mode (Full/Green-Screen/60-40 Split/Freeze) | Source Asset & Crop | Callout/Pointer | Commentator Audio dB | Source Audio dB`.
2. **CapCut / NLE / ffmpeg Recipe:** Cutout scale/position coordinates, 60/40 split-screen mask math, freeze-frame dim & arrow animation timing, and dual-track ducking levels.
3. **Pre-Flight Checklist:**
   - [ ] Cutout occupies `22%–34%` height and never obscures key source text or action.
   - [ ] Source audio ducks cleanly to `-24 dB` or mute whenever commentator speaks.
   - [ ] Layout or visual focus resets at least every `4–8 seconds`.
   - [ ] Every referenced quote/detail is zoomed and clearly readable on a phone screen.
