# Video Edit Lab

**Give an editing agent your footage and a brief. Review why each shot made the cut, then render an MP4 and keep the timeline.**

Created by [@MercyDeGreat](https://github.com/MercyDeGreat).

Say the same sentence into two microphones. The words match, but the difference in sound is the whole point. Video Edit Lab keeps both recordings by default and marks the pair in the paper edit and timeline. You can confirm a retake by its source number. [Try the two-sample test](benchmarks/README.md).

## Edit in the browser

[Open Studio with the sample footage](scripts/STUDIO.md). Inspect the action, change the order, trim the cut and place a close-up without losing the original sound. Export the story to render against the full-resolution files. Studio saves a browser recovery draft and exports corrected speech with the story. Try [three cuts of the same footage](scripts/STUDIO.md#compare-cuts) or [find a cutaway by picture](scripts/STUDIO.md#match-the-picture). The [20-clip test](benchmarks/README.md#real-footage) explains what was measured.

![Video Edit Lab Studio showing a floorwork clip, a two-shot timeline and sampled moments](examples/studio.jpg)

## Three edits from the camera footage

![A dancer shifting onto one hand, a close-up of coffee pouring and a subtitled interview](examples/footage-check.jpg)

The dancer needs the floor in view. The pour needs the center clear. The interview needs enough time to read the sentence. These frames come from three new renders of excerpts from demos 05, 07 and 08. The original showcase remains below for comparison.

Run `bash examples/footage-check.sh` after setup with Chromium and FFmpeg with libass. The [script](examples/footage-check.sh) crops out the old demo labels and subtitles, holds the first clear interview frame over a black transition and uses [manually timed captions](examples/interview.srt). The waterfall and coffee cut already exists in the source. The script prints a new output directory and returns a nonzero status if any render fails QA.

| Check | What happened |
|---|---|
| Dance | The single take runs 94 frames. Dark type sits above the action on the light wall. |
| Waterfall and coffee | The Room Tone title stays in one corner across the change of scene. |
| Interview | 205 frames with four phrase captions, no keyword animation and no automatic color conversion. |

All three outputs had zero clipped samples. The two shorter clips triggered duration warnings. The interview failed the mix check at 0.9 LU loudness range, the same as the input. Listen to the speech before deciding whether to remix. Whisper was disabled for these checks.

## Try an edit with the included footage

You'll need Python 3.10+, FFmpeg and ffprobe. Run these commands from the repository root. On Windows, use `python` if your launcher doesn't provide `python3`.

```sh
python3 -m pip install -r scripts/requirements.txt
python3 scripts/doctor.py
python3 scripts/run_pipeline.py --clips showcase/06_kodak-halation-color-finishing.mp4 --story examples/grade-study.json --style field-test --out-dir out/study --plan-only
```

Open `out/study/edit_decisions.md`. The four shots put two untreated views next to their graded counterparts. Change the order or timing in [the story](examples/grade-study.json), then run the same command without `--plan-only`. The output folder includes `05_master.mp4`, timeline exports and an audio/video report. For animated titles, install Chromium with `python3 -m playwright install chromium` and add `--title "The same light, twice"`.

## Choose a starting point

| Your material | First step |
|---|---|
| Interview, tutorial or podcast | [Build a paper edit](scripts/README.md#dialogue-and-retakes) and review the lines marked for possible repetition. |
| Several shots and a story | [Choose each shot's role](scripts/README.md#story-and-timing), such as setup, tension, proof or payoff. |
| A reference and your own footage | Use [recreate_style.py](scripts/recreate_style.py) to match pacing and movement. This montage tool uses music and effects for audio. Use the main pipeline for spoken sound. |
| Feedback on a previous cut | [Save an editing preference](scripts/README.md#local-preferences), such as a longer payoff or fewer zooms. |

`--fx auto` considers visible movement, available footage, sound, shot purpose and time since the last accent. The editor or agent supplies the brief and the shots that prove it.

The [main pipeline](scripts/README.md#framing-and-cut-review) samples each shot for the plan preview. For a vertical version it can follow a presenter or protect the part of a screen you point out. After export, open the cut report to inspect the frames on either side of each edit and check for audio spikes. To reuse the pacing of an approved story, [save a local profile](scripts/README.md#local-preferences).

## Use with an editing agent

For the 32 playbooks and router from the default branch, run `npx skills add MercyDeGreat/video-edit-lab`. To include the scripts and style cards, use the bundled installer from this checkout instead.

```sh
./install.sh --claude
```

Keep `install_files.py` beside the installer. Updates and uninstall use file checksums to preserve local changes. When upgrading an older installation without a manifest, the installer saves differing files in a ZIP beside the destination and prints its path.

Use `--cursor` or `--codex` for those editors. On Windows, run the installer in Git Bash or WSL. The Python commands also work directly in the checkout.

> Cut my microphone test down to the question, both price points, the outdoor samples and my verdict. Keep the pause before my reaction. Show me the shot list and explain every proposed removal before rendering.

Start with the [agent guide](skills/video-edit-lab/SKILL.md), [CLI guide](scripts/README.md) or [repeatable tests and blind review](benchmarks/README.md).

## 12 Style Cards

The [style index](styles/README.md) describes each look. The main pipeline reads render defaults from the selected JSON card. Field Test and Room Tone also set role durations, motion rules and title design. Explicit CLI settings and source ranges take priority.

| Style Card | Format | FPS | Target Audio | Best For |
|---|---|---|---|---|
| [`field-test`](styles/field-test/style.md) | 16:9 / 9:16 | 24 | -14 LUFS | Side-by-side product tests with steady evidence shots and a cream label |
| [`room-tone`](styles/room-tone/style.md) | 16:9 / 9:16 | 24 | -14 LUFS | Small gestures, reaction holds and a quiet italic title |
| [`tech-hype-montage`](styles/tech-hype-montage/style.md) | 16:9 / 9:16 | 24 | -14.9 LUFS, 4.4+ LU LRA | Accelerating beat-locked hardware & builder montages |
| [`center-locked-icon-teaser`](styles/center-locked-icon-teaser/style.md) | 16:9 / 9:16 | 60 | -15.0 LUFS, 7.5 LU LRA | 9s pixel-locked brand teasers (2D motion + 3D plates) |
| [`dark-cinema-product-launch`](styles/dark-cinema-product-launch/style.md) | 16:9 | 60 | -14.0 LUFS, 6 to 9 LU | Linear / Apple / Stripe style 3D UI software launch films |
| [`editorial-talking-head`](styles/editorial-talking-head/style.md) | 16:9 / 9:16 | 24 | -14.0 LUFS, 100 ms J-cuts | Studio YouTube explainers & reviews (MKBHD / Cleo Abram craft) |
| [`documentary-paper-collage`](styles/documentary-paper-collage/style.md) | 16:9 / 9:16 | 24 | -14.0 LUFS, paper foley | Tactile paper, newsprint highlighter & animated map explainers |
| [`podcast-vertical-clip`](styles/podcast-vertical-clip/style.md) | 9:16 | 30 | -14.0 LUFS leveled voice | Active-speaker 9:16 podcast clips with safe-zone captions |
| [`velocity-speed-ramp-reel`](styles/velocity-speed-ramp-reel/style.md) | 9:16 / 16:9 | 60 | -14.0 LUFS + sub-drop | Automotive, sports & action 300% -> 40% beat-locked speed ramps |
| [`35mm-film-lifestyle-diary`](styles/35mm-film-lifestyle-diary/style.md) | 16:9 / 9:16 | 24 | -14.5 LUFS, 7.5+ LU LRA | Kodak Vision3 2383 halation, split grain & location ambience |
| [`direct-response-ugc-ad`](styles/direct-response-ugc-ad/style.md) | 9:16 | 30 | -14.0 LUFS upfront VO | 25 to 40s native vertical conversion ads with 0 to 3s proof hooks |
| [`kinetic-type-beat-flip`](styles/kinetic-type-beat-flip/style.md) | 16:9 / 9:16 | 60 | -14.0 LUFS + snap foley | High-contrast monochrome beat-flip typography & depth masking |

---

## Showcase

These are earlier examples. Their measurements describe those particular edits. For the revised logic, see the [benchmark and review method](benchmarks/README.md).

### 1. 9-Second Center-Locked Brand Teaser (`1920x1080 @ 60 fps`)
- **Verified metrics:** **100.0% beat/onset lock** (0-frame drift across a `0.267s -> 0.500s` decelerating mechanical click ramp), **-15.0 LUFS**, **-1.9 dBTP**, **7.5 LU** loudness range, **150 ms dead-silence pre-drop notch + 60 Hz sub-drop**, 8/8 QC pass, editable `.otio` timeline.
- **Visual craft:** 5 coded 60 fps 2D motion/typography plates + 5 lit 3D studio environment plates with a pixel-locked center icon in Obsidian, Bone White, and Warm Amber-Gold.

![9-Second Center-Locked Teaser Contact Sheet](examples/vel_teaser_9s_contact_sheet.jpg)

### 2. 15-Clip Tech Hype Montage (`1920x1080 @ 24 fps`, `14.58 s`)
- **Verified metrics:** **100.0% beat alignment** on a `136.0 BPM` grid (accelerating `1.3s -> 0.45s`), **-14.9 LUFS**, **-1.5 dBTP**, **4.4 LU** loudness range, 0 clipped samples, 8/8 QC pass, rated **ORIGINAL REMIX** (`0.053` mean NCC), editable `.otio`, `.fcpxml`, and `.edl` timelines.
- **Visual craft:** 15 distinct watermark-free real filmed HD clips unified with the `dark_minimal_ui` 3D `.cube` LUT and organic film grain, paired with an unused track and 5 real foley cues.

![15-Clip Tech Hype Montage Contact Sheet](examples/tech_hype_15_contact_sheet.jpg)

### 3. Flagship Film: *"CRAFT IN MOTION"* (36s)
- **Widescreen 16:9:** [showcase/craft_in_motion_16x9.mp4](showcase/craft_in_motion_16x9.mp4)
- **Vertical 9:16:** [showcase/craft_in_motion_9x16.mp4](showcase/craft_in_motion_9x16.mp4)
- **24-Frame Contact Sheet:** [showcase/flagship_qa_contact_sheet.jpg](showcase/flagship_qa_contact_sheet.jpg)

![Flagship Showcase Contact Sheet](showcase/flagship_qa_contact_sheet.jpg)

### Eight before-and-after edits

| # | Style | Watch Video |
|---|---|---|
| 01 | **3D UI Product Launch Promo** (Linear / Apple style) | [01_3d-ui-camera-choreography-promo.mp4](showcase/01_3d-ui-camera-choreography-promo.mp4) |
| 02 | **Vox-Style Documentary Paper Collage** | [02_vox-documentary-collage-animation.mp4](showcase/02_vox-documentary-collage-animation.mp4) |
| 03 | **Beat-Sync Speed Ramps & Hit-Frames** | [03_beat-sync-velocity-hit-frames.mp4](showcase/03_beat-sync-velocity-hit-frames.mp4) |
| 04 | **Seamless Whip-Pan & Mask Transitions** | [04_seamless-masking-whip-pan-match.mp4](showcase/04_seamless-masking-whip-pan-match.mp4) |
| 05 | **Kinetic Typography & Text-Behind-Subject** | [05_kinetic-type-depth-masking.mp4](showcase/05_kinetic-type-depth-masking.mp4) |
| 06 | **Film Halation & Cinema Color Grading** | [06_kodak-halation-color-finishing.mp4](showcase/06_kodak-halation-color-finishing.mp4) |
| 07 | **4-Stem Cinema Sound Design & Real Foley** | [07_cinematic-4stem-sound-design.mp4](showcase/07_cinematic-4stem-sound-design.mp4) |
| 08 | **Talking-Head J-Cuts & Clean Captions** | [08_talking-head-jcut-clean-captions.mp4](showcase/08_talking-head-jcut-clean-captions.mp4) |

![8 Major Skills Before-and-After QA Sheet](showcase/qa_major_v3_sheet.jpg)

---

## Explore what is inside

Click any section below to inspect the full technical toolkit.

<details>
<summary><strong>18 Python files (scripts/)</strong></summary>

Full copy-paste commands live in [scripts/README.md](scripts/README.md).

| Script | What it does |
|---|---|
| [scripts/studio.py](scripts/studio.py) | Build a local timeline with playable previews and downloadable decisions. |
| [scripts/footage.py](scripts/footage.py) | Sample movement, transcribe speech and rank cutaway descriptions. |
| [scripts/inserts.py](scripts/inserts.py) | Validate shot-relative inserts and animate two-point callouts. |
| [scripts/editorial.py](scripts/editorial.py) | Save or undo local preferences and explain the choices behind each edit. |
| [scripts/cut_review.py](scripts/cut_review.py) | Plan framing, soften audio joins and check the rendered cut points. |
| [scripts/doctor.py](scripts/doctor.py) | **Setup check** verifies Python, `ffmpeg`, `ffprobe`, and the Python packages, lists optional extras (OpenTimelineIO, Whisper, Node.js, Chrome) with one-line install hints, and supports `--json`. |
| [scripts/recreate_style.py](scripts/recreate_style.py) | **Reference matching** extracts any reference video's pacing, beat map, motion energy, and color mood, scores your raw clips for sharpness and action peaks, auto-crops baked-in letterbox or pillarbox bars, and renders an original remix MP4 + `.otio`/`.fcpxml`/`.edl` timeline + contact sheet. |
| [scripts/kinetic_fx.py](scripts/kinetic_fx.py) | **Motion effects** renders smooth S-curve velocity speed ramps (optical-flow slow-mo + shutter motion blur), beat-synced punch-zooms, damped impact camera shake (zero black borders), warm optical halation flash hits, and directional whip blur. |
| [scripts/run_pipeline.py](scripts/run_pipeline.py) | **Master pipeline** plans source ranges and can run reference analysis, music selection, optional kinetic FX (`--fx`), 3D LUT grade, editable timeline export, alpha lower-third, `-14 LUFS` master render, and automatic QA in one go. |
| [scripts/analyze_reference.py](scripts/analyze_reference.py) | Measures any reference video's cuts, pacing, BPM, loudness, and recommended beat-sync style. |
| [scripts/export_otio.py](scripts/export_otio.py) | Exports editable `.otio`, `.fcpxml`, and `.edl` timelines for DaVinci Resolve, Premiere Pro, and Final Cut Pro. |
| [scripts/rough_cut_paper_edit.py](scripts/rough_cut_paper_edit.py) | Checks possible retakes and writes a paper edit, cut list and EDL. |
| [scripts/render_motion_alpha.py](scripts/render_motion_alpha.py) | Renders HTML/CSS/SVG motion graphics frame-by-frame to transparent ProRes 4444 `.mov` or `.mp4`. |
| [scripts/build_lut.py](scripts/build_lut.py) | Generates verified `.cube` 3D color grading LUTs (`kodak2383_warm`, `dark_minimal_ui`, `vox_editorial`, `log_to_rec709_clean`). |
| [scripts/audit_master.py](scripts/audit_master.py) | Checks finished renders for clipping, loudness, frame rate lock, black frames, and safe zones. |
| [scripts/mix_listen_qa.py](scripts/mix_listen_qa.py) | Listens back to the final mix with Whisper to catch music drowning out speech or audio clipping. |
| [scripts/compare_reference.py](scripts/compare_reference.py) | Compare sampled frames and pacing against the reference. Similarity alone cannot establish originality. |
| [scripts/asset_library.py](scripts/asset_library.py) | Track style references and the sounds you import. Exclude recently used tracks from searches. |

</details>

<details>
<summary><strong>All 32 Editing Skills (skills/)</strong></summary>

### Setup & Reference Analysis
- [video-edit-lab-onboarding](skills/video-edit-lab-onboarding/SKILL.md) - First-run setup and project router.
- [Style-Matching Recut Analyzer](skills/style-matching-recut-analyzer/SKILL.md) - Extract a creator's pacing, BPM, captions, and palette to recut your own clips.
- [motion-video-analysis](skills/motion-video-analysis/SKILL.md) - Shot-by-shot reference breakdown and technique extraction.

### Hooks, Pacing & Retention
- [Opening a video](skills/first-3-second-viral-hook-architect/SKILL.md) - Choose an opening question, demonstration or reaction that the footage can support.
- [Talking-Head Retention Overlays](skills/talking-head-retention-overlays/SKILL.md) - Time captions and labels to the words and keep the evidence visible.
- [Speech J-Cut & Silence-Trim Pacing](skills/speech-j-cut-and-silence-trim-pacing/SKILL.md) - Protect reactions and choose where speech and picture should change.
- [Before-and-After Proof Cuts](skills/before-and-after-proof-cuts/SKILL.md) - Fast raw-vs-edited visual transformation cuts.
- [Structuring a long YouTube video](skills/long-form-youtube-retention-architecture/SKILL.md) - Open loops, re-hooks, and chapter pacing for 8 to 30 min videos.
- [Emotional Pacing & Comedic Timing](skills/emotional-pacing-and-comedic-timing/SKILL.md) - Strategic silence, reaction L-cuts, and music drop-outs.
- [Loops and end cards](skills/seamless-loop-and-end-card-retention-engineering/SKILL.md) - Seamless visual and audio loops for short-form retention.

### Rhythm, Transitions, 3D Motion & Typography
- [Cutting to the music](skills/adaptive-audio-visual-rhythm-and-beat-sync-director/SKILL.md) - Pick the right cut-sync law for each music type.
- [Beat-Sync Velocity & Speed Ramps](skills/beat-sync-velocity-and-speed-ramps/SKILL.md) - Beat-grid cuts, smooth speed curves, and impact hit-frames.
- [Seamless Masking & Match Cuts](skills/seamless-masking-and-match-cuts/SKILL.md) - Match-on-action cuts, whip-pans, and masked transitions.
- [Kinetic Typography & Lyric Depth Editing](skills/kinetic-typography-and-lyric-depth-editing/SKILL.md) - Beat-flipped typography and text-behind-subject reveals.
- [3D UI Camera Choreography & Motion Physics](skills/3d-ui-camera-choreography-motion-physics/SKILL.md) - Linear/Apple-style 3D perspective software promos with spring physics.

### Sound, Color & Film Finishing
- [Cinematic Sound Design & Foley Mixing](skills/cinematic-sound-design-and-foley-mixing/SKILL.md) - 4-stem cinema audio mixes with real foley and `-14 LUFS` mastering.
- [Cinematic Color Grading & Film Emulation](skills/cinematic-color-grading-and-film-emulation/SKILL.md) - Camera LOG to ACEScct/Rec.709, skin-tone protection, and 3D LUTs.
- [Film Halation & Tactile Texture Finishing](skills/film-halation-tactile-texture-finishing/SKILL.md) - Kodak Vision3 halation, film grain, and tactile paper textures.

### Format-Specific Playbooks
- [Screen-Recording & UI Zoom Choreography](skills/screen-recording-and-ui-zoom-choreography/SKILL.md) - Smooth screen-recording zooms and framing.
- [Dark Cinematic UI Product Promo](skills/dark-cinematic-ui-product-promo/SKILL.md) - Studio-grade 30 to 90s software launch films.
- [Documentary Collage, Map & Data Animation](skills/documentary-collage-map-and-data-animation/SKILL.md) - Vox/Johnny Harris tactile paper collages and animated maps.
- [Cinematic B-Roll & Product Macro Storytelling](skills/cinematic-b-roll-and-product-macro-storytelling/SKILL.md) - 5-shot macro coverage and smooth motion continuity.
- [Multi-Format Vertical Reframing & Podcast Clipping](skills/multi-format-vertical-reframing-and-podcast-clipping/SKILL.md) - Clean 9:16 active-speaker and split-screen reframing.
- [Reaction, Split-Screen & Green-Screen Commentary](skills/reaction-split-screen-and-green-screen-commentary/SKILL.md) - 60/40 splits, voice ducking, and freeze-frame callouts.
- [Direct-Response UGC & VSL Conversion Editing](skills/direct-response-ugc-and-vsl-conversion-editing/SKILL.md) - Proof-first hooks and clean conversion pacing.
- [Mixing generated and filmed footage](skills/ai-hybrid-footage-integration-zero-ai-slop/SKILL.md) - Match grain, black levels, and cadence when mixing AI cutaways with real footage.

### Pro Post-Production, Storyboards & QA
- [NLE Timeline Interchange (OTIO, FCPXML, Resolve & Premiere)](skills/nle-timeline-interchange-otio-fcpxml-resolve-premiere/SKILL.md) - Non-destructive multi-track timeline export and live NLE control.
- [Transcript Rough-Cut & Semantic B-Roll Assembly](skills/transcript-rough-cut-semantic-b-roll-assembly/SKILL.md) - Turn 15 to 120+ minutes of raw footage into a clean paper edit.
- [AI Rotoscoping, Depth & Point-Tracking VFX](skills/ai-rotoscoping-depth-point-tracking-vfx/SKILL.md) - Clean subject mattes, Z-depth layers, and camera-locked callouts.
- [Dialogue Post-Audio & Stem Restoration](skills/dialogue-post-audio-stem-restoration/SKILL.md) - Neural voice cleanup, de-reverb, and broadcast leveling.
- [motion-storyboard-from-brief](skills/motion-storyboard-from-brief/SKILL.md) - Turn any brief into a storyboard and shot list.
- [Storyboard review](skills/visual-storyboard-pre-render-qa-gate/SKILL.md) - Review framing, type and unnecessary effects before the render.

</details>

<details>
<summary><strong>115-Sound Real Audio Catalog, Standards &amp; Folder Layout</strong></summary>

- The catalog lists 115 sounds across 8 families (music beds, UI clicks, paper foley, organic whooshes, impacts/sub-drops, film textures, ambiences, and lifestyle foley). Full index: [docs/sound_library_catalog.md](docs/sound_library_catalog.md).
- **Typical delivery targets** `24.0 fps` or `60.0 fps` CFR, `-14.0 LUFS` integrated loudness, `<= -1.5 dBTP` true peak (zero clipping), `~100 ms` J-cuts for speech, `+-25 ms` beat-sync tolerance, and a final visual review.

```
video-edit-lab/
├── README.md
├── install.sh                 (1-line installer for Claude Code, Cursor & Codex)
├── LICENSE
├── benchmarks/               (fixtures and blind review)
├── tests/
├── docs/
│   └── sound_library_catalog.md
├── examples/
│   ├── grade-study.json
│   ├── vel_teaser_9s_contact_sheet.jpg
│   ├── tech_hype_15_contact_sheet.jpg
│   ├── kinetic_fx_contact_sheet.jpg
│   └── recreate_style_contact_sheet.jpg
├── styles/
│   ├── README.md
│   └── <style-id>/            (12 Style Cards: style.json + style.md)
├── scripts/
│   ├── README.md
│   ├── requirements.txt
│   ├── editorial.py
│   ├── cut_review.py
│   ├── doctor.py
│   ├── recreate_style.py
│   ├── kinetic_fx.py
│   ├── run_pipeline.py
│   ├── analyze_reference.py
│   ├── export_otio.py
│   ├── rough_cut_paper_edit.py
│   ├── render_motion_alpha.py
│   ├── build_lut.py
│   ├── audit_master.py
│   ├── mix_listen_qa.py
│   ├── compare_reference.py
│   └── asset_library.py
├── showcase/
│   ├── craft_in_motion_16x9.mp4
│   ├── craft_in_motion_9x16.mp4
│   ├── 01_3d-ui-camera-choreography-promo.mp4 ... 08_talking-head-jcut-clean-captions.mp4
│   ├── flagship_qa_contact_sheet.jpg
│   └── qa_major_v3_sheet.jpg
└── skills/
    ├── video-edit-lab/        (Unified skill router: SKILL.md)
    │   └── SKILL.md
    └── <skill-slug>/          (32 editing craft skills)
        └── SKILL.md
```

</details>

---

## License

[MIT](LICENSE) © 2026 MercyDeGreat
