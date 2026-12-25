---
name: Beat-Sync Velocity & Speed Ramps
description: Named "Beat-Sync Velocity & Speed Ramps". Use when editing music-driven reels, sports/car/action montages, or hype cuts with cubic U-curve speed ramps, 1–2 frame impact hit-frames, accelerating ASL curves, and >=6-sample 180° shutter motion blur locked to audio transients.
---

## When to use
Use this skill whenever music rhythm is the primary engine of the edit—such as action/sports reels, automotive or lifestyle beauty montages, anime/gaming velocity edits, travel hype cuts, or beat-drop promos (10–60s, 9:16 or 16:9).

## Technique Families
- **F-GRID-QUANTISED-CUTS** — Hard cuts locked to the 8th-note or quarter-note grid, leading the beat by 0–2 frames.
- **F-STRONG-HIT-SYNC** — Cutting only on the loudest 25% of audio onsets when tracks have live or drifting tempo.
- **F-U-CURVE-RAMP** — Fast entry → slow-motion apex → fast exit inside every clip, cutting at peak velocity.
- **F-HIT-FRAME-RAMP** — Pairing a U-curve speed ramp with a 1–2 frame impact hit-frame (micro-hold or `1.03x -> 1.00x` impulse) on the collision/beat apex.
- **F-BURST-BREATHE** — Alternating rapid 0.25–0.5s beat bursts with 1.5–2.5s slow-motion breathers and tightening ASL by 25–45% in the second half.
- **F-IMPACT-STACK** — 1–2 frame impact flashes, black blinks, and 3-frame micro-shakes on major drops.

## Key Techniques
- **Pick Sync Mode by Track Type:**
  - *Fixed-BPM electronic/hip-hop:* Quantize cuts to the 8th-note grid (at 120 BPM, 1 beat = 500 ms, 1 eighth = 250 ms). Place hard cuts 0–2 frames *before* the transient so human perception feels the cut land dead-on.
  - *Drifting/live/orchestral tracks:* Abandon the rigid grid and cut strictly on the loudest 25% of percussive onsets + added foley hits.
  - *Drop rule (universal):* The **first cut and primary bass drop must land within ±15 ms** (±0.5 frame) of the transient.
- **U-Curve Speed Ramping + Hit-Frame Law (HBCoop / Sam Kolder Standard):**
  - Shoot or source 60 fps / 120 fps footage whenever possible. On **24/30 fps** footage, keep slow-mo floor **`>= 50%`** or enable **Optical Flow** (`minterpolate=mi_mode=mci:mc_mode=aobmc`, CapCut Better Quality, Resolve Speed Warp) so slow segments never stutter.
  - Shape each 0.8–1.5s clip as a **U-curve**: enter at `360%–600%` (4–6 frames), dip to `45%–50%` over the hero action (0.4–0.9s), then ramp back up to `360%–600%` and **cut at maximum speed** so motion blur hides the splice.
  - **The Hit-Frame Law:** On every major beat apex or physical collision peak, pair the speed ramp with a **1–2 frame impact hit-frame** (micro-hold or 1-frame luminance/scale impulse `1.03x -> 1.00x`) synchronized within `±25 ms` of the audio transient.
  - **Stratified 180° Motion Blur (Minimum 6 Samples):** Never use 2–4 frame-blend ghosts. When applying code/Remotion or Python optical-flow shutter blur on fast ramps, use **6–16 stratified sub-frame samples** at `shutter = 0.5`.
- **Accelerating Shot-Length Curve & Burst-Breathe Pacing:**
  - Tighten second-half Average Shot Length (ASL) by **25–45%** relative to the opening half (e.g., `2.8s -> 1.5s`, matching Sam Kolder's measured `2.86s -> 1.48s`).
  - Group 4–6 fast cuts (0.25–0.45s each) into a 2-second burst, then release into a 1.5–2.2s slow-motion beauty hold before the next bar line.
- **Impact Frames & Micro-Shake:**
  - Preceding the main drop, insert a **1–2 frame black blink** or `150–350 ms` `-18 dB` silence notch so the drop hits twice as hard.
  - On major downbeats, apply a **3-frame impact shake** (amplitude 1.5–3% position + 0.5–1.5° rotation, decaying exponentially to 0 by frame 4) and optional 1-frame exposure flash (`+1.2 EV`, opacity 35–50%).
- **Audio Mastering:** Master to `-14 LUFS` integrated (`<= -1.5 dBTP`) while preserving `5–8 LU` dynamic lift into the drop.

## Retention Rules
- Every speed ramp must accelerate *into* a cut or *out of* a cut—never leave a fast spike stranded in the middle of a static shot.
- Maintain **one-axis motion continuity** across consecutive ramped cuts (push-in into push-in, pan-left into pan-left) to prevent visual whiplash.
- Keep impact flashes and shakes consistent in duration (3–4 frames max); reserve full-screen flashes for bar lines and drops only.

## Common Mistakes to Avoid
- Cutting 3–5 frames *late* after the beat transient, making the edit feel sluggish.
- Using 2–4 frame ghost blending instead of `>= 6`-sample shutter blur or optical flow.
- Putting optical-flow slow-mo on shaky handheld 24/30 fps clips without stabilizing first, creating jelly/smear artifacts.
- Overusing blinding white flashes on every snare hit instead of reserving accents for downbeats and drops.

## Output Format
1. **Beat Map & Pacing Plan:** Table listing `Timestamp | Bar/Beat | Audio Transient | Clip Action | Speed Curve (%->%->%) | Hit-Frame/FX | Duration`.
2. **CapCut / NLE / ffmpeg Recipe:** Exact BPM marker spacing, speed-curve keyframe percentages, Optical Flow / `>= 6`-sample shutter settings, shake decay values, and audio normalization/fade commands.
3. **Pre-Flight Checklist:**
   - [ ] Drop cut lands within ±15 ms of the audio peak; hit-frames lock within ±25 ms.
   - [ ] Every speed-ramp cut occurs at peak velocity with smooth cubic easing.
   - [ ] Optical Flow / `>= 6`-sample shutter blur verified artifact-free on all slow-motion segments.
   - [ ] Second-half ASL tightens 25–45% with burst-breathe cadence.
   - [ ] Master loudness sits at `-14 LUFS` (`<= -1.5 dBTP`) with zero clipping on the drop.