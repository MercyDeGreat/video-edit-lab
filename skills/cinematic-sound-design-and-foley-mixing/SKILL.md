---
name: cinematic-sound-design-and-foley-mixing
description: Named "Cinematic Sound Design & Foley Mixing". Use when building immersive 4-stem audio mixes from a curated 100+ real sound library with zero single-track reuse, sculpted dynamic range (LRA 6–9 LU), tactile UI clicks and foley, 150–350 ms pre-drop silence notches, 60 Hz sub-drops, and -14 LUFS mastering.
---

## When to use
Use this skill on any edit where audio needs to feel cinematic, physical, and expensive, brand films, B-roll sequences, documentaries, YouTube essays, product reveals, and high-craft reels, going far beyond basic speech cleanup.

## Curated Real Sound Library & Zero-Reuse Rule
- **Never reuse one single music track across multiple videos or showcase demos.** Match every edit to its own genre-appropriate, BPM-verified real music bed and bespoke layered foley.
- **Zero AI-generic or synthesized audio slop:** Never synthesize fake Python/numpy sine-wave clicks, white-noise whooshes, cartoon boings, tinny stock risers, or generic EDM loops. Always draw from verified, human-recorded, license-safe audio files (CC0, CC BY-SA, or royalty-free studio recordings).
- **8-Family Production Sound Architecture (100+ verified recordings recommended in local library `./sound_library/`):**
  1. **Genre-Matched Music Beds (BPM-indexed):** Separate tracks for Dark Minimal/UI Launches, Warm Lo-Fi/Talking-Head, Punchy Hip-Hop/Trap Velocity, Vox-Style Documentary Pulse, High-Tempo Kinetic Percussion, Acoustic/Lifestyle Macro, and Filmic Cinema Score.
  2. **Tactile UI & Mechanical Clicks:** Close-mic mouse clicks, laptop single keys, mechanical keyboard switches, metallic dials, light-switch latches (Apple/Linear/Figma aesthetic).
  3. **Paper, Collage & Documentary Foley:** Paper slides, page turns, highlighter/marker strokes, pencil scratches, paper rips/slices, scissors cuts, tape peels (Vox/Johnny Harris aesthetic).
  4. **Organic Air Whooshes & Whip-Pans:** Natural air passes, cloth swishes, camera whip-pan sweeps (no harsh sci-fi lasers).
  5. **Cinema Impacts, Sub-Drops & Risers:** Deep cinema booms, knocking sub-bass drops, reverse tension swells, trailer risers, subtle editorial drum thuds.
  6. **Film, Camera & Analog Textures:** 35mm/SLR mechanical shutters, lens autofocus motors, vinyl needle drops, tape-stop/rewind, vintage typewriter ticks.
  7. **Location Ambiences & Room Tone:** Office/workspace room tone, cafe murmur, rain on glass, urban night air, forest wind/birds, waterfall/river, subway hum.
  8. **Product & Lifestyle Foley:** Espresso brewing, liquid pours, glass/ceramic clinks, ice drops, footsteps, cloth rustle, typing bursts.

## Technique Families
- **F-SILENCE-NOTCH**, A `150–350 ms` dead-air or `-18` to `-25 dB` audio dip immediately before a major visual reveal or `55–65 Hz` sub-drop.
- **F-STOP-TIME-NOTCH**, Complete audio freeze/drop-out released on a heavy downbeat.
- **F-LOUDNESS-RAMP**, Gradual integrated loudness rise from opening intrigue to climax preserving `6.0–9.0 LU` dynamic range.
- **F-PICTURE-LEADS-SOUND**, Shifting key visual impacts 1–3 frames ahead of sound hits for crisp perceptual snap.
- **F-BRANDED-FADE-OUTRO**, Smoothly low-passing and fading music under the end card instead of hard-cutting to silence.

## Key Techniques
- **Stop Over-Flattening Dynamic Range (LRA 6.0–9.0 LU Target):**
  - While mastering final output to `-14.0 LUFS` (`<= -1.5 dBTP`), deliberately preserve a **Loudness Range (LRA) of `6.0–9.0 LU`** (matching Linear `10.8 LU`, Runway `8.4 LU`, STRIDE ONE `7.5 LU`, Apple `7.3 LU`) via genuine quiet pockets, breathers, and dynamic builds instead of brickwall-squashing every second to `-14 LUFS`.
