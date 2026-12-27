---
name: style-matching-recut-analyzer
description: Use when extracting a creator's quantitative editing Style Card (scenes, avg shot length, BPM, captions, hex palette, LUFS) from a reference video and recutting original clips in that matching style.
---

# Style-Matching Recut Analyzer

## When to use
Use when the user gives a reference video from any creator or brand and wants to extract its quantitative "style DNA" into a reusable Style Card, then recut their own original clips in that matching rhythm, look, and audio feel without copying the reference's content.

## Choose a pipeline

Use `python3 scripts/recreate_style.py --reference reference.mp4 --clips raw --music music.wav --output out/match --plan-only` to preview a montage. Review the source windows, motion and reuse in `edit_decisions.md`. Rerun without the last flag to render. This tool uses a separate soundtrack. If the words matter, use the transcript workflow and `run_pipeline.py` with the source sound.

The checklist below includes manual observations. Mark unknown values as unknown. Confirm any inferred typeface, sound cue or intent against the footage.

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
   - Talking head -> follow the sentence. Try a J-cut when the incoming voice should lead the picture.
   - Beauty/cinematic B-roll -> rhythm inside speed-ramp curves rather than frantic hard cuts.
3. **Recut Original Clips to the Style Card:**
   - Map the user's raw clips into the measured shot-length envelope and scene arc, applying smart reframe (face-centered for 9:16), silence cuts, reference-inspired LUT/grade (protecting natural skin tones), matched caption style, and real recorded SFX cues.
   - Always master the finished edit to **`-14 LUFS`** (`≤ -1.0 dBTP`), even if the reference video was over-compressed or clipping.
4. **Record the treatment:**
   - Save every Style Card in two clearly separated layers. **Measured Values** hold only numbers and detected facts (scene count, ASL, BPM, LUFS/LRA, beat-sync %, hex codes, caption size in px, caption vertical %). **Interpretive Notes** hold the written reading of those numbers. Never mix a guess into the measured layer.
   - **How It Was Achieved:** under the measured values, write a short plain-language recipe explaining how the reference produced its look and rhythm (for example: "cuts land on every 8th note, captions pop one hero word per line in a heavy grotesk, shadows are lifted with a warm grade, whooshes lead each transition by 2 frames"). This is what makes a Style Card reusable on new footage.
   - **Caption Look block:** record the saved caption styling as explicit fields: font family, size, weight, color, letter spacing, shadow (offset, blur, opacity), alignment, line height, and vertical position. Keep detected values in Measured Values and any judgment (for example "editorial, understated") in Interpretive Notes.
   - **Cover Frame:** save one representative still that best shows the style (a frame with the signature caption, grade, and framing) so the card can be recognized at a glance and reused by name.
   - Apply one-off feedback to the current edit. When the user asks for a reusable change, save supported rules with `editorial.py`. For example, `python3 scripts/editorial.py --preferences mine.velprefs.json --avoid velocity_ramp` suppresses automatic ramps on future runs with that profile. Use `--undo` to reverse the last change. The reference timing stays fixed. Treat notes about grading or caption placement as manual direction.
5. **Originality Rule:**
   - Copy the **quantitative style mechanics**, never the reference's footage, script, music track, or brand logos.

## Retention Rules
- Approve the storyboard / shot-by-shot Style Map before rendering the final export so every clip fits the target pacing.
- Keep shot-length variance alive: match the reference's contrast between burst cuts and breathing holds, not just its flat average.

## Output Format
Deliver:
1. **Reusable Style Card (JSON + Summary Table):** scenes, ASL, BPM, LUFS/LRA, caption spec, hex color palette, transition mix, and sync rule, split into **Measured Values** and **Interpretive Notes**, plus the **How It Was Achieved** recipe, the **Caption Look** block (font, size, weight, color, letter spacing, shadow, alignment, line height, vertical position), the **Cover Frame**, and any requested notes for reuse.
2. **Recut Storyboard & Timeline Plan:** mapping of the user's original clips to each beat/scene slot, with CapCut/ffmpeg execution steps and LUT/caption parameters.
3. **Pre-Flight Checklist:** originality audit (zero copied frames/assets), ±2 frame caption sync, skin-tone check, and `-14 LUFS` master verification.
