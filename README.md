# Video Edit Lab

**32 tool-agnostic professional video editing skills + 10 executable Python CLI tools + a 115-sound real recorded audio catalog for studio-grade launch films, viral TikTok/Reels, YouTube essays, and X edits.**

Created by [@MercyDeGreat](https://github.com/MercyDeGreat) (MercyDeGreat).

Video Edit Lab is a library of real-creator editing skills for AI coding and agent assistants, continuously reverse-engineered from top human edits (Apple, Linear, Figma, Notion, Stripe, Vox, and viral velocity editors) with **zero AI-slop overlays**. Each skill is a self-contained playbook: when to use it, the technique families behind it, exact timing and level targets, step-by-step recipes, common mistakes, and a pre-flight checklist.

The skills teach **craft, not one app's buttons**. 24 fps cinema cadence, 3D UI camera physics, beat-sync timing, J-cuts, 4-stem cinema sound, planar-RGB Kodak Vision3 halation, safe zones, and retention structure apply in any editor.

---

## v3 Showcase (Flagship Film + 8 Major Skill Before-and-Afters)

Every showcase video below is rendered at **24.0 fps**, mastered to **`-14.0 LUFS ± 0.6 LU`** and **`<= -1.5 dBTP`** (zero clipping), and visually verified via contact sheets, using 100% real licensed footage, real 2× product UI captures, and zero neon pills or fake HUDs.

### Flagship Showcase Film, *"CRAFT IN MOTION"* (`36.0 s @ 24.0 fps`)
- **16:9 Cinema Master (`1920×1080`):** [showcase/craft_in_motion_16x9.mp4](showcase/craft_in_motion_16x9.mp4) (`-14.2 LUFS`, `LRA 7.6 LU`, `-1.5 dBTP`)
- **9:16 Native Vertical Master (`1080×1920`):** [showcase/craft_in_motion_9x16.mp4](showcase/craft_in_motion_9x16.mp4) (`-14.2 LUFS`, `LRA 7.6 LU`, `-1.5 dBTP`)
- **24-Frame Visual QA Contact Sheet:** [showcase/flagship_qa_contact_sheet.jpg](showcase/flagship_qa_contact_sheet.jpg)

![Flagship Showcase Contact Sheet](showcase/flagship_qa_contact_sheet.jpg)

### 8 Major Skill Pillars, v3 Before-and-After Proofs (`1920×1080 @ 24.0 fps`)

| # | Skill Pillar | Before → After Proof Video | Mastered Loudness |
|---|---|---|---|
| 01 | **3D UI Camera Choreography & Dark Cinematic Product Promo** | [01_3d-ui-camera-choreography-promo.mp4](showcase/01_3d-ui-camera-choreography-promo.mp4) | `-13.9 LUFS` / `-1.8 dBTP` |
| 02 | **Documentary Collage, Map & Data Animation (Vox 10 fps Paper)** | [02_vox-documentary-collage-animation.mp4](showcase/02_vox-documentary-collage-animation.mp4) | `-13.6 LUFS` / `-1.9 dBTP` |
| 03 | **Beat-Sync Velocity, Speed Ramps & Hit-Frames** | [03_beat-sync-velocity-hit-frames.mp4](showcase/03_beat-sync-velocity-hit-frames.mp4) | `-13.9 LUFS` / `-2.0 dBTP` |
| 04 | **Seamless Masking & Match-on-Action Whip-Pans** | [04_seamless-masking-whip-pan-match.mp4](showcase/04_seamless-masking-whip-pan-match.mp4) | `-13.8 LUFS` / `-1.5 dBTP` |
| 05 | **Kinetic Typography, Apple Beat Flips & Foreground Depth** | [05_kinetic-type-depth-masking.mp4](showcase/05_kinetic-type-depth-masking.mp4) | `-14.2 LUFS` / `-2.4 dBTP` |
| 06 | **Film Halation, Color Grading & Tactile Texture Finishing** | [06_kodak-halation-color-finishing.mp4](showcase/06_kodak-halation-color-finishing.mp4) | `-13.6 LUFS` / `-2.1 dBTP` |
| 07 | **Cinematic 4-Stem Sound Design & Foley Mixing** | [07_cinematic-4stem-sound-design.mp4](showcase/07_cinematic-4stem-sound-design.mp4) | `-14.2 LUFS` / `-2.7 dBTP` |
| 08 | **Talking-Head Retention, J-Cuts & Clean Creator Captions** | [08_talking-head-jcut-clean-captions.mp4](showcase/08_talking-head-jcut-clean-captions.mp4) | `-13.8 LUFS` / `-1.9 dBTP` |

- **8-Row Before vs. After Visual QA Contact Sheet:** [showcase/qa_major_v3_sheet.jpg](showcase/qa_major_v3_sheet.jpg)

![8 Major Skills Before-and-After QA Sheet](showcase/qa_major_v3_sheet.jpg)

---

## Tool-agnostic by design

All 32 skills work with:

- **CapCut** (desktop and mobile)
- **Adobe Premiere Pro**
- **DaVinci Resolve**
- **Adobe After Effects**
- **Final Cut Pro**
- **Direct code workflows** with `ffmpeg`, Python, **Playwright/Chromium**, and **Remotion**, where an assistant can cut and render the video file itself

Recipes name the technique and its numbers (frames, milliseconds, spring physics, LUFS, crop math). Translate them to the equivalent control in whichever editor you use.

## Executable Python CLI Toolkit (`scripts/`, Upgraded in v5)

Video Edit Lab ships 9 deterministic, tested Python CLI scripts in [scripts/](scripts/README.md) so anyone cloning this repo gets both the editorial brain and runnable post-production code:

| Script | What it does |
|---|---|
| [scripts/run_pipeline.py](scripts/run_pipeline.py) | **Flagship 1-command master orchestrator:** chains reference analysis, persistent anti-reuse music selection, 3D LUT generation, editable `.otio`/`.fcpxml`/`.edl` export, ProRes 4444 alpha lower-thirds, 2-pass `-14 LUFS` mastering, and automated multi-gate QA + reference diff into one run. |
| [scripts/analyze_reference.py](scripts/analyze_reference.py) | Probes metadata (CFR/VFR), detects shot cuts (PySceneDetect + FFmpeg fallback), extracts BPM/beats and beat-sync alignment (librosa), audits EBU R128 loudness, and recommends the exact beat-sync law (JSON + Markdown). |
| [scripts/export_otio.py](scripts/export_otio.py) | Compiles JSON edit plans into frame-accurate, 7-track editable NLE timelines (`.otio`, Final Cut/Resolve `.fcpxml` v1.10, CMX 3600 `.edl`) with color-coded editorial markers. |
| [scripts/rough_cut_paper_edit.py](scripts/rough_cut_paper_edit.py) | Ingests Whisper/WhisperX JSON transcripts or raw clips (FFmpeg `silencedetect`), collapses retakes (`[RETAKE_CUT]`), trims dead air with breath/J-cut padding, and outputs a Paper Edit Markdown, OTIO-ready cut-list JSON, and CMX 3600 `.edl`. |
| [scripts/audit_master.py](scripts/audit_master.py) | Automated Post-Render QC Gate: verifies `yuv420p`, CFR lock, Rec.709 tags, black/freeze frames, and EBU R128 loudness (`-14.0 LUFS`, `<= -1.5 dBTP`), generates a labeled 12-frame QA contact sheet, and returns PASS/WARN/FAIL. |
| [scripts/build_lut.py](scripts/build_lut.py) | Builds industry-standard `33x33x33` (`35,937` RGB triplets) `.cube` 3D LUTs (`kodak2383_warm`, `dark_minimal_ui`, `vox_editorial`, `log_to_rec709_clean`) and runs an automatic FFmpeg `lut3d` tetrahedral QA ramp check. |
| [scripts/render_motion_alpha.py](scripts/render_motion_alpha.py) | Deterministic virtual-clock HTML/CSS/SVG/JS motion graphics renderer (Playwright + FFmpeg) outputting true-alpha ProRes 4444 `.mov` or H.264 `.mp4` with zero dropped frames. |
| [scripts/mix_listen_qa.py](scripts/mix_listen_qa.py) | Final-mix speech intelligibility and broadcast loudness QA: EBU R128 audit, 300 to 3400 Hz speech-band vs rumble spectral balance, clipping/silence checks, and local Whisper listen-back WER/masking detection. |
| [scripts/compare_reference.py](scripts/compare_reference.py) | Side-by-side reference vs edit contact sheet JPEG, quantitative pacing/luma/loudness delta table, and NCC/dHash Originality Check. |
| [scripts/asset_library.py](scripts/asset_library.py) | Persistent cross-project JSON library for Style Cards and the 115-sound catalog with `--exclude-recent N` tracking to enforce zero single-track reuse. |

See [scripts/README.md](scripts/README.md) for copy-paste CLI commands and [scripts/requirements.txt](scripts/requirements.txt) for dependencies.

## 115-Sound Real Recorded Audio Catalog (`docs/`)

Zero single-track reuse and zero AI-generic synth slop. All 8 showcase videos are scored from our verified 115-sound catalog across 8 recorded families (music beds, UI/mechanical clicks, paper/collage foley, organic whooshes, impacts/sub-drops/risers, analog camera/film textures, location ambiences, and lifestyle foley). Full index: [docs/sound_library_catalog.md](docs/sound_library_catalog.md).

## The 32 skills

### Setup

| # | Skill | What it covers |
|---|---|---|
| 00 | [video-edit-lab-onboarding](skills/video-edit-lab-onboarding/SKILL.md) | Set up Video Edit Lab on the first conversation and route projects into the 32-skill editing suite. |

### Reference Analysis & Style Matching

| # | Skill | What it covers |
|---|---|---|
| 05 | [Style-Matching Recut Analyzer](skills/style-matching-recut-analyzer/SKILL.md) | Extract a creator's quantitative editing Style Card (scenes, avg shot length, BPM, captions, hex palette, LUFS) and recut original clips in that matching cadence. |
| 24 | [motion-video-analysis](skills/motion-video-analysis/SKILL.md) | Download, measure cuts and loudness, write shot-by-shot breakdowns, and add studied motion design / ad / launch film patterns to the technique library. |

### Hooks, Retention & Pacing

| # | Skill | What it covers |
|---|---|---|
| 07 | [First-3-Second Viral Hook Architect](skills/first-3-second-viral-hook-architect/SKILL.md) | Pair frame-1 visual proof, bold curiosity/outcome headlines, and instant audio pickups in the opening 0–3 seconds. |
| 01 | [Talking-Head Retention Overlays](skills/talking-head-retention-overlays/SKILL.md) | Real-creator soft-shadow captions (`Montserrat ExtraBold`, single-word accent, zero dark boxes), Vox-style `Instrument Serif` lower-thirds off the face, and retention visual resets. |
| 04 | [Speech J-Cut & Silence-Trim Pacing](skills/speech-j-cut-and-silence-trim-pacing/SKILL.md) | Remove dead air, apply ~100 ms J-cuts/L-cuts, mask jump cuts with `109%` eye-line-locked punch-ins, and master crisp broadcast voice audio. |
| 02 | [Before-and-After Proof Cuts](skills/before-and-after-proof-cuts/SKILL.md) | Build raw-vs-edited, workflow speed, or visual transformation comparisons to prove results fast and lift early retention. |
| 14 | [Long-Form YouTube Retention Architecture](skills/long-form-youtube-retention-architecture/SKILL.md) | Structure 8–30 minute YouTube videos with open loops, escalation ladders, mid-video re-hooks, editorial chapter resets, and cliff-free endings. |
| 15 | [Emotional Pacing & Comedic Timing](skills/emotional-pacing-and-comedic-timing/SKILL.md) | Use strategic silence, reaction L-cuts, music drop-outs, and micro-expression holds to land real emotion and comedic timing. |
| 23 | [Seamless Loop & End-Card Retention Engineering](skills/seamless-loop-and-end-card-retention-engineering/SKILL.md) | Engineer editorial end cards and visual/acoustic loop carries that push short-form average view duration past 100%. |

### Rhythm, Velocity, Transitions & Kinetic Typography

| # | Skill | What it covers |
|---|---|---|
| 09 | [Adaptive Audio-Visual Rhythm & Beat-Sync Director](skills/adaptive-audio-visual-rhythm-and-beat-sync-director/SKILL.md) | Select the exact cut-sync law, pacing curve, and motion rhythm by music type and verify beat-sync lift over chance. |
| 10 | [Beat-Sync Velocity & Speed Ramps](skills/beat-sync-velocity-and-speed-ramps/SKILL.md) | 8th-note beat-grid cuts, cubic U-curve speed ramps (`3.6× → 0.45× → 3.6×`) with optical-flow/sub-frame interpolation, and 2-frame impact hit-frames locked within `±25 ms`. |
| 11 | [Seamless Masking & Match Cuts](skills/seamless-masking-and-match-cuts/SKILL.md) | Motion-peak match-on-action cuts, 8-frame directional whip-pan shutter blurs (`>= 6` stratified samples), feathered diagonal mask wipes, and object portals. |
| 17 | [Kinetic Typography & Lyric Depth Editing](skills/kinetic-typography-and-lyric-depth-editing/SKILL.md) | Apple-style `#08090A` / `#FFFFFF` 1-word beat flips, spring-overshoot word staggers, and foreground depth-masked text-behind-subject reveals with 2.5D parallax. |

### 3D Motion Physics, Film Finishing, Sound & Color

| # | Skill | What it covers |
|---|---|---|
| 26 | **[3D UI Camera Choreography & Motion Physics](skills/3d-ui-camera-choreography-motion-physics/SKILL.md)** *(New in v3)* | Upgrade flat 2D screen captures into studio-grade Linear/Figma/Stripe launch films with CSS 3D perspective stages, physical spring interpolation (`damping: 15, mass: 0.7`), camera-registered cursors, live DOM state changes, and 180° shutter motion blur. |
| 27 | **[Film Halation & Tactile Texture Finishing](skills/film-halation-tactile-texture-finishing/SKILL.md)** *(New in v3)* | Zero-plugin FFmpeg finishing: planar-RGB highlight-only Kodak Vision3 250D warm red-orange halation, split luma/chroma film grain (`noise=c0s=5:c0f=t+u:c1s=2:c1f=t:c2s=2:c2f=t`), and 10 fps stop-motion paper textures. |
| 12 | [Cinematic Sound Design & Foley Mixing](skills/cinematic-sound-design-and-foley-mixing/SKILL.md) | 4-stem cinema mixes (voice, stereo-panned tactile foley, `150–350 ms` pre-drop silence notches + `60 Hz` sub-drops, midrange-carved music bed) mastered to `-14 LUFS`, `LRA 6–9 LU`, `<= -1.5 dBTP`. |
| 13 | **[Cinematic Color Grading & Film Emulation](skills/cinematic-color-grading-and-film-emulation/SKILL.md)** *(Upgraded in v4)* | Full camera LOG (S-Log3, C-Log3, Apple Log, V-Log, LogC4) to ACEScct / DaVinci Wide Gamut pipeline, Waveform IRE and 123-degree Vectorscope skin-tone protection, 33x33x33 `.cube` LUT QA, and Kodak Vision3 halation/grain. |

### Format-Specific Craft

| # | Skill | What it covers |
|---|---|---|
| 03 | [Screen-Recording & UI Zoom Choreography](skills/screen-recording-and-ui-zoom-choreography/SKILL.md) | Clean desktop/mobile screen-recording edits with dead-frame trims, ease-out focus zooms, and readable studio framing. |
| 06 | [Dark Cinematic UI Product Promo](skills/dark-cinematic-ui-product-promo/SKILL.md) | 30–90 s studio-grade dark UI product launch films (Apple, Linear, Figma, Stripe aesthetic) with real 2× high-DPI captures, 3D camera rigs, editorial typography, generous negative space, and beat-locked reveals. |
| 16 | [Documentary Collage, Map & Data Animation](skills/documentary-collage-map-and-data-animation/SKILL.md) | Tactile Vox/Johnny Harris `#F3F0EA` paper collages with overlapping white-bordered cutouts, bold geometric anchors, 10 fps paper jitter, highlighter sweeps, and animated maps. |
| 18 | [Cinematic B-Roll & Product Macro Storytelling](skills/cinematic-b-roll-and-product-macro-storytelling/SKILL.md) | 5-shot coverage (Wide → Medium → Overhead → Extreme Macro → Hero), one-axis motion continuity, and tactile foley. |
| 19 | [Multi-Format Vertical Reframing & Podcast Clipping](skills/multi-format-vertical-reframing-and-podcast-clipping/SKILL.md) | Native 9:16 active-speaker reframing, 50/50 seam-centered split layouts, and platform safe-zone compliance. |
| 20 | [Reaction, Split-Screen & Green-Screen Commentary](skills/reaction-split-screen-and-green-screen-commentary/SKILL.md) | Clean 60/40 commentary splits, `-20 dB` dual-audio ducking, freeze-frame zoom callouts, and green-screen cutouts. |
| 21 | [Direct-Response UGC & VSL Conversion Editing](skills/direct-response-ugc-and-vsl-conversion-editing/SKILL.md) | Proof-first hooks, rapid negation bursts, social proof pacing, and clean conversion CTAs. |
| 22 | [AI-Hybrid Footage Integration (Zero AI Slop)](skills/ai-hybrid-footage-integration-zero-ai-slop/SKILL.md) | Blend real camera footage with AI/CGI cutaways matched in grain, black floor, and motion cadence so zero AI slop survives. |

### Storyboards & Pre-Render QA

| # | Skill | What it covers |
|---|---|---|
| 25 | [motion-storyboard-from-brief](skills/motion-storyboard-from-brief/SKILL.md) | Turn any launch, ad, or motion brief into an original storyboard, shot list, and generation/code-motion blueprint. |
| 08 | [Visual Storyboard Pre-Render QA Gate](skills/visual-storyboard-pre-render-qa-gate/SKILL.md) | Visually inspect a multi-frame contact sheet before final delivery to catch AI-slop overlays, typography/contrast issues, framing drift, or color casts. |

### NLE Interchange, Rough Cuts, AI VFX & Dialogue Restoration *(New in v4)*

| # | Skill | What it covers |
|---|---|---|
| 28 | **[NLE Timeline Interchange (OTIO, FCPXML, Resolve & Premiere)](skills/nle-timeline-interchange-otio-fcpxml-resolve-premiere/SKILL.md)** | Compile edit plans into real, non-destructive editable `.otio`, `.fcpxml`, `.edl`, and live DaVinci Resolve / Premiere Pro MCP timelines with 7-track studio discipline and color-coded markers. |
| 29 | **[Transcript Rough-Cut & Semantic B-Roll Assembly](skills/transcript-rough-cut-semantic-b-roll-assembly/SKILL.md)** | Distill 15 to 120+ minutes of raw footage via WhisperX word timestamps, fuzzy retake collapse, PySceneDetect shot boundaries, SigLIP/CLIP semantic B-roll matching, and human-approved paper edits. |
| 30 | **[AI Rotoscoping, Depth & Point-Tracking VFX](skills/ai-rotoscoping-depth-point-tracking-vfx/SKILL.md)** | Studio compositing rules for SAM 2 alpha mattes, Depth Anything V2 Z-depth text-behind-subject, CoTracker camera-locked callouts, and 4-corner planar screen replacements with edge feathering, light wrap, and matched grain. |
| 31 | **[Dialogue Post-Audio & Stem Restoration](skills/dialogue-post-audio-stem-restoration/SKILL.md)** | Neural voice cleanup (Demucs, DeepFilterNet3, RNNoise), de-reverb, surgical EQ/de-essing, two-stage broadcast compression, room-tone patching, and multi-speaker loudness leveling before foley and music. |

## Core technical standards

| Standard | Target |
|---|---|
| Cinema cadence | `24.0 fps` default for launch films & narrative edits |
| Integrated loudness (social master) | `-14.0 LUFS ± 0.5 LU` |
| Loudness range (LRA) | `6.0–9.0 LU` (sculpted dynamic arc) |
| True peak | `<= -1.5 dBTP` (4× oversampled true-peak limiting, zero clipping) |
| Talking-head J-cuts | voice leads picture by ~`100 ms` |
| Beat-grid cuts & hit-frames | locked within `±25 ms` of beat transients |
| Anti-AI-slop rule | zero neon cyan/green pills, zero dark rounded caption boxes, zero fake telemetry HUDs |
| Pre-render QA | mandatory visual contact-sheet inspection before final delivery |

## Repository layout

```
video-edit-lab/
├── README.md
├── LICENSE
├── docs/
│   └── sound_library_catalog.md
├── scripts/
│   ├── README.md
│   ├── requirements.txt
│   ├── analyze_reference.py
│   ├── export_otio.py
│   ├── rough_cut_paper_edit.py
│   ├── audit_master.py
│   ├── build_lut.py
│   ├── render_motion_alpha.py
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
    └── <skill-slug>/   (32 skills)
        └── SKILL.md
```

## License

[MIT](LICENSE) © 2026 MercyDeGreat
