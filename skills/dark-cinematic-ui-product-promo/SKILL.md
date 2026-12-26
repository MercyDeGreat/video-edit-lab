---
name: dark-cinematic-ui-product-promo
description: Named "Dark Cinematic UI Product Promo". Use when designing or editing 30–90s studio-grade UI product launch films and software promos (Apple, Linear, Stripe, Arc, Figma, Notion aesthetic) with real high-res 2x product captures, 3D perspective camera rigs, registered cursors, editorial typography, generous negative space, and beat-locked reveals.
---

# Dark Cinematic UI Product Promo

## When to use
Use when creating a 30–90 second launch film, software showcase, or app promo modeled on real studio product films (Apple, Linear, Stripe, Arc, Figma, Framer, Notion), using real high-resolution product captures, 3D perspective camera rigs, generous negative space, editorial typography, soft layered depth, and sound-led pacing.

## Technique Families
- Real-Product-As-Hero Framing (Apple / Linear / Notion)
- 3D Perspective Camera Rig & Registered Cursor Choreography (Linear / Figma)
- Editorial Single-Line Typography & Negative Space
- Sound-Led Product Launch Pacing

## Key Techniques
1. **Studio Visual Aesthetic & Anti-AI-Slop Ban:**
   - **Default Frame Rate:** Render studio UI launch films at **24.0 fps** (cinema cadence) unless a platform explicitly requires 30/60 fps.
   - Choose **one restrained canvas**: near-black (`#08090A` / `#0A0A0B`) for Linear/Apple-style dark films with soft directional falloff light, or warm off-white (`#F3F0EA` / `#FAFAFA`) for Notion/Figma/Stripe editorial films.
   - **Real product captures ONLY:** Always shoot or capture the actual product at `2x` device scale (`>= 1440x900`). Never draw fake coded dashboard rectangles, background grids, glowing green/cyan/purple neon pills, sci-fi corner brackets, scan lines, or fake monospace telemetry/stat cards (`26 SKILLS · 112 BPM · -14 LUFS`, `SYNC OK`, `RETENTION 87%`). Depth comes from 3D perspective, lighting, blur, and soft layered shadow, never coloured glow.
2. **3D Perspective Camera Rig & Live UI Choreography (Linear / Figma / Notion Standard):**
   - **No Flat 2D Centered Screenshots:** Place real 2x high-DPI UI captures inside a CSS/WebGL/Remotion 3D perspective stage: `perspective: 1200px; transform: rotateX(18deg) rotateY(-14deg) rotateZ(8deg)`, easing into hero focus (`rotateX(4deg) rotateY(-3deg) rotateZ(0deg)`) with spring physics (`damping: 15, mass: 0.7`) and subtle `2–4 px` organic drift so no frame sits dead-still.
   - **Camera-Registered Cursor & Live State Motion:** Render an oversized crisp macOS pointer (`28–34 px`) *inside* the same `CameraLayer` as the UI so clicks stay pixel-locked during zooms, with `scale(1 - press * 0.12)` over `120 ms`, a real DOM/state transition on click, and a crisp tactile click SFX (`-18 dBFS`).
   - **Specular Rim Light & Edge Vignette:** Add a soft diagonal specular sweep across dark UI glass and a subtle radial edge vignette so the UI floats in depth.
3. **Typography & Whitespace ("Launch Film, Not Keynote"):**
   - Use **one font family per film**: crisp grotesk (`Inter`, `Geist`, `Manrope`) for Linear/Notion/Apple tone, or editorial serif (`Instrument Serif` with italic emphasis on a key word) for Arc/Figma tone.
   - Alternate `1.5–2.5 s` full-bleed typographic beat cards (`#08090A` or `#F3F0EA` / `#FFFFFF`, 2–6 words max, tight tracking `-1` to `-2 px`, `>= 8%` margin) with `3–5 s` tilted 3D UI glide shots.
   - Use at most **one accent color** drawn from the product itself, never artificial emerald/red neon badges unless the real product UI contains them.
   - **Role-Based Easing & Dead-Still Landings:** arrivals (titles, cards, UI panels) land on a long-tailed ease-out; camera moves ease in and out; exits and zoom-throughs accelerate and run `40 to 50%` shorter than their entrances. Start the next element when the previous is `30 to 50%` complete. Once a title or card lands, hold it **dead still** until it exits: ban floating, bobbing, breathing, or pulsing idle loops, titles that keep drifting after landing, and the same entrance repeated on every scene (the subtle `2–4 px` camera drift is a lens texture, not an idle loop on landed elements). Vary entrances across the film.
   - **Move-Scaled Motion Blur:** scale blur to speed, peaking on the fastest frame: `6 to 12 px` on text and UI elements, `15 to 20 px` on full-frame camera moves, horizontal-only on horizontal moves.
   - **Motivated Transitions:** let transitions be caused by something on screen: a **zoom through a clicked button** (camera tracks in, the button scales past the frame, its fill becomes the next scene), an **iris opening from the click point**, a UI morph, a directional whip, or a **3-frame dip cut** (darken the outgoing frame about `40%` for `3 frames` before a hard cut). Avoid default crossfades between worlds.
4. **Pacing & Shot Architecture:**
   - Target **1.2–2.8 s average shot length** across a 45–60 s launch film: open on a sparse, quiet visual or single-word editorial hook (`0–5 s`), reveal real product workflows through spring settles and `18–30 frame` ease-in-out UI zooms (with `>= 6`-sample 180° shutter motion blur on fast moves), hit the hero reveal on the musical drop, and close on a clean wordmark/URL end card.
5. **Audio & Sound Design:**
   - **Sparse intro -> drop:** Open on subtle real UI taps or minimal pulse; dip audio `15–20 dB` (`150–350 ms` silence notch) right before the hero reveal, start the visual `~100 ms` early, then land the full rhythmic bed (`95–120 BPM`) on the downbeat.
   - Preserve **`6.0–10.8 LU` Loudness Range** while mastering to **`-14 LUFS`**, true peak `<= -1.5 dBTP`. Never hard-cut music to silence at the logo; fade smoothly over the final `0.5–1.5 s`.

## Retention Rules
- Always show real high-resolution product screens large enough to read on a phone (`85–90%` width on 9:16), never bury real UI inside decorative borders or fake cards.
- Match light UI on light canvas and dark UI on dark canvas so the window separates subtly via soft shadow and rim light rather than harsh contrast boxes.
- Landed titles and cards hold dead still; motion belongs to the product UI, the cursor, or the camera.

## Output Format
Deliver:
1. **Storyboard & Beat Map:** shot number, timecode, duration, real UI capture state, 3D tilt/cursor coordinates, exact 2–6 word editorial headline, motion easing, canvas/palette, and audio/kick/whoosh sync.
2. **Sound Cue Sheet + CapCut / Remotion / Motion Recipe:** foley/UI-click timestamps, music drop point, exact installed font family (`Inter` / `Geist` / `Instrument Serif`), 3D rig parameters, soft shadow values, and real-capture zoom coordinates.
3. **Pre-Flight Checklist:** 24 fps cinema cadence (or platform fps), zero neon pills/grids/fake stat cards/telemetry HUDs, real `2x` product capture in 3D perspective, `>= 8%` whitespace margins, role-based easing with dead-still landed titles and motivated transitions, continuous music under end card, and `-14 LUFS` / `<= -1.5 dBTP` mix check.