---
name: "Beat-Sync Velocity & Speed Ramps"
description: "Use when editing music-driven reels, sports/car/action montages, or high-energy beat drops that need 8th-note grid cuts, U-curve speed ramps, optical flow, and impact frames."
---

## When to use
Use this skill whenever music rhythm is the primary engine of the edit—such as action/sports reels, automotive or lifestyle beauty montages, anime/gaming velocity edits, travel hype cuts, or beat-drop promos (10–60s, 9:16 or 16:9).

## Technique Families
- **F-GRID-QUANTISED-CUTS** — Hard cuts locked to the 8th-note or quarter-note grid, leading the beat by 0–2 frames.
- **F-STRONG-HIT-SYNC** — Cutting only on the loudest 25% of audio onsets when tracks have live or drifting tempo.
- **F-U-CURVE-RAMP** — Fast entry → slow-motion apex → fast exit inside every clip, cutting at peak velocity.
- **F-VELOCITY-PUMP** — Camera speed surges on downbeats and floats on off-beats.
- **F-BURST-BREATHE** — Alternating rapid 0.25–0.5s beat bursts with 1.5–2.5s slow-motion breathers.
- **F-IMPACT-STACK** — 1–2 frame impact flashes, black blinks, and 3-frame micro-shakes on major drops.

## Key Techniques
- **Pick Sync Mode by Track Type:**
  - *Fixed-BPM electronic/hip-hop:* Quantize cuts to the 8th-note grid (at 120 BPM, 1 beat = 500 ms, 1 eighth = 250 ms). Place hard cuts 0–2 frames (-67 to 0 ms at 30 fps, or -33 to 0 ms at 60 fps) *before* the transient so human perception feels the cut land dead-on.
  - *Drifting/live/orchestral tracks:* Abandon the rigid grid and cut strictly on the loudest 25% of percussive onsets + added foley hits.
  - *Drop rule (universal):* Even if the verse is loose, the **first cut and primary bass drop must land within ±15 ms** (±0.5 frame) of the transient.
- **U-Curve Speed Ramping:**
  - Shoot or source 60 fps / 120 fps footage whenever possible; enable **Optical Flow** (CapCut: Better Quality / Premiere: Optical Flow / Resolve: Speed Warp) for slow segments below 50%.
  - Shape each 0.8–1.5s clip as a **U-curve**: enter at `400%–800%` (4–6 frames), dip to `30%–50%` over the hero action (0.4–0.9s), then ramp back up to `400%–800%` (4–6 frames) and **cut at maximum speed** so motion blur hides the splice.
  - Use smooth S-curve/cubic bezier handles on speed keyframes—never sharp linear stairs that cause jerky playback.
- **Impact Frames & Micro-Shake:**
  - Preceding the main drop, insert a **1–2 frame black blink** or `-18 dB` silence notch (60–120 ms) so the drop hits twice as hard.
  - On major downbeats, apply a **3-frame impact shake** (amplitude 1.5–3% position + 0.5–1.5° rotation, decaying exponentially to 0 by frame 4) and optional 1-frame exposure flash (`+1.2 EV`, opacity 35–50%).
- **Burst-Breathe Pacing Curve:**
  - Never stay at 0.25s cuts for 30 seconds straight (causes viewer numbness). Group 4–6 fast cuts (0.25–0.45s each) into a 2-second burst, then release into a 1.5–2.2s slow-motion beauty hold before the next bar line.
- **Audio Mastering:** Keep music master at `-14 LUFS` integrated (`-1.0 dBTP` ceiling) with a `1–2 dB` dynamic lift on the drop (intro around `-16 LUFS`, drop hitting `-13 LUFS`).

## Retention Rules
- Every speed ramp must accelerate *into* a cut or *out of* a cut—never leave a fast spike stranded in the middle of a static shot.
- Maintain **one-axis motion continuity** across consecutive ramped cuts (e.g., push-in into push-in, pan-left into pan-left) to prevent visual whiplash.
- Keep impact flashes and shakes consistent in duration (3–4 frames max); reserve full-screen flashes for bar lines and drops only.
- On 30 fps footage slowed below 60%, avoid heavy background grid lines or fences that trigger optical-flow warping artifacts.

## Common Mistakes to Avoid
- Cutting 3–5 frames *late* after the beat transient, making the entire edit feel sluggish.
- Putting optical-flow slow-mo on shaky handheld 24/30 fps clips without stabilizing first, creating jelly/smear artifacts.
- Overusing blinding white flashes on every snare hit instead of reserving accents for downbeats and drops.
- Mixing random camera directions during 800% whip ramps so the viewer loses spatial orientation.

## Output Format
1. **Beat Map & Pacing Plan:** Table listing `Timestamp | Bar/Beat | Audio Transient | Clip Action | Speed Curve (%->%->%) | Impact/FX | Duration`.
2. **CapCut / NLE / ffmpeg Recipe:** Exact BPM marker spacing, speed-curve keyframe percentages, Optical Flow settings, shake decay values, and audio normalization/fade commands.
3. **Pre-Flight Checklist:**
   - [ ] Drop cut lands within ±15 ms of the audio peak.
   - [ ] Every speed-ramp cut occurs at peak velocity with smooth cubic easing.
   - [ ] Optical Flow verified artifact-free on all slow-motion segments.
   - [ ] Burst-breathe cadence prevents flat, fatiguing pacing.
   - [ ] Master loudness sits at `-14 LUFS` (`<= -1.0 dBTP`) with zero clipping on the drop.
