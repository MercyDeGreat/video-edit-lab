# Video Edit Lab styles

Pick a style for the job. Each folder pairs a production guide with a JSON card.

## Available Style Cards

| Style ID | Name | Format | FPS | Target LUFS | LUT Preset | Best For |
|---|---|---|---|---|---|---|
| [`field-test`](field-test/style.md) | **Field Test** | 16:9 / 9:16 | 24 | -14.0 | `none` | Comparisons and screen demonstrations |
| [`room-tone`](room-tone/style.md) | **Room Tone** | 16:9 / 9:16 | 24 | -14.0 | `none` | Portraits and quiet observation |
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

## Using a card

Pass a style ID to `run_pipeline.py --style`. The renderer reads aspect, frame rate, LUT, loudness and optional effect mode from `pipeline_flags`. Some cards describe other formats and techniques for an editor to apply manually. The CLI renders 16:9 or 9:16.

Field Test and Room Tone include a pace for each story role, an effect policy and a title treatment. A specified source length overrides timing preferences. Use [local preferences](../scripts/README.md#local-preferences) to keep changes between projects without rewriting these cards.
