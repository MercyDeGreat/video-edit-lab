# Video Edit Lab Style Cards (`styles/`)

10 ready-to-use, verified editing Style Cards grounded in real human studio craft. Every preset separates **Measured Targets** (ASL, BPM, LUFS, LRA, beat lock) from **How It Is Achieved** (exact pacing, typography, caption safe zones, motion physics, and real foley recipes), with zero generic AI slop.

## Available Style Cards

| Style ID | Name | Format | FPS | Target LUFS | LUT Preset | Best For |
|---|---|---|---|---|---|---|
| [`tech-hype-montage`](tech-hype-montage/style.md) | **Tech Hype Montage** | 16:9 / 9:16 | 24 | -14.9 | `dark_minimal_ui` | Music-Driven Montage |
| [`center-locked-icon-teaser`](center-locked-icon-teaser/style.md) | **Center-Locked Icon Teaser** | 16:9 / 9:16 / 1:1 | 60 | -15.0 | `dark_minimal_ui` | Brand Launch Teaser |
| [`dark-cinema-product-launch`](dark-cinema-product-launch/style.md) | **Dark Cinema Product Launch** | 16:9 | 60 | -14.0 | `dark_minimal_ui` | SaaS & Software Launch Film |
| [`editorial-talking-head`](editorial-talking-head/style.md) | **Editorial Talking-Head** | 16:9 / 9:16 | 24 | -14.0 | `log_to_rec709_clean` | YouTube Explainer & Tech Review |
| [`documentary-paper-collage`](documentary-paper-collage/style.md) | **Documentary Paper Collage** | 16:9 / 9:16 | 24 | -14.0 | `vox_editorial` | Editorial Documentary & Explainer |
| [`podcast-vertical-clip`](podcast-vertical-clip/style.md) | **Podcast Vertical Clip** | 9:16 | 30 | -14.0 | `log_to_rec709_clean` | 9:16 Podcast & Interview Clipping |
| [`velocity-speed-ramp-reel`](velocity-speed-ramp-reel/style.md) | **Velocity Speed-Ramp Reel** | 9:16 / 16:9 | 60 | -14.0 | `dark_minimal_ui` | Automotive, Sports & Action |
| [`35mm-film-lifestyle-diary`](35mm-film-lifestyle-diary/style.md) | **35mm Film Lifestyle Diary** | 16:9 / 9:16 | 24 | -14.5 | `kodak2383_warm` | Travel, Lifestyle & Visual Essay |
| [`direct-response-ugc-ad`](direct-response-ugc-ad/style.md) | **Direct-Response UGC Ad** | 9:16 | 30 | -14.0 | `none` | Performance Marketing & UGC |
| [`kinetic-type-beat-flip`](kinetic-type-beat-flip/style.md) | **Kinetic Type Beat-Flip** | 16:9 / 9:16 / 1:1 | 60 | -14.0 | `none` | Typography & Lyric Motion |

## How to Use Any Style Card

1. **In your AI assistant (Claude Code, Cursor, Codex, Grok Bot):**
   Name the Style Card in plain English:
   > *"Edit the clips in `./my_clips` using the `tech-hype-montage` style card and export an editable DaVinci Resolve timeline."*
2. **In code / automation:**
   Load `styles/<style-id>/style.json` directly to read its measured targets, color palette, caption spec, recommended skills, and `run_pipeline.py` flags.
3. **Evolve a Style Card from feedback:**
   When you give a note on a finished cut (for example, *"captions a bit too low"* or *"hold the ending longer"*), Video Edit Lab turns that note into a general reusable rule in the card's **Refinement Log** so every future edit in that style improves automatically.
