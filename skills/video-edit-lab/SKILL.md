---
name: video-edit-lab
description: Plan and edit video from clips, a transcript or a reference. Use for rough cuts, product tests, interviews, montages, screen demos, sound, titles and editable timeline exports.
---

# Video Edit Lab

Work from the directory containing `skills/`, `styles/` and `scripts/`. If only the playbooks are installed, use their editing advice and identify any missing tools before promising a render. Check a full installation with `python3 scripts/doctor.py`.

## Decide what the viewer needs to see or hear

1. Read the brief and inspect the footage, including the audio. Find the moment that answers the viewer's question. Name the source file and time. If the footage does not show the answer, identify the missing shot.
2. Choose the smallest set of playbooks below that fits this edit. Use a style card for starting settings. Keep explicit instructions, the speaker's meaning and source continuity ahead of preset timing.
3. For dialogue, build a paper edit with the default review mode. Compare both recordings in each flagged pair. A speaker testing microphones may repeat the same line for each sample. Listen for changes in equipment or surroundings. Keep emphasis, corrections and two speakers agreeing. Confirm a redundant take with `--cut-beat ID` only when the source or brief supports it.
4. For a visual sequence, list the shots in viewing order. Give each a role and a specific reason. In a microphone test, let the audience hear the same phrase through each microphone, keep music out of both samples and leave a moment for the listener to decide before the verdict.
5. Run `--plan-only` and inspect the source strips linked in `edit_decisions.md`. Check the start, middle and end of a gesture, reaction, product reveal or screen change against the original footage. A strip can miss the decisive frame. For a screen demo, mark the region containing the control and its result with `focus`, or use a proof shot to show the entire screen. Remove a cut, title or effect that hides evidence.

## Give the footage the first say

- Start with the sound and image alone. In a demo, hold the actual click and the changed result together. In an interview, let a qualification or reaction finish. For a movement study, show where the weight lands before cutting away.
- Write a title only when it identifies a person, location or detail the viewer might miss. Replace slogans with something verifiable in the frame. If another clip could take the same headline unchanged, try deleting it.
- Check the plan for similar views across files. A repeated angle can prove a difference. Reusing a running shot to illustrate unrelated ideas adds little. Keep comparisons, remove filler and never delete repeated speech just because two frames match.
- Listen before adding a track. Preserve location sound, breaths and product noises. Use `--music` or `--auto-music` only when the brief benefits. Grade against a neutral reference. Check faces, highlights and white objects before applying a look.
- For captions, time a plain SRT to the final cut and supply `--captions`. Use a phrase at a time. Avoid automatic yellow highlights, bouncing words and extra labels over existing text. Review the beginning, midpoint and end of each title with motion playing. Check at phone size with sound muted and again with sound on.

## Review with the editor

When the editor wants a visual timeline or a choice between takes, build a local preview with `python3 scripts/studio.py --clips raw --out-dir out/studio`. Open its index.html in a browser. For a reviewed sequence supply `--story`. Pair the same `--clips`, `--fps` and optional `--broll` sources with the exported story in run_pipeline.py. Read [the Studio guide](../../scripts/STUDIO.md) for the optional local models and input formats.

Use a detected gesture or transcript match to locate footage. Confirm the action by watching it before covering a shot. Keep an important reaction in view. Check the close-up against the original sound. Treat retention changes as places to inspect. Only use a taste profile after the editor approves it. Never report blind preferences without actual returned ratings.

For a visual montage, compare the source order with the action and detail drafts. Keep automatic trims away from unmarked dialogue. Use the optional local picture model with scene descriptions from the brief. Inspect missing beats and confirm any picture match in motion before choosing B-roll or an effect. Use only supplied sounds and listen for dialogue masking. A repeated angle may be essential evidence.

Export the corrected story before closing Studio. For burned captions supply `--story-captions` with the saved story or use a separately approved SRT. Verify line breaks, font and timing in the final render. Local drafts and profiles can contain private details.

## Plan and render

A story file names clips from the supplied input. Times are in seconds. A `dialogue` shot runs to the source end unless you specify `seconds`. Verify both the start and the end of each range against the source.

```json
{"shots": [
  {"clip":"mic-a.mp4","role":"proof","in":1,"seconds":4,"why":"Hear the first outdoor phrase in full."},
  {"clip":"mic-b.mp4","role":"proof","in":2,"seconds":4,"why":"Hear the same phrase with the second mic."},
  {"clip":"host.mp4","role":"reaction","in":6,"seconds":2,"why":"Keep the look just before the verdict."}
]}
```

```sh
python3 scripts/run_pipeline.py --clips raw --story story.json --style field-test --out-dir out/test --plan-only
```

For a spoken edit use `--cutlist` with the paper edit's JSON instead of `--story`. Use `recreate_style.py` for a montage with a separate soundtrack. It does not preserve spoken source audio. See `scripts/README.md` for commands.

Rerun the chosen plan without `--plan-only` to render. Inspect `cut_review.json` and the frames on both sides of each cut. Play flagged transitions with headphones. If a flash is accidental, move the source boundary to a clean frame without losing a word or gesture, then render and check again. Preserve intentional flashes and sound hits. Check captions at phone size and review the mix and audit results. Deliver the MP4, requested timelines and any unresolved warnings. Verify imports before reporting success.

## Apply corrections

Apply one-off notes to the current story. When the user wants to reuse an approved edit's pacing, run `python3 scripts/editorial.py --preferences mine.velprefs.json --approve-edit out/test/edit_decisions.json`. Supply the same profile on a future story with the same style. Use `--undo` to reverse the last saved rule. Keep profiles local, outside the installation.

