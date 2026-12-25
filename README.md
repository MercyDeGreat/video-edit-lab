# Video Edit Lab

**28 tool-agnostic professional video editing skills for studio-grade launch films, viral TikTok/Reels, YouTube essays, and X edits.**

Created by [@MercyDeGreat](https://github.com/MercyDeGreat) (MercyDeGreat).

Video Edit Lab is a library of real-creator editing skills for AI coding and agent assistants, continuously reverse-engineered from top human edits (Apple, Linear, Figma, Notion, Stripe, Vox, and viral velocity editors) with **zero AI-slop overlays**. Each skill is a self-contained playbook: when to use it, the technique families behind it, exact timing and level targets, step-by-step recipes, common mistakes, and a pre-flight checklist.

The skills teach **craft, not one app's buttons**. 24 fps cinema cadence, 3D UI camera physics, beat-sync timing, J-cuts, 4-stem cinema sound, planar-RGB Kodak Vision3 halation, safe zones, and retention structure apply in any editor.

---

## v3 Showcase (Flagship Film + 8 Major Skill Before-and-Afters)

Every showcase video below is rendered at **24.0 fps**, mastered to **`-14.0 LUFS ± 0.6 LU`** and **`<= -1.5 dBTP`** (zero clipping), and visually verified via contact sheets—using 100% real licensed footage, real 2× product UI captures, and zero neon pills or fake HUDs.

### Flagship Showcase Film — *"CRAFT IN MOTION"* (`36.0 s @ 24.0 fps`)
- **16:9 Cinema Master (`1920×1080`):** [showcase/craft_in_motion_16x9.mp4](showcase/craft_in_motion_16x9.mp4) (`-14.2 LUFS`, `LRA 7.6 LU`, `-1.5 dBTP`)
- **9:16 Native Vertical Master (`1080×1920`):** [showcase/craft_in_motion_9x16.mp4](showcase/craft_in_motion_9x16.mp4) (`-14.2 LUFS`, `LRA 7.6 LU`, `-1.5 dBTP`)
- **24-Frame Visual QA Contact Sheet:** [showcase/flagship_qa_contact_sheet.jpg](showcase/flagship_qa_contact_sheet.jpg)

![Flagship Showcase Contact Sheet](showcase/flagship_qa_contact_sheet.jpg)

### 8 Major Skill Pillars — v3 Before-and-After Proofs (`1920×1080 @ 24.0 fps`)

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

All 28 skills work with:

- **CapCut** (desktop and mobile)
- **Adobe Premiere Pro**
- **DaVinci Resolve**
- **Adobe After Effects**
- **Final Cut Pro**
- **Direct code workflows** with `ffmpeg`, Python, **Playwright/Chromium**, and **Remotion**, where an assistant can cut and render the video file itself

Recipes name the technique and its numbers (frames, milliseconds, spring physics, LUFS, crop math). Translate them to the equivalent control in whichever editor you use.

## The 28 skills

### Setup

| # | Skill | What it covers |
|---|---|---|
| 00 | [video-edit-lab-onboarding](skills/video-edit-lab-onboarding/SKILL.md) | Set up Video Edit Lab on the first conversation and route projects into the 28-skill editing suite. |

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
| 13 | [Cinematic Color Grading & Film Emulation](skills/cinematic-color-grading-and-film-emulation/SKILL.md) | Multi-camera exposure/WB matching, skin-tone protection, lifted matte film toe, highlight roll-off, and Kodak Vision3 emulation. |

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
├── showcase/
│   ├── craft_in_motion_16x9.mp4
│   ├── craft_in_motion_9x16.mp4
│   ├── 01_3d-ui-camera-choreography-promo.mp4 … 08_talking-head-jcut-clean-captions.mp4
│   ├── flagship_qa_contact_sheet.jpg
│   └── qa_major_v3_sheet.jpg
└── skills/
    └── <skill-slug>/
        └── SKILL.md
```

## License

[MIT](LICENSE) © 2026 MercyDeGreat
