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
6. **Editorial Alternation ("Launch Film, Not Keynote"):**
   - Alternate `1.5-2.5 s` full-bleed typographic beat cards (pure `#08090A` or warm `#F3F0EA` / `#FFFFFF` with `Instrument Serif` or clean geometric sans, 3-6 words max) with `3-5 s` tilted 3D UI glide shots.

## Anti-AI-Slop Guardrails
- Zero neon cyan/green status pills, zero fake telemetry/metric cards, zero dark rounded caption boxes, and zero coded mock dashboards pretending to be real apps.
- Always inspect a multi-frame visual contact sheet before final render.