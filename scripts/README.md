# Video Edit Lab command line

Source sound is the default. Use `--music song.wav` for a specific bed or `--auto-music` for library selection. Existing `--no-music` commands remain valid. With no source audio or music the pipeline verifies silence and requests review. The transcript-free rough cut requires an audio track with detectable activity.

See [Studio](STUDIO.md) for the browser timeline, optional speech and pose models, B-roll, callouts and audience feedback.

## Titles, captions and repeated shots

A single clip without a style, reference or edit plan now plays through unless limited by `--max-duration`. With `--plan-only`, the preview compares small grayscale strips and flags similar views in `edit_decisions.md`. Review these by eye. No shots are dropped because they look alike.

For `--title`, the planner samples the framed source at four frames per second during the title. It picks one position for the full hold using visible faces, texture, movement and light. Default type switches between light and dark. Room Tone and Field Test keep their own colors. Review fast motion, long titles and footage with graphics because detection can miss them. Sampling precedes kinetic effects and final grading.

`--captions speech.srt` burns numbered plain UTF-8 SubRip cues into the MP4 with FFmpeg's subtitles filter. Use final timeline times with millisecond commas, one or two lines per cue, no markup and no overlapping cues. Check line wrapping at the target aspect ratio. Captions stay separate from editable timeline exports. When both captions and a title are present the title stays in the upper area.

## Setup

Requires Python 3.10+ and `ffmpeg` / `ffprobe` on `PATH`.

```bash
python3 -m pip install -r scripts/requirements.txt
# Optional for titles and motion graphics
python3 -m playwright install chromium
```

## Dialogue and retakes

```sh
python3 scripts/rough_cut_paper_edit.py --input review.mp4 --transcript words.json --out-dir out/paper
python3 scripts/run_pipeline.py --clips review.mp4 --cutlist out/paper/review_cutlist.json --fx auto --out-dir out/review --plan-only
```

Supply both source and transcript for a renderable, text-aware cut. Without a transcript the rough cut uses detected sound levels only. Without a media file the transcript produces a paper edit for review. The main pipeline takes the ordered V1 ranges and linked source sound, with timing rounded to frames. It does not import arbitrary effects, gaps or extra tracks from an NLE. Pass the original source in `--clips`.

- The default `--retakes review` flags possible repeats and keeps both takes. The first sample can be the control in a microphone test. Check the two source times before choosing a cut. The review note follows the cut list into the shot report and timeline markers. `--retakes off` skips comparison.
- `--retakes safe` can trim an unfinished phrase when the same speaker immediately restarts and extends it. Complete repeats stay for review unless confirmed. For example, add `"retake_of": 4` to beat 5 to confirm it repeats beat 4. Speaker, timing and intent checks still apply. Use `--cut-beat 4` for a manual cut.

- For a segmented transcript you can add `"intent": "comparison"`, `"emphasis"`, `"reaction"` or `"punchline"` to either line. The pair stays together even in automatic mode unless the editor explicitly cuts it. Comparison and emphasis can hold up to 0.4 seconds of the following pause. A punchline keeps up to 0.65 seconds of the pause just before it. Use `--hold-after` to override these defaults.
- Add `--keep-beat 4`, `--cut-beat 5` or `--hold-after 3=0.8` to the rough-cut command. Repeat those options for other source IDs. Holds stop at the next original line, even if that line was removed.
- Inspect `review_ids`, the source decisions and yellow markers. English cues suggest roles for review and preserve a little source room after questions and reactions. They never trigger removal. Check ambiguous speech and deliberate repetition manually.
- When speakers overlap on the same recording, the paper edit keeps the transcript rows and plays the shared audio once. Check `overlap_groups` and the yellow markers. Removing a transcript line cannot isolate one voice from a mixed recording. Use separate stems if a voice must be muted.
- The timeline rounds cumulative boundaries to output frames. Twenty 0.48-second cuts at 24 fps produce 230 frames (9.583 seconds), the nearest whole frame to 9.6 seconds. The paper edit, OTIO, FCPXML and EDL use the same boundaries at the same frame rate.