## Choose a playbook

| User Intent | Primary Skills (`skills/`) | Style Card (`styles/`) | CLI Tools (`scripts/`) |
|---|---|---|---|
| **Product comparison or demonstration** | `before-and-after-proof-cuts`, `screen-recording-and-ui-zoom-choreography` | `field-test` | `run_pipeline.py`, `editorial.py` |
| **Observational portrait or quiet reaction** | `emotional-pacing-and-comedic-timing`, `speech-j-cut-and-silence-trim-pacing` | `room-tone` | `rough_cut_paper_edit.py`, `run_pipeline.py` |
| **First-time setup / project routing** | `video-edit-lab-onboarding` | Any in `styles/` | `doctor.py`, `asset_library.py` |
| **Match a creator's style / recut from reference** | `style-matching-recut-analyzer`, `motion-video-analysis` | Extract new card or pick closest in `styles/` | `recreate_style.py` (auto-crops baked-in letterbox bars), `analyze_reference.py`, `compare_reference.py` |
| **High-energy tech/brand hype montage** | `adaptive-audio-visual-rhythm-and-beat-sync-director`, `beat-sync-velocity-and-speed-ramps` | `tech-hype-montage` | `kinetic_fx.py`, `run_pipeline.py`, `build_lut.py`, `audit_master.py` |
| **9s 60 fps center-locked logo/icon teaser** | `kinetic-typography-and-lyric-depth-editing`, `ai-hybrid-footage-integration-zero-ai-slop` | `center-locked-icon-teaser` | `render_motion_alpha.py`, `export_otio.py`, `audit_master.py` |
| **Dark software / SaaS launch film (Linear/Apple)** | `dark-cinematic-ui-product-promo`, `3d-ui-camera-choreography-motion-physics`, `screen-recording-and-ui-zoom-choreography` | `dark-cinema-product-launch` | `render_motion_alpha.py`, `run_pipeline.py`, `audit_master.py` |
| **Talking-head tutorial / YouTube review** | `speech-j-cut-and-silence-trim-pacing`, `talking-head-retention-overlays`, `long-form-youtube-retention-architecture` | `editorial-talking-head` | `rough_cut_paper_edit.py`, `run_pipeline.py`, `mix_listen_qa.py` |
| **Documentary paper collage & map explainer** | `documentary-collage-map-and-data-animation`, `film-halation-tactile-texture-finishing` | `documentary-paper-collage` | `build_lut.py`, `render_motion_alpha.py`, `run_pipeline.py` |
| **16:9 podcast / interview -> 9:16 vertical clips** | `multi-format-vertical-reframing-and-podcast-clipping`, `dialogue-post-audio-stem-restoration` | `podcast-vertical-clip` | `rough_cut_paper_edit.py`, `run_pipeline.py`, `mix_listen_qa.py` |
| **Automotive / sports / action speed-ramp reel** | `beat-sync-velocity-and-speed-ramps`, `seamless-masking-and-match-cuts`, `seamless-loop-and-end-card-retention-engineering` | `velocity-speed-ramp-reel` | `kinetic_fx.py`, `recreate_style.py`, `audit_master.py` |
| **35mm film travel / lifestyle / B-roll diary** | `cinematic-color-grading-and-film-emulation`, `film-halation-tactile-texture-finishing`, `cinematic-b-roll-and-product-macro-storytelling`, `emotional-pacing-and-comedic-timing` | `35mm-film-lifestyle-diary` | `build_lut.py`, `run_pipeline.py`, `audit_master.py` |
| **Direct-response UGC ad / conversion VSL** | `direct-response-ugc-and-vsl-conversion-editing`, `first-3-second-viral-hook-architect`, `before-and-after-proof-cuts` | `direct-response-ugc-ad` | `run_pipeline.py`, `mix_listen_qa.py`, `audit_master.py` |
| **Kinetic typography / lyric / text-behind-subject** | `kinetic-typography-and-lyric-depth-editing`, `ai-rotoscoping-depth-point-tracking-vfx` | `kinetic-type-beat-flip` | `render_motion_alpha.py`, `audit_master.py` |
| **Reaction / split-screen / commentary edit** | `reaction-split-screen-and-green-screen-commentary`, `first-3-second-viral-hook-architect` | `podcast-vertical-clip` or `editorial-talking-head` | `run_pipeline.py`, `mix_listen_qa.py` |
| **Long raw A-roll -> rough cut & B-roll assembly** | `transcript-rough-cut-semantic-b-roll-assembly`, `speech-j-cut-and-silence-trim-pacing` | `editorial-talking-head` | `rough_cut_paper_edit.py`, `export_otio.py` |
| **4-stem cinema sound design & dialogue cleanup** | `cinematic-sound-design-and-foley-mixing`, `dialogue-post-audio-stem-restoration` | Any in `styles/` | `asset_library.py`, `mix_listen_qa.py`, `audit_master.py` |
| **Export editable Resolve / Premiere / FCP timeline** | `nle-timeline-interchange-otio-fcpxml-resolve-premiere` | Any in `styles/` | `export_otio.py`, `run_pipeline.py` |
| **Brief -> storyboard / pre-render QA gate** | `motion-storyboard-from-brief`, `visual-storyboard-pre-render-qa-gate` | Any in `styles/` | `audit_master.py`, `compare_reference.py` |

---

The full checkout includes 32 playbooks alongside this router, 12 style cards in `styles/` and 15 Python files in `scripts/`. The repository also includes a sound catalog at `docs/sound_library_catalog.md`. Verify the actual media paths before planning any cue.
