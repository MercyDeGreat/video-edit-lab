---
name: 3D UI Camera Choreography & Motion Physics
description: Use when animating software interfaces, web apps, dashboards, or mobile products in Remotion, Playwright/Chromium, or CapCut/After Effects, upgrading flat 2D screen captures into studio-grade Linear/Figma/Stripe 3D launch cinematography with spring physics and camera-registered cursors.
---

# 3D UI Camera Choreography & Motion Physics

Upgrade flat 2D screen captures into studio-grade launch cinematography (Linear, Figma, Notion, Stripe, Raycast aesthetic) with real 3D perspective, physical spring motion, and camera-registered interactions.

## Core Laws
1. **24 fps Cinema Cadence Default:** Render studio UI launch films at `24.0 fps` unless a platform explicitly requires 30/60 fps.
2. **Resolution-Invariant `LogicalStage`:** Author every UI scene on a fixed logical coordinate space (`1920x1080` landscape or `1080x1920` vertical) so camera targets, zoom scales, and cursor coordinates stay pixel-locked across export sizes.
3. **3D Perspective Camera Rig (Never Flat Centered Screenshots):**
   - Place real 2x high-DPI product captures (Playwright/Chromium live captures or real screen recordings, never hand-drawn PIL/SVG fake UI rectangles) inside a 3D perspective stage: `perspective: 1200px; transform: rotateX(18deg) rotateY(-14deg) rotateZ(8deg)`.
   - Ease into hero reading focus (`rotateX(4deg) rotateY(-3deg) rotateZ(0deg)`) using physical spring interpolation (`damping: 15, mass: 0.7`) rather than linear easing.
   - Add a subtle diagonal specular rim-light sweep and soft radial edge vignette over a deep `#08090A` / `#0A0A0B` studio void.
4. **Camera-Registered Animated Cursor & Live DOM State Change:**
   - Render an oversized, razor-sharp macOS pointer (`28-34 px`) *inside* the same `CameraLayer` as the UI so pointer clicks stay locked to buttons during zooms and pans.
   - Animate click compression (`scale(1 - press * 0.12)` over `120 ms`), trigger an actual DOM/state change on click, and pair with a crisp tactile click SFX (`-18 dBFS`).
5. **180-Degree Film-Shutter Stratified Motion Blur (`>= 6` Samples):**
   - Never use 2-4 frame-blend ghosts. On fast camera zooms, glides, or whip transitions, use `6-16` stratified sub-frame samples at `shutter = 0.5` (180-degree shutter).
   - Add `2-4 px` subtle organic handheld drift so no frame ever sits dead-still.
6. **Role-Based Easing & Landed States:**
   - Ease by role: arrivals (cards, panels, titles) land on a long-tailed ease-out (`expo.out` / `power4.out` feel); camera moves and colour floods ease in and out (`power2.inOut` feel); zoom-throughs and exits accelerate (`power3.in` feel). Using one identical ease on everything is the flat default that makes a film feel generated.
   - Exits accelerate and run **40 to 50% shorter** than their entrances. Start the next element when the previous one is **30 to 50% complete**, so motion flows without everything moving at once.
   - **Landed UI and titles stay dead still:** once a card, panel, or title settles, hold it still and let the product UI, the cursor, or the camera carry the motion. No floating, bobbing, breathing, or pulsing idle loops, no bounce on UI, and no identical entrance repeated on every scene. The subtle `2-4 px` camera drift above is a lens texture, not an idle loop on landed elements.
   - **Move-scaled motion blur:** on top of the stratified shutter blur, scale the smear to speed, peaking on the fastest frame: `6 to 12 px` on UI elements and text, `15 to 20 px` on full-frame camera moves, horizontal-only on horizontal moves.
7. **Motivated Transitions (Caused by Something on Screen):**
   - **Zoom through a clicked button:** the camera tracks to the button with blur, the click rebounds, then the button scales up past the frame on a strong ease-in and its fill becomes the next scene.
   - **UI morph:** one container (icon card, pill, prompt box) widens or grows into the next layout, with a short horizontal blur that clears as it settles.
   - **Directional whip:** a `0.13-0.3 s` horizontal or vertical smear; the arriving element lands blurred and sharpens in about `0.13 s`, matching direction on both sides.
   - **Iris from a click point:** a circular reveal opens from the exact point the cursor clicked onto the next screen or world.
   - **3-frame dip cut:** darken the outgoing frame by about `40%` for `3 frames` before a hard cut, so the cut reads as intentional.
   - Use 3 to 5 transition kinds per film, each caused by an on-screen action; keep unmotivated hard cuts to a minority of scene seams.
8. **Editorial Alternation ("Launch Film, Not Keynote"):**
   - Alternate `1.5-2.5 s` full-bleed typographic beat cards (pure `#08090A` or warm `#F3F0EA` / `#FFFFFF` with `Instrument Serif` or clean geometric sans, 3-6 words max) with `3-5 s` tilted 3D UI glide shots.

## Anti-AI-Slop Guardrails
- Zero neon cyan/green status pills, zero fake telemetry/metric cards, zero dark rounded caption boxes, and zero coded mock dashboards pretending to be real apps.
- Always inspect a multi-frame visual contact sheet before final render.
- No floating, bobbing, or pulsing idle loops on landed cards, panels, or titles, and no repeated identical entrances.
- Every scene-to-scene transition should be caused by something on screen (a click, a moving object, a camera move), not a default crossfade.