## Story and timing

```json
{
  "shots": [
    {"clip": "desk.mp4", "role": "setup", "why": "Show both microphones."},
    {"clip": "test.mp4", "role": "proof", "in": 2.0, "seconds": 4.5, "why": "Hear both outdoor samples."},
    {"clip": "face.mp4", "role": "reaction", "why": "Keep the pause before the verdict."}
  ]
}
```

Save this as `story.json` and run `python3 scripts/run_pipeline.py --clips raw --story story.json --style field-test --out-dir out/test --plan-only`. The [included color study](../examples/grade-study.json) works with the bundled footage. Each `clip` must be a unique filename or absolute path among the supplied clips. The array sets the order. Times are seconds. A reviewed sequence that exceeds `--max-duration` raises an error so the ending survives.

Roles include `setup`, `tension`, `proof`, `payoff`, `reaction`, `dialogue`, `detail`, `action` and `shot`. The last three can receive an automatic accent. The others keep their native movement. A `dialogue` shot without `seconds` plays from its chosen `in` point to the end of the source. Use `seconds` for a shorter excerpt. This takes priority over the style and any pacing preferences. The agent can suggest roles, but the script cannot infer a whole story from pixels.

- `--fx auto` samples the chosen window at eight frames per second. A steady marked detail may get a small push. Sustained movement with enough spare frames may get a ramp. Unlabelled source audio in the main pipeline, possible hard cuts and adjacent accents favor a clean cut. There are no automatic flashes or shakes.
- `--fx none` leaves kinetic effects off. Explicit names such as `--fx punch_zoom` override auto rules in the main pipeline. A manual velocity ramp changes picture timing, so avoid it on dialogue.
- Without a story or cut list, the main pipeline takes one excerpt per clip in input order. The two speech cards retain full takes. A duration cap never loops footage to fill time.
- `--style` reads the card defaults. Exact source durations override pacing preferences. Card titles need `--title` and Chromium. The timeline files carry source clips, timing and markers. Generated pixel effects and the mastered mix are rendered into the MP4.
- Use `--plan-only` on either pipeline. Review `edit_decisions.md` and `edit_decisions.json` before rerunning without the flag. Edit the source story or cut list to make corrections. The decision log is a report.
- Reference matching preserves the reference rhythm and selects sufficiently long clips by motion, quality and reuse. It creates a montage soundtrack from supplied music or foley. Without them expect silence. Use the main pipeline when preserving spoken sound is essential.

## Framing and cut review

The main pipeline uses `--framing auto`. Inspect the source samples at 10%, 50% and 90% of each selected range in the `--plan-only` report. They show the original frame so you can check what a crop would remove. Inspect the video itself for a brief reaction, a fast gesture or a change of shot.

When the aspect changes, the pipeline can shift the crop to keep detected frontal faces visible. For short shots with one gently moving face in all three samples, it can follow that movement. Separated subjects that cannot fit in the crop, proof shots and missing classifier support use the full image with padding. If no face is detected, check the center crop. Install the OpenCV 4 wheel from the requirements file for the local detector. It does not recognize identities or infer emotions.

For a product, gesture or screen recording, mark the region that needs to stay visible. The four fractions specify left, top, width and height in the displayed source. This example keeps a control near the right edge.

```json
{"shots":[{"clip":"demo.mp4","role":"proof","why":"Read the export setting.","focus":[0.72,0.3,0.22,0.4]}]}
```

Use `--framing center` for a fixed center crop or `--framing fit` to preserve the full source. Omit `focus` with either override. Automatic effects respect protected framing. Manual kinetic effects use their own center crop and cannot be combined with protected framing. Framing and effects apply to the MP4. The exported timelines reference the original media.