- **Mandatory 4-Stem Bus Architecture:**
  1. **Stem 1, Dialogue / VO:** `-16` to `-14 dBFS` nominal; high-pass filter at `85 Hz` (removes mic rumble/HVAC), gentle presence boost `+2 dB` at `3.5 kHz`, de-esser at `6–8 kHz`, compressor `3:1` ratio (`3–5 dB` gain reduction).
  2. **Stem 2, Tactile Foley & UI Micro-Clicks:** Crisp mechanical keystrokes, pointer clicks (`-18 dBFS`), paper rustles on collage pop-ins, glass clinks, organic air whooshes panned `15–45%` L/R with motion direction. Always prefer **organic recorded foley** over generic stock synth whooshes.
  3. **Stem 3, Ambience, Risers, Sub-Drops & Silence Notches:** Continuous low-level room tone/ambience (`-32` to `-26 dBFS`, crossfaded `300–600 ms` across scene changes) PLUS `150–350 ms` pre-drop silence notches cutting the music bed `-18 dB` right before a `55–65 Hz` sub-bass impact hit.
  4. **Stem 4, Music Bed:** Ducked `-12` to `-18 dB` under active speech with a `-3.5 dB` midrange EQ carve (`1–3.5 kHz`, `Q = 1.2`), rising smoothly to `-8` to `-6 dB` during voice-free B-roll swells (`300–600 ms` ramps).
- **Transient-Aligned SFX Placement:**
  - Align every SFX cue by its **first strong transient** (the first onset with normalized strength `>= 0.5`), placed **1 frame after** the picture action, because light reaches the eye before sound reaches the ear. Trim any quiet lead-in before that transient so the file start does not decide the timing.
  - Never align a cue by its loudest peak: on long sounds the peak arrives late (about `1.5 s` into a sub-drop), so peak alignment plays the hit early. A riser built to swell into an impact is the exception: its arrival peak is the hit, so land that peak on the reveal.
  - This works with `F-PICTURE-LEADS-SOUND`: the picture action leads, and the SFX transient follows about 1 frame later.
- **Take Rotation on Repeated Sounds:**
  - Whenever a sound repeats (clicks, whooshes, paper flips, key ticks), rotate **2 to 3 distinct takes or variations** and vary level slightly, so repetition never sounds robotic. The same whoosh on every cut is one of the most common template tells.
- **SFX-to-Bed Separation:**
  - Keep key SFX hits **3 to 6 dB above the music bed** at the moment they land so tactile moments cut through cleanly, while dialogue stays intelligible.
- **Stereo Width & Depth:**
  - Keep Dialogue and low sub-bass (`< 120 Hz`) strictly **mono/centered**. Pan subtle foley (passing cars, footsteps, UI clicks) `15–45%` L/R to match screen position.
- **Platform Loudness Targets:**
  - YouTube / TikTok / Reels / X: **`-14 LUFS` integrated**, true peak **`<= -1.5 dBTP`**, Loudness Range (LRA) **`6.0–9.0 LU`**.

## Retention Rules
- **Phone-speaker test:** Every mix must remain intelligible and punchy at 40% volume on a mono phone speaker, never rely solely on sub-60 Hz bass for impact.
- **Never cut audio to dead silence on an end card:** Carry music + subtle ambience smoothly under the final logo/title and fade out over `1.0–2.0 s` (or low-pass sweep down to `400 Hz`).
- **Zero AI/stock audio slop & zero single-track fatigue:** Every project pulls from a curated multi-genre library so viewers never hear the same recycled music bed or synthetic sound effects.

## Common Mistakes to Avoid
- Reusing one music bed or synthetic whoosh across an entire batch of videos.
- Brickwall-flattening the entire edit to `1–2 LU` LRA so drops have zero emotional lift.
- Stacking 4 loud SFX on top of dialogue so the viewer has to strain to hear words.
- Hard-cutting room tone at every edit point, creating distracting pumping silence between sentences.
- Leaving music at flat volume from start to finish with zero ducking, dynamic swells, or tension dips.
- Aligning SFX by file start or loudest peak instead of the first strong transient, or repeating one identical take of a click or whoosh.

## Output Format
1. **Sound Palette Selection:** Selected unique Music Bed (with verified BPM & genre) + 4–6 matched real foley/ambience assets from the curated library.
2. **4-Stem Audio Cue Sheet:** `Timestamp | Dialogue/VO | Tactile Foley & UI Clicks (Pan & dB) | Ambience / Silence Notch / Sub-Drop | Music State (dB & EQ) | Acoustic Purpose`.
3. **CapCut / NLE / ffmpeg Mixing Recipe:** Bus levels, EQ frequencies, ducking ramp durations, silence-notch timestamps, and `ffmpeg loudnorm=I=-14:TP=-1.5:LRA=7` mastering command.
4. **Pre-Flight Checklist:**
   - [ ] Unique, genre-matched real music bed selected (zero reuse across multi-video batches).
   - [ ] All 4 stems separated cleanly with continuous ambience across cuts.
   - [ ] Music carved `-3.5 dB` at `1–3.5 kHz` under speech; zero vocal masking.
   - [ ] Zero generic/synthetic stock SFX or fake vocal tracks in the timeline.
   - [ ] Every SFX aligned by its first strong transient (strength >= 0.5), 1 frame after the picture action; repeated sounds rotated across 2 to 3 takes; key hits 3 to 6 dB above the music bed.
   - [ ] Final export verified at `-14 LUFS ± 0.5 LU`, `LRA 6–9 LU`, and `<= -1.5 dBTP` with smooth outro fade.