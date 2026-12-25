---
name: "Style-Matching Recut Analyzer"
description: "Use when extracting a creator's quantitative editing Style Card (scenes, avg shot length, BPM, captions, hex palette, LUFS) from a reference video and recutting original clips in that matching style."
---

# Style-Matching Recut Analyzer

## When to use
Use when the user gives a reference video from any creator or brand and wants to extract its quantitative "style DNA" into a reusable Style Card—then recut their own original clips in that matching rhythm, look, and audio feel without copying the reference's content.

## Technique Families
- Quantitative Style-Card Extraction
- Adaptive Beat-Sync & Shot-Length Mapping
- Reference-Matched Color & Caption Transfer

## Key Techniques
1. **Extract the Quantitative Style Card (Measure, Never Guess):**
   - **Cut Rhythm:** Total scene/shot count, hard cuts vs. soft transitions, average shot length (ASL), shortest/longest shot, and shot-length curve (e.g., fast 0.6s hook -> 2.8s body -> fast payoff).
   - **Audio & Tempo:** Integrated loudness (LUFS), true peak (dBTP), loudness range (LRA), musical BPM, onset density, beat-sync alignment % (within `±80 ms`) vs. chance baseline, and music-to-voice ducking depth.
   - **Caption DNA:** Font family/weight pairing (e.g., light one-line captions vs. bold two-weight hero-word pop), case, vertical safe-zone position, words per line, and frame latency relative to voice (`≤ 2 frames`).
   - **Color & Contrast DNA:** Sample 5–7 representative frames to extract dominant background hex, highlight/accent hexes (e.g., dark charcoal + green/red status accents), skin-tone warmth, shadow lift/crush, and vignette strength.
   - **Motion & Framing:** Camera movement frequency (static vs. punch-in vs. speed ramp), aspect ratio (`9:16` / `16:9`), and smart face-centering behavior.
2. **Select the Sync Rule by Music & Footage Type:**
   - Steady-tempo music -> cuts on the 8th/quarter-note grid + beat-timed captions.
   - Drifting/live music -> sync to loudest hits + foley/SFX pickups.
   - Talking head -> speech cadence + ~100 ms J-cuts/picture lead.
   - Beauty/cinematic B-roll -> rhythm inside speed-ramp curves rather than frantic hard cuts.
3. **Recut Original Clips to the Style Card:**
   - Map the user's raw clips into the measured shot-length envelope and scene arc, applying smart reframe (face-centered for 9:16), silence cuts, reference-inspired LUT/grade (protecting natural skin tones), matched caption style, and real recorded SFX cues.
   - Always master the finished edit to **`-14 LUFS`** (`≤ -1.0 dBTP`), even if the reference video was over-compressed or clipping.
4. **Originality Rule:**
   - Copy the **quantitative style mechanics**, never the reference's footage, script, music track, or brand logos.

## Retention Rules
- Approve the storyboard / shot-by-shot Style Map before rendering the final export so every clip fits the target pacing.
- Keep shot-length variance alive: match the reference's contrast between burst cuts and breathing holds, not just its flat average.

## Output Format
Deliver:
1. **Reusable Style Card (JSON + Summary Table):** scenes, ASL, BPM, LUFS/LRA, caption spec, hex color palette, transition mix, and sync rule.
2. **Recut Storyboard & Timeline Plan:** mapping of the user's original clips to each beat/scene slot, with CapCut/ffmpeg execution steps and LUT/caption parameters.
3. **Pre-Flight Checklist:** originality audit (zero copied frames/assets), ±2 frame caption sync, skin-tone check, and `-14 LUFS` master verification.