The main mix fades each side of a discontinuous audio cut for up to 5 ms, leaving continuous source ranges alone. Both rendering pipelines create `cut_review.json` and a frame strip for each internal join. The checks look for isolated black or white frames and unusually large sample changes near the edit. Inspect flagged transitions by ear and eye. A drum hit or a deliberate flash can also trigger a warning. A preview without a render has no final join checks.

## Local preferences

```sh
python3 scripts/editorial.py --preferences mine.velprefs.json --role payoff --extra-seconds 0.6
python3 scripts/editorial.py --preferences mine.velprefs.json --avoid velocity_ramp
python3 scripts/run_pipeline.py --clips raw --story story.json --style field-test --preferences mine.velprefs.json --out-dir out/test --plan-only
```

To reuse an approved story's pacing, save its decision report once. Each approval adds the median duration per role for that style. If you approve several edits, each edit gets one vote and the median wins. The profile stores durations, style and roles. Footage, paths and transcript text stay out of it.

```sh
python3 scripts/editorial.py --preferences mine.velprefs.json --approve-edit out/test/edit_decisions.json
```

Only flexible shots with a matching style and role use this pacing. Explicit durations, source limits and manual role adjustments take priority. Dialogue, unlabeled shots, cut lists and the montage grid are excluded. The first command below rejects an effect on shot two. The second reverses the latest change, including an approval if that was the last change.

```sh
python3 scripts/editorial.py --preferences mine.velprefs.json --decisions out/test/edit_decisions.json --reject-shot 2
python3 scripts/editorial.py --preferences mine.velprefs.json --undo
```

A rejection suppresses that automatic effect for that role on later runs using the same profile. The second command reverses the last preference. Duration changes apply only to flexible main-pipeline shots. For a role, the latest extra time replaces earlier values. The reference grid and explicit ranges stay fixed. Profiles contain rules only and stay local. Keep them outside the installation directory.


## 0. Master pipeline (`run_pipeline.py`)

The pipeline probes raw clips, extracts pacing/BPM from an optional reference video, optionally selects an unused BPM-matched music bed with `--auto-music` from the persistent library (`--exclude-recent 3`), builds an optional 3D `.cube` LUT, exports editable 7-track `.otio`/`.fcpxml`/`.edl` timelines, renders an optional ProRes 4444 alpha editorial lower-third, masters a Rec.709 2-pass `-14.0 LUFS` (`<= -1.5 dBTP`) MP4, and runs `audit_master.py`, `mix_listen_qa.py`, and `compare_reference.py` into a unified `pipeline_report.md` when applicable.

```bash
python3 scripts/run_pipeline.py \
  --clips showcase/01_3d-ui-camera-choreography-promo.mp4 showcase/03_beat-sync-velocity-hit-frames.mp4 showcase/06_kodak-halation-color-finishing.mp4 \
  --out-dir out/studio_run \
  --reference reference.mp4 \
  --sound-catalog /path/to/sound_library_catalog.json \
  --lut-preset kodak2383_warm \
  --title "VIDEO EDIT LAB v6" \
  --subtitle "ONE-COMMAND STUDIO PIPELINE" \
  --max-duration 12.0
```

## 1. Reference Video Analyzer (`analyze_reference.py`)

Measures resolution, CFR/VFR, shot/cut boundaries (PySceneDetect with FFmpeg scene fallback), BPM/beat grid and beat-sync alignment (librosa), EBU R128 loudness (LUFS, True Peak, LRA), and recommends the exact Video Edit Lab beat-sync law.

```bash
python3 scripts/analyze_reference.py \
  --input showcase/01_3d-ui-camera-choreography-promo.mp4 \
  --out out/ref_report.json \
  --md out/ref_report.md
```

## 2. Multi-Format NLE Timeline Exporter (`export_otio.py`)

Compiles a Video Edit Lab JSON edit plan into frame-accurate, 7-track studio timelines (`V1_A_ROLL`, `V2_B_ROLL`, `V3_GRAPHICS`, `A1_DIALOGUE`, `A3_FOLEY_SFX`, `A5_AMBIENCE`, `A7_MUSIC`) with color-coded editorial markers (`BLUE` beats, `RED` drops/silence notches, `GREEN` hook/acts, `YELLOW` review).

```bash
# Generate a sample 7-track timeline JSON and export .otio, .fcpxml, and .edl
python3 scripts/export_otio.py --demo --out-dir out/nle_exports --formats otio,fcpxml,edl

# Or compile your own JSON edit plan (including cutlists from rough_cut_paper_edit.py)
python3 scripts/export_otio.py --input out/rough_cut_cutlist.json --out-dir out/nle_exports --formats otio,fcpxml,edl
```

The exporter keeps source durations separate from sequence duration. It uses each clip's `source_duration_s` and stream flags when supplied, checks available local files with ffprobe and falls back to the furthest referenced source frame for offline media. Linked dialogue gets a separate audio lane without doubling sound from the picture track.

## 3. Transcript Rough-Cut & Paper Edit Builder (`rough_cut_paper_edit.py`)

Ingests either a Whisper/WhisperX word-timestamp JSON (`--transcript`) or a raw video/audio clip (`--input`, using FFmpeg `silencedetect`), reviews similar lines, applies conservative retake rules and trims gaps, and emits a Paper Edit Markdown, an OTIO-ready cut-list JSON, and a CMX 3600 `.edl`.

```bash
python3 scripts/rough_cut_paper_edit.py \
  --input showcase/08_talking-head-jcut-clean-captions.mp4 \
  --out-dir out/rough_cut
```

## 4. Automated Post-Render Master QC Gate (`audit_master.py`)

Checks pixel format (`yuv420p`), CFR lock, Rec.709 color tags, unintended black frames and freeze frames, and EBU R128 loudness (`-14.0 LUFS`, `<= -1.5 dBTP`, LRA), builds a labeled 12-frame QA contact sheet with safe-zone corner ticks, and exits `0` on PASS/WARN or `1` on FAIL.

```bash
python3 scripts/audit_master.py \
  --input showcase/08_talking-head-jcut-clean-captions.mp4 \
  --sheet out/qa_sheet.jpg \
  --json out/audit.json \
  --target-lufs -14.0 \
  --max-tp -1.5
```

## 5. 33x33x33 `.cube` 3D LUT Generator & Verifier (`build_lut.py`)

Generates standard `33x33x33` (`35,937` RGB triplets) `.cube` 3D LUTs (`kodak2383_warm`, `dark_minimal_ui`, `vox_editorial`, `log_to_rec709_clean`, plus custom overrides) and runs an automatic FFmpeg `lut3d` tetrahedral verification pass onto a synthetic grayscale, rainbow, and skin-tone QA ramp.

```bash
python3 scripts/build_lut.py \
  --preset kodak2383_warm \
  --size 33 \
  --out out/kodak2383_warm.cube \
  --test-ramp out/kodak2383_warm_qa.png
```

## 6. Deterministic Virtual-Clock Motion Renderer (`render_motion_alpha.py`)

Renders HTML/CSS/SVG/JS motion graphics frame-by-frame under a frozen browser clock (`Date.now`, `performance.now`, `requestAnimationFrame`, Web Animations API) using Playwright + Chromium so zero frames ever drop. Outputs true-alpha ProRes 4444 (`.mov`, `prores_ks -profile:v 4`) or clean H.264 (`.mp4`).

```bash
python3 scripts/render_motion_alpha.py \
  --demo --width 1920 --height 1080 --fps 24 --duration 2.5 \
  --out out/editorial_lower_third.mov
```

## 7. Final-Mix Speech Listen-Back & Loudness QA (`mix_listen_qa.py`)

