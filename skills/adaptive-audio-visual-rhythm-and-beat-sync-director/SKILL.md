---
name: adaptive-audio-visual-rhythm-and-beat-sync-director
description: Use when selecting the exact cut-sync law, pacing curve, and motion rhythm for any edit (music montage, dark-UI promo, talking-head tutorial, beauty reel, or transition pack) and verifying sync lift.
---

# Adaptive Audio-Visual Rhythm & Beat-Sync Director

Never force one sync rule onto every video. Match the cut-sync law to the audio architecture, then verify that your pacing beats random chance.

## Master Audio-to-Sync Decision Matrix
| Audio / Video Type | Sync Law | Target ASL | Key Signature Move |
|---|---|---|---|
| **Steady Studio Track (Montage / Edit)** | Quantize cuts to 8th-note grid (`<= 40 ms`) + bar-line chapters | `0.4–0.9 s` | Burst-and-breathe clusters + lyric-on-screen / lyric casting |
| **Product / Dark-UI Promo (VO + Beat)** | **4.0 s macro chapter grid** (2 bars @ 120 BPM) + `-150 ms` J-cuts | `1.5–1.9 s` hard / `0.6–0.9 s` micro | 4–5 s rapid live-action proof burst (`0.4–0.6 s` ASL) at ~65% mark |
| **Talking-Head Tutorial (VO-Led)** | Clause-boundary cutting + visual reset every 2–4 s | `2.0–3.8 s` median | Full-frame speaker <-> branded grid PiP alternation |
| **Beauty / Slow Aesthetic Footage** | Put the beat in **U-curve speed ramps** (`fast -> freeze -> fast`) | `1.0–1.8 s` (2-beat clips) | Strict 2-beat metronome before drop, then syncopate after drop |
| **Live / Drifting / Ambiguous Audio** | Cut on **loudest hits + SFX** or **motion velocity peaks** | `0.6–1.2 s` | Hide hard cuts under held overlays (`F-OVERLAY-CARRY-CUT`) |

## Beat Grid Math, Pre-Hit Lead-In & Tracker Trust
- **Index-Based Beat Math (No Cumulative Drift):** compute frames per beat as `fps x 60 / BPM`, then compute every beat from its index: `beat_n = round(beat_0 + n x frames_per_beat)`. Never add a rounded beat interval to the previous beat, because the rounding error stacks (at `128 BPM` and `30 fps` it drifts about `2 frames` over `32 beats`). Cut on the beat and change the layout on the bar.
- **Pre-Hit Lead-In:** a kinetic move (zoom, whip, punch-in, title slam) that must land on a beat starts **`40 to 190 ms` before** the hit, so its arrival lands right on the beat. A reaction (shake, flash decay, settle) starts `0 to 45 ms` after the hit. A hit itself is an instant state change on the beat frame; easing into a hit kills its impact.
- **Trust the Tracker Only on Rhythmic Sections:** beat trackers invent a metronome grid on ambient, calm, or beatless stretches, often at double tempo. Check tracker confidence and the audio itself; on calm passages, cut on phrase, energy, and harmonic changes instead of phantom beats.

## Designing the Pacing Arc (Burst <-> Breathe)
- **Hook (0–10%):** Fast visual cadence (`0.8–1.5 s`) to establish energy and prove value.
- **Setup / Demo (10–60%):** Controlled medium cadence (`1.8–3.5 s`) so information lands clearly without rushing comprehension.
- **Climax / Proof Burst (60–80%):** Compress ASL by `2–3x` (e.g., `0.4–0.6 s` rapid montage or accel ramp) to trigger a dopamine spike right before the offer.
- **CTA / Bookend (80–100%):** Hold `2.5–4.0 s` on a high-contrast CTA (or dark-to-light snap) + clean logo/loop close.

## Objective Sync Verification (No Vibes-Only Claims)
When auditing a music-synced edit:
1. Measure cut alignment within `+-40 ms` and `+-80 ms` of beats/onsets.
2. Always compute the **Monte-Carlo chance baseline** (500 random cut sets over the same duration) and report **lift over chance** (dense audio makes raw % look artificially high; real grid lock shows `>= 1.5x–2.5x` lift at `+-40 ms`).

## Pre-Flight Checklist
- [ ] Sync law explicitly chosen from the Audio-to-Sync Matrix before cutting.
- [ ] Beat timestamps computed from beat index and rounded at the end, not from summed rounded intervals.
- [ ] Moves that land on hits start 40 to 190 ms early; phantom beat grids ignored on calm or ambient stretches.
- [ ] Pacing arc includes a deliberate contrast between breathing beats and a proof/climax burst.
- [ ] Music-grid edits verified against chance baseline; VO edits verified for clause-boundary J-cuts.
- [ ] Ending resolves cleanly (hard CTA + logo bookend or frame-exact seamless loop).