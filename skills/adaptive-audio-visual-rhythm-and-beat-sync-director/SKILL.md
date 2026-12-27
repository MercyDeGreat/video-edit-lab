---
name: adaptive-audio-visual-rhythm-and-beat-sync-director
description: Use when selecting the exact cut-sync law, pacing curve, and motion rhythm for any edit (music montage, dark-UI promo, talking-head tutorial, beauty reel, or transition pack) and verifying sync lift.
---

# Adaptive Audio-Visual Rhythm & Beat-Sync Director

Never force one sync rule onto every video. Match the cut-sync law to the audio architecture, then verify that your pacing beats random chance.

## Choose what sets the pace

| Material | Listen or look for | Editing choice |
|---|---|---|
| Music montage | A phrase change, distinctive transient or rising rhythm | Try cutting on selected beats. Leave weaker beats alone. |
| Product demonstration | The gesture, the response and the visible result | Hold long enough to inspect the result. Preserve elapsed time when speed is the claim. |
| Talking-head tutorial | The completion of a thought or an instruction | Change the picture when it shows something the speaker cannot convey alone. |
| Quiet observation | A shift in expression, movement or ambient sound | Follow that movement at its recorded speed. |
| Live performance | Drifting tempo and isolated accents | Mark actual hits by ear before trusting a beat grid. |

## Beat Grid Math, Pre-Hit Lead-In & Tracker Trust
- **Index-Based Beat Math (No Cumulative Drift):** compute frames per beat as `fps x 60 / BPM`, then compute every beat from its index: `beat_n = round(beat_0 + n x frames_per_beat)`. Never add a rounded beat interval to the previous beat, because the rounding error stacks (at `128 BPM` and `30 fps` it drifts about `2 frames` over `32 beats`). Use a bar line as a possible cut when the action supports it.
- **Pre-Hit Lead-In:** a kinetic move (zoom, whip, punch-in, title slam) that must land on a beat starts **`40 to 190 ms` before** the hit, so its arrival lands right on the beat. A reaction (shake, flash decay, settle) starts `0 to 45 ms` after the hit. A hit itself is an instant state change on the beat frame; easing into a hit kills its impact.
- **Trust the Tracker Only on Rhythmic Sections:** beat trackers invent a metronome grid on ambient, calm, or beatless stretches, often at double tempo. Check tracker confidence and the audio itself; on calm passages, cut on phrase, energy, and harmonic changes instead of phantom beats.

## Review the rhythm

Listen once without the picture. Mark the sounds that actually matter. Watch once muted and identify the first frame where each action becomes clear. Where those disagree, prioritize understanding the action or completing the sentence.

For a music edit, compare intended sync points against the nearest beat. Report the tolerance, count and any deliberately off-beat cuts. Dense tracks can give a high match rate by chance. When comparing versions, use the same beat map and random-cut baseline. For dialogue, verify the complete thought and listen for jumps at the edit.

Deliver the chosen cut times and a short reason for each important shift in pace.
