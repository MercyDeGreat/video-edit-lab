# Video Edit Lab

**Turn raw clips into clean, human-quality edits, or match any creator's pacing, without AI slop.**

Created by [@MercyDeGreat](https://github.com/MercyDeGreat).

Video Edit Lab gives your AI assistant real editorial taste (32 step-by-step editing playbooks), 10 ready-to-use Style Cards (`styles/`), 13 runnable Python tools, and a 115-sound real foley catalog. It works with **CapCut, Premiere Pro, DaVinci Resolve, Final Cut Pro, After Effects**, or direct code (`ffmpeg` / Remotion).

---

## Start in 60 seconds

### Option 1: 1-line install for your AI assistant (no coding needed)

Works with **Claude Code, Cursor, Codex, or Grok Bot**.

1. Install with the standard skills CLI (discovers all 32 craft skills plus the `video-edit-lab` router):
   ```bash
   npx skills add MercyDeGreat/video-edit-lab
   ```
   The skills CLI installs skill folders. To also copy the 10 Style Cards (`styles/`) and 13 Python tools (`scripts/`) next to them, use the bundled installer instead:
   ```bash
   git clone https://github.com/MercyDeGreat/video-edit-lab.git && cd video-edit-lab && ./install.sh --claude
   ```
   *(Swap `--claude` for `--cursor`, `--codex`, or `--all`. Remove cleanly anytime with `./install.sh --uninstall --claude`.)*

2. Ask your AI assistant in plain English:
   - *"Edit the clips in `./my_clips` using the `tech-hype-montage` style card and give me an editable DaVinci Resolve timeline."*
   - *"Study `reference.mp4` and recut my clips to match its beat and pacing, with zero AI overlays."*
   - *"Clean up the audio and cut out dead air and retakes from `talking_head.mp4` using `editorial-talking-head`."*

Your assistant automatically routes through `skills/video-edit-lab/SKILL.md`, picks the right playbooks from `skills/`, loads the matching preset from `styles/`, and runs the tools in `scripts/`.

### Option 2: Run the 1-command studio pipeline

If you want to run everything yourself from the terminal:

```bash
pip install -r scripts/requirements.txt
python3 scripts/doctor.py   # one-second setup check with install hints

python3 scripts/run_pipeline.py \
  --clips ./my_clips \
  --reference ./reference.mp4 \
  --title "MY LAUNCH" \
  --subtitle "BUILT WITH VIDEO EDIT LAB" \
  --out-dir ./output
```

In one run, `./output` gets:
- **`05_master.mp4`**: your finished 1080p edit, color-graded and loudness-mastered so it will not clip on TikTok, YouTube, or X.
- **`03_timeline.otio`, `.fcpxml`, `.edl`**: editable project files you can open straight in DaVinci Resolve, Premiere Pro, or Final Cut Pro.
- **`06_compare_sheet.jpg` & `pipeline_report.md`**: a side-by-side visual check and automatic audio/video quality report.

---

## 10 Ready-to-Use Style Cards (`styles/`)

Invoke any proven look by name. Each Style Card ships with machine-readable targets (`style.json`) and a full human production recipe (`style.md`) covering pacing, typography, caption safe zones, motion physics, and real foley. Full index: [styles/README.md](styles/README.md).

| Style Card | Format | FPS | Target Audio | Best For |
|---|---|---|---|---|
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

## Verified Studio Proofs

Every master below was built end-to-end with Video Edit Lab, passed **8/8 `audit_master.py` QC gates**, and exported alongside real editable NLE timelines (`.otio`, `.fcpxml`, `.edl`).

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

### 8 Before-and-After Skill Proofs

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
<summary><strong>13 Runnable Python CLI Tools (scripts/)</strong></summary>

Full copy-paste commands live in [scripts/README.md](scripts/README.md).

| Script | What it does |
|---|---|
| [scripts/doctor.py](scripts/doctor.py) | **1-second preflight setup check:** verifies Python, `ffmpeg`, `ffprobe`, and the Python packages, lists optional extras (OpenTimelineIO, Whisper, Node.js, Chrome) with one-line install hints, and supports `--json`. |
| [scripts/recreate_style.py](scripts/recreate_style.py) | **1-command reference style recreation:** extracts any reference video's pacing, beat map, motion energy, and color mood, scores your raw clips for sharpness and action peaks, auto-crops baked-in letterbox or pillarbox bars, and renders an original remix MP4 + `.otio`/`.fcpxml`/`.edl` timeline + contact sheet. |
| [scripts/kinetic_fx.py](scripts/kinetic_fx.py) | **Studio kinetic FX engine:** renders smooth S-curve velocity speed ramps (optical-flow slow-mo + shutter motion blur), beat-synced punch-zooms, damped impact camera shake (zero black borders), warm optical halation flash hits, and directional whip blur. |
| [scripts/run_pipeline.py](scripts/run_pipeline.py) | **1-command master pipeline:** runs reference analysis, music selection, optional kinetic FX (`--fx`), 3D LUT grade, editable timeline export, alpha lower-third, `-14 LUFS` master render, and automatic QA in one go. |
| [scripts/analyze_reference.py](scripts/analyze_reference.py) | Measures any reference video's cuts, pacing, BPM, loudness, and recommended beat-sync style. |
| [scripts/export_otio.py](scripts/export_otio.py) | Exports editable `.otio`, `.fcpxml`, and `.edl` timelines for DaVinci Resolve, Premiere Pro, and Final Cut Pro. |
| [scripts/rough_cut_paper_edit.py](scripts/rough_cut_paper_edit.py) | Removes dead air and retakes from long talking-head footage and outputs a readable cut list + EDL. |
| [scripts/render_motion_alpha.py](scripts/render_motion_alpha.py) | Renders HTML/CSS/SVG motion graphics frame-by-frame to transparent ProRes 4444 `.mov` or `.mp4`. |
| [scripts/build_lut.py](scripts/build_lut.py) | Generates verified `.cube` 3D color grading LUTs (`kodak2383_warm`, `dark_minimal_ui`, `vox_editorial`, `log_to_rec709_clean`). |
| [scripts/audit_master.py](scripts/audit_master.py) | Checks finished renders for clipping, loudness, frame rate lock, black frames, and safe zones. |
| [scripts/mix_listen_qa.py](scripts/mix_listen_qa.py) | Listens back to the final mix with Whisper to catch music drowning out speech or audio clipping. |
| [scripts/compare_reference.py](scripts/compare_reference.py) | Generates a side-by-side contact sheet comparing your edit to a reference and checks originality. |
| [scripts/asset_library.py](scripts/asset_library.py) | Tracks your saved Style Cards and 115 real sounds so consecutive edits never reuse the same music track. |

</details>

<details>
<summary><strong>All 32 Editing Skills (skills/)</strong></summary>

### Setup & Reference Analysis
- [video-edit-lab-onboarding](skills/video-edit-lab-onboarding/SKILL.md) - First-run setup and project router.
- [Style-Matching Recut Analyzer](skills/style-matching-recut-analyzer/SKILL.md) - Extract a creator's pacing, BPM, captions, and palette to recut your own clips.
- [motion-video-analysis](skills/motion-video-analysis/SKILL.md) - Shot-by-shot reference breakdown and technique extraction.

### Hooks, Pacing & Retention
- [First-3-Second Viral Hook Architect](skills/first-3-second-viral-hook-architect/SKILL.md) - Frame-1 proof, clear headlines, and instant audio pickups.
- [Talking-Head Retention Overlays](skills/talking-head-retention-overlays/SKILL.md) - Clean creator captions, editorial lower-thirds, and visual resets.
- [Speech J-Cut & Silence-Trim Pacing](skills/speech-j-cut-and-silence-trim-pacing/SKILL.md) - Dead-air removal, ~100 ms J-cuts, and eye-line punch-ins.
- [Before-and-After Proof Cuts](skills/before-and-after-proof-cuts/SKILL.md) - Fast raw-vs-edited visual transformation cuts.
- [Long-Form YouTube Retention Architecture](skills/long-form-youtube-retention-architecture/SKILL.md) - Open loops, re-hooks, and chapter pacing for 8 to 30 min videos.
- [Emotional Pacing & Comedic Timing](skills/emotional-pacing-and-comedic-timing/SKILL.md) - Strategic silence, reaction L-cuts, and music drop-outs.
- [Seamless Loop & End-Card Retention Engineering](skills/seamless-loop-and-end-card-retention-engineering/SKILL.md) - Seamless visual and audio loops for short-form retention.

### Rhythm, Transitions, 3D Motion & Typography
- [Adaptive Audio-Visual Rhythm & Beat-Sync Director](skills/adaptive-audio-visual-rhythm-and-beat-sync-director/SKILL.md) - Pick the right cut-sync law for each music type.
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
- [AI-Hybrid Footage Integration (Zero AI Slop)](skills/ai-hybrid-footage-integration-zero-ai-slop/SKILL.md) - Match grain, black levels, and cadence when mixing AI cutaways with real footage.

### Pro Post-Production, Storyboards & QA
- [NLE Timeline Interchange (OTIO, FCPXML, Resolve & Premiere)](skills/nle-timeline-interchange-otio-fcpxml-resolve-premiere/SKILL.md) - Non-destructive multi-track timeline export and live NLE control.
- [Transcript Rough-Cut & Semantic B-Roll Assembly](skills/transcript-rough-cut-semantic-b-roll-assembly/SKILL.md) - Turn 15 to 120+ minutes of raw footage into a clean paper edit.
- [AI Rotoscoping, Depth & Point-Tracking VFX](skills/ai-rotoscoping-depth-point-tracking-vfx/SKILL.md) - Clean subject mattes, Z-depth layers, and camera-locked callouts.
- [Dialogue Post-Audio & Stem Restoration](skills/dialogue-post-audio-stem-restoration/SKILL.md) - Neural voice cleanup, de-reverb, and broadcast leveling.
- [motion-storyboard-from-brief](skills/motion-storyboard-from-brief/SKILL.md) - Turn any brief into a storyboard and shot list.
- [Visual Storyboard Pre-Render QA Gate](skills/visual-storyboard-pre-render-qa-gate/SKILL.md) - Catch framing, typography, and AI-slop issues before final delivery.

</details>

<details>
<summary><strong>115-Sound Real Audio Catalog, Standards &amp; Folder Layout</strong></summary>

- **Real Sound Library:** 115 human-recorded, license-safe sounds across 8 families (music beds, UI clicks, paper foley, organic whooshes, impacts/sub-drops, film textures, ambiences, and lifestyle foley). Full index: [docs/sound_library_catalog.md](docs/sound_library_catalog.md).
- **Default Master Standards:** `24.0 fps` or `60.0 fps` CFR, `-14.0 LUFS` integrated loudness, `<= -1.5 dBTP` true peak (zero clipping), `~100 ms` J-cuts for speech, `+-25 ms` beat-sync tolerance, and zero neon AI HUDs.

```
video-edit-lab/
├── README.md
├── install.sh                 (1-line installer for Claude Code, Cursor & Codex)
├── LICENSE
├── docs/
│   └── sound_library_catalog.md
├── examples/
│   ├── vel_teaser_9s_contact_sheet.jpg
│   ├── tech_hype_15_contact_sheet.jpg
│   ├── kinetic_fx_contact_sheet.jpg
│   └── recreate_style_contact_sheet.jpg
├── styles/
│   ├── README.md
│   └── <style-id>/            (10 verified Style Cards: style.json + style.md)
├── scripts/
│   ├── README.md
│   ├── requirements.txt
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
