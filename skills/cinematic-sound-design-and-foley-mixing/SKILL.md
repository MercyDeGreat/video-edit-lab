---
name: "Cinematic Sound Design & Foley Mixing"
description: "Use when building immersive 4-stem audio mixes with organic foley, silence notches, EQ voice pockets, rising loudness arcs, and platform-ready LUFS mastering."
---

## When to use
Use this skill on any edit where audio needs to feel cinematic, physical, and expensive—brand films, B-roll sequences, documentaries, YouTube essays, product reveals, and high-craft reels—going far beyond basic speech cleanup.

## Technique Families
- **F-SILENCE-NOTCH** — A 60–180 ms dead-air or `-20 dB` audio dip immediately before a major visual reveal or impact.
- **F-STOP-TIME-NOTCH** — Complete audio freeze/drop-out released on a heavy downbeat.
- **F-LOUDNESS-RAMP** — Gradual integrated loudness rise from opening intrigue to climax.
- **F-PICTURE-LEADS-SOUND** — Shifting key visual impacts 1–3 frames ahead of sound hits for crisp perceptual snap.
- **F-BRANDED-FADE-OUTRO** — Smoothly low-passing and fading music under the end card instead of hard-cutting to silence.

## Key Techniques
- **The 4-Stem Bus Architecture:**
  1. **Stem 1 — Dialogue / VO:** Target `-16` to `-14 LUFS` nominal; high-pass filter at `80–100 Hz` (removes mic rumble/HVAC), gentle presence boost `+1.5 to +2.5 dB` at `3–5 kHz`, de-esser at `6–8 kHz`, compressor `3:1` ratio with `-18 dB` threshold (`3–5 dB` gain reduction).
  2. **Stem 2 — Tactile Foley & SFX:** Layer real-world physical textures (cloth movement, footsteps, paper rustle, glass clinks, mechanical clicks, wind, camera shutter) peaking at `-12` to `-6 dBFS`. Always prefer **organic recorded foley** over generic stock synth whooshes.
  3. **Stem 3 — Ambience / Room Tone:** Continuous low-level bed (`-32` to `-26 dBFS`) matching the visual location (city hum, cafe murmur, rain, forest air, studio tone). Crossfade `300–600 ms` across scene changes so cuts never feel sterile or digital.
  4. **Stem 4 — Music Bed:** Sit `-18` to `-24 dB` under active speech, rising smoothly to `-8` to `-6 dB` during voice-free B-roll swells (attack/release ramps of `300–600 ms`).
- **EQ Pocket Carving (Zero Mud):**
  - On the Music Bus, apply a dynamic EQ cut of `-2.5` to `-4.0 dB` centered at `2.0–3.5 kHz` (`Q = 1.2`) triggered by the Dialogue stem (or static dip under VO). This keeps music sounding full in the lows and highs while vocals stay effortless to hear on phone speakers.
- **Pre-Payoff Silence Notch:**
  - Right before a reveal, drop, or key twist, pull music and ambience down by `-15` to `-25 dB` (or mute completely for `2–5 frames` / `65–165 ms`) leaving only a single dry foley sound (a click, breath, or latch). Then release the full mix on frame 0 of the reveal.
- **Stereo Width & Depth:**
  - Keep Dialogue and low sub-bass (`< 120 Hz`) strictly **mono/centered**. Pan subtle foley (passing cars, footsteps, UI clicks) `15–45%` L/R to match screen position.
- **Platform Loudness Targets:**
  - YouTube / TikTok / Reels / X: **`-14 LUFS` integrated**, true peak **`<= -1.0 dBTP`**, Loudness Range (LRA) `4–8 LU` for punchy social edits (`8–12 LU` for cinematic films).

## Retention Rules
- **Phone-speaker test:** Every mix must remain intelligible and punchy at 40% volume on a mono phone speaker—never rely solely on sub-60 Hz bass for impact.
- **Never cut audio to dead silence on an end card:** Carry music + subtle ambience smoothly under the final logo/title and fade out over `1.0–2.0s` (or low-pass sweep down to `400 Hz`).
- **Zero AI/stock audio slop:** Ban overused cartoon boings, tinny stock risers, synthetic laugh tracks, and harsh clipping whooshes.

## Common Mistakes to Avoid
- Stacking 4 loud SFX on top of dialogue so the viewer has to strain to hear words.
- Hard-cutting room tone at every edit point, creating distracting pumping silence between sentences.
- Leaving music at flat volume from start to finish with zero ducking, dynamic swells, or tension dips.
- Exporting at `-8 LUFS` (gets crushed by platform normalization) or `-24 LUFS` (sounds whisper-quiet in feeds).

## Output Format
1. **4-Stem Audio Cue Sheet:** `Timestamp | Dialogue/VO | Tactile Foley/SFX (Pan & dB) | Ambience Bed | Music State (dB & EQ) | Acoustic Purpose`.
2. **CapCut / NLE / ffmpeg Mixing Recipe:** Bus levels, EQ frequencies, ducking ramp durations, silence-notch timestamps, and `ffmpeg loudnorm=I=-14:TP=-1.0:LRA=7` mastering command.
3. **Pre-Flight Checklist:**
   - [ ] All 4 stems separated cleanly with continuous ambience across cuts.
   - [ ] Music carved `-3 dB` at `2–3.5 kHz` under speech; zero vocal masking.
   - [ ] Zero generic/synthetic stock SFX or fake vocal tracks in the timeline.
   - [ ] Final export verified at `-14 LUFS ± 0.5 LU` and `<= -1.0 dBTP` with smooth outro fade.
