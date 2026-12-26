---
name: video-edit-lab
description: Studio-grade video editing router with 32 specialized editing craft skills, 10 verified Style Cards (styles/), 13 runnable Python CLI tools (scripts/), and a 115-sound real foley catalog. Use for any video edit, recut, reference analysis, beat-sync montage, software launch film, talking-head polish, podcast clip, color grade, sound mix, or NLE timeline export.
---

# Video Edit Lab (Unified Skill Router)

Paths in this router are relative to the Video Edit Lab root folder (the repository root, or the `video-edit-lab` folder created by `install.sh`), which contains `skills/`, `styles/`, and `scripts/` side by side. This router lives at `skills/video-edit-lab/SKILL.md`.

Video Edit Lab turns raw clips, screen captures, podcasts, or briefs into clean, human-quality edits with zero AI slop. Works with **Claude Code, Cursor, Codex, Grok Bot**, and any NLE (**DaVinci Resolve, Premiere Pro, Final Cut Pro, CapCut, After Effects**).

## 60-Second Workflow

1. **Check your setup once** with `python3 scripts/doctor.py` (confirms `ffmpeg`, `ffprobe`, and the Python packages are installed, with one-line install hints).
2. **Identify the format & pick a Style Card** from `styles/` (or extract a new one from a reference video with `scripts/analyze_reference.py` + `skills/style-matching-recut-analyzer/SKILL.md`).
3. **Load 1 to 3 matching craft skills** from `skills/` using the routing table below.
4. **Plan & QA the storyboard first** using `skills/visual-storyboard-pre-render-qa-gate/SKILL.md` before committing render time.
5. **Execute & export** with `scripts/run_pipeline.py` (or individual tools in `scripts/`) to produce a mastered `-14 LUFS` MP4 plus editable `.otio`, `.fcpxml`, and `.edl` timelines.
6. **Verify before delivery** with `scripts/audit_master.py` (8-gate audio/video QC), `scripts/mix_listen_qa.py` (Whisper listen check), and `scripts/compare_reference.py` (originality check).

---

## Core Zero-AI-Slop Standards

- **Zero generic AI overlays:** No neon cyan/green pill badges, fake radar HUDs, or floating/pulsing idle loops on landed titles or UI cards.
- **Real typography:** Use distinctive editorial/studio fonts matched to the format (see `styles/`); avoid default `Inter`, `Geist`, or `Instrument Serif` on hero titles unless matching a real product UI.
- **Index-based beat math:** Calculate beat timestamps from beat index (`t = t0 + i * 60 / BPM`) so timelines never drift across 32+ bars; start camera/text moves 40 to 190 ms pre-hit so they land cleanly on the transient.
- **Real audio & dynamics:** Draw from the 115-sound real foley catalog (`docs/sound_library_catalog.md`), never reuse a music track across consecutive edits (`scripts/asset_library.py`), align SFX on their first strong transient, rotate 2 to 3 takes on repeated clicks, and master to `-14.0 LUFS` with `<= -1.5 dBTP` and real dynamic range (`LRA >= 4.4 LU`).
- **Safe zones & legibility:** Keep 9:16 captions inside 66 to 70% frame height (`Y 1265 to 1345 px`), group words by vocal energy, break on pauses `>= 150 ms`, hard-kill exiting caption groups, and verify legibility at 360 px phone width.
- **Editable handoff:** Always offer non-destructive `.otio`, `.fcpxml`, or `.edl` timelines alongside the master MP4 and preserve manual user tweaks on later passes.

---

## Intent -> Skill + Style Card + Script Routing Table

| User Intent | Primary Skills (`skills/`) | Style Card (`styles/`) | CLI Tools (`scripts/`) |
|---|---|---|---|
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

## Complete Inventory

- **32 Craft Skills:** `skills/<skill-slug>/SKILL.md`
- **10 Verified Style Cards:** `styles/<style-id>/style.json` and `styles/<style-id>/style.md` (index: `styles/README.md`)
- **13 Runnable Python Tools:** `scripts/doctor.py`, `scripts/recreate_style.py`, `kinetic_fx.py`, `run_pipeline.py`, `analyze_reference.py`, `export_otio.py`, `rough_cut_paper_edit.py`, `render_motion_alpha.py`, `build_lut.py`, `audit_master.py`, `mix_listen_qa.py`, `compare_reference.py`, `asset_library.py`
- **115-Sound Real Audio Catalog:** `docs/sound_library_catalog.md`