[EBU R 128 S1](https://tech.ebu.ch/files/live/sites/tech/files/shared/r/r128s1.pdf) explains why loudness range is unreliable on short clips. This project treats LRA as a warning below six seconds, when even two non-overlapping three-second windows are unavailable. For longer clips an LRA under 3 LU prompts a listening check. A simultaneous mono peak-to-RMS gap below 4 dB fails this project's mix check. These are review thresholds and do not establish the cause of compression. Integrated loudness, peak and clipping checks still apply.

Audits rendered video/audio mixes for EBU R128 broadcast loudness (LUFS, True Peak, LRA), speech-band (300 to 3400 Hz) vs rumble (<150 Hz) and harshness (>6000 Hz) balance, digital clipping, silence gaps, and runs a local `faster-whisper` listen-back pass to catch music/SFX masking dialogue and compute optional script WER.

```bash
python3 scripts/mix_listen_qa.py \
  showcase/08_talking-head-jcut-clean-captions.mp4 \
  --target-lufs -14.0 --max-tp -1.0 \
  --json out/listen_qa.json --md out/listen_qa.md
```

## 8. Reference vs Edit Visual & Pacing Comparator (`compare_reference.py`)

Extracts N evenly spaced relative frames (10% to 90%) from a reference video and your edit, renders a labeled dark-mode side-by-side contact sheet JPEG (Left = REFERENCE, Right = EDIT), compares duration, resolution/fps, cuts/ASL, luma/contrast/saturation, and LUFS/True Peak/LRA, and measures frame similarity using normalized cross-correlation and dHash. Review the footage to interpret the result.

```bash
python3 scripts/compare_reference.py \
  --reference reference.mp4 \
  --edit showcase/craft_in_motion_16x9.mp4 \
  --out-sheet out/compare_sheet.jpg \
  --json out/compare_report.json --md out/compare_report.md
```

## 9. Persistent Style Card & Sound Library Manager (`asset_library.py`)

Maintains a cross-project JSON database (default `~/.video-edit-lab/library.json`) storing imported real sounds from `sound_library_catalog.json`, extracted Style Cards from `analyze_reference.py`, and project usage history so `search --exclude-recent N` enforces the zero-single-track-reuse rule.

```bash
python3 scripts/asset_library.py init
python3 scripts/asset_library.py import-sounds --catalog docs/sound_library_catalog.md
python3 scripts/asset_library.py add-style --from-json out/ref_report.json --name "Dark UI Promo"
python3 scripts/asset_library.py search --family music --bpm-min 90 --bpm-max 135 --exclude-recent 3
python3 scripts/asset_library.py mark-used --id M01 --project "launch_film_v1"
python3 scripts/asset_library.py stats
```

## 10. Studio Kinetic FX Engine (`kinetic_fx.py`)

Renders smooth C2 S-curve velocity speed ramps with optical-flow slow motion and 180-degree shutter motion blur, beat-synced punch-zooms, damped impact camera shake with automatic overscale (zero black borders), warm highlights-only halation flash hits, and directional whip blur. Also available inside `run_pipeline.py` via `--fx`.

```bash
python3 scripts/kinetic_fx.py --input clip.mp4 --output out/ramp.mp4 \
  --effect velocity_ramp,punch_zoom --duration 1.5 --fps 24
```

## 11. 1-Command Reference Style Recreation (`recreate_style.py`)

Give it any reference video plus a folder of your own raw clips or photos. It extracts the reference pacing, beat map, motion energy, and color mood, scores every clip for sharpness, action peaks, and exposure, auto-crops baked-in letterbox or pillarbox bars (recorded as `crop` in `clip_intelligence.json`), and renders your clips as an MP4 with editable `.otio`, `.fcpxml`, and `.edl` timelines and a contact sheet.

```bash
python3 scripts/recreate_style.py --reference reference.mp4 --clips ./my_clips \
  --music ./music.mp3 --output out/recreate
```

## 12. Preflight Setup Checker (`doctor.py`)

Checks Python, `ffmpeg`, `ffprobe`, core Python packages, and optional extras (OpenTimelineIO, Whisper, Node.js, Chrome) in about one second, with one-line install hints. Supports `--json`. Exits `0` when all required components are present, `1` otherwise.

```bash
python3 scripts/doctor.py
python3 scripts/doctor.py --json
```
