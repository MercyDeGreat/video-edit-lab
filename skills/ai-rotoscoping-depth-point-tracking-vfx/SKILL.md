---
name: AI Rotoscoping, Depth & Point-Tracking VFX
description: Named "AI Rotoscoping, Depth & Point-Tracking VFX". Use when creating clean subject masks, true Z-depth text-behind-subject reveals, camera-locked 3D callouts, screen replacements, or background swaps using SAM 2 segmentation, Depth Anything V2 depth maps, and CoTracker dense point tracking.
---

## When to use
Use this skill whenever an edit requires precision compositing that manual keyframes or cheap auto-cutouts ruin: foreground text-behind-subject, object-locked annotations on moving handheld footage, clean rotoscope transitions, selective atmospheric depth fog, or planar screen replacement.

## Tool Stack & When to Choose Each Model
1. **SAM 2 (Segment Anything Model 2):** Use for frame-accurate binary/alpha foreground mattes of people, hands, products, vehicles, or moving props across entire shots (even through brief occlusions).
2. **Depth Anything V2:** Use when you need continuous relative Z-depth maps (16-bit grayscale) to slice a scene into foreground, midground, and background planes without hard binary mask seams, or to drive realistic lens blur / atmospheric haze.
3. **CoTracker (CoTracker3):** Use for dense multi-point 2D pixel tracking across handheld camera moves, pans, zooms, and temporary occlusions to anchor text callouts, arrows, highlights, or UI tags physically into the scene.
4. **Planar Tracking (Mocha / Resolve Planar Tracker / Homography):** Use for rigid flat surfaces (phone screens, laptops, billboards, paper sheets) requiring 4-corner perspective pinning with motion blur.

## Clean Matte & Compositing Craft Rules (Zero Cheap Cutout Look)
Bad rotoscoping screams amateur instantly. Enforce these 5 optical finishing rules on every matte:
1. **Alpha Edge Refinement:** Never composite a raw jagged binary mask. Apply a **0.5 to 1.5 px choke/erode** (depending on 1080p vs 4K) followed by a **1.0 to 2.5 px directional or Gaussian edge feather** matched to the camera's actual depth of field and shutter motion blur.
2. **Color Spill Suppression & Light Wrap:** When placing bright graphics or a new background behind a rotoscoped subject, sample the background color and apply a subtle **2 to 6 px light wrap** (soft additive/screen blend at 8% to 18% opacity) along the subject's outer edge so they sit physically inside the lighting environment.
3. **Motion Blur Parity:** Any tracked callout, screen replacement, or text behind a subject must match the plate's **180-degree shutter motion blur** (or match the plate's exact motion vector blur) during fast pans and whip movements.
4. **Temporal Stability (Anti-Flicker):** Run temporal smoothing (3-frame median or optical-flow-guided matte stabilization) on SAM 2 masks and Depth Anything V2 maps so hair edges and depth thresholds never boil or chatter frame-to-frame.
5. **Grain & Black-Level Match:** Apply the exact same sensor noise/film grain profile and lifted black floor to any inserted text, callout, or screen replacement so it never looks sharper or cleaner than the camera footage.

## Signature Production Recipes

### Recipe A: True Z-Depth Text-Behind-Subject (SAM 2 + Depth Anything V2)
1. Generate a SAM 2 alpha matte of the hero subject (plus a Depth Anything V2 map for subtle depth-of-field blur falloff).
2. Stack layers: **Layer 1 (Base Plate)** -> **Layer 2 (Typography / Graphic with matched motion blur + slight ambient shadow onto background)** -> **Layer 3 (Rotoscoped Hero Subject with 1.5 px feathered alpha + subtle light wrap)**.
3. Keep typography legible: at least 65% of key letterforms must remain unoccluded so the brain reads the word effortlessly in under 0.8 seconds.

### Recipe B: Camera-Locked Minimal Callout (CoTracker)
1. Place a 9 to 16 point CoTracker grid on the rigid part of the target object (never on specular reflections or motion-blurred edges).
2. Compute median translation + scale + rotation (rejecting outlier occluded points) and smooth with a light Savitzky-Golay filter (window 5 to 7 frames) to preserve real camera micro-shake while killing 1-pixel tracking jitter.
3. Anchor a clean, real-creator-style editorial label (clean grotesk or monospace type, thin hairline leader, zero neon AI-HUD slop) with a 6-frame ease-out reveal.

### Recipe C: Natural Screen Replacement (4-Corner Planar Track)
1. Track the device bezel corners (not the glossy screen interior).
2. Composite the 2x high-res UI recording via 4-corner perspective warp, then restore the original screen's real glass reflections by blending a luma-keyed highlight pass of the original plate back on top using **Screen** mode at 12% to 25% opacity.

## Pre-Flight Checklist
- [ ] Inspected the matte at 200% zoom across at least 3 high-motion frames (zero haloing, boiling, or missed limbs).
- [ ] Edge feathering and motion blur match the real lens softness of the plate.
- [ ] Inserted graphics/text match the plate's black floor, white point, and film grain.
- [ ] Tracked callouts stay locked during pans without swimming or 1-pixel jitter.
- [ ] Zero generic neon HUDs or synthetic sci-fi rings; typography matches real human editorial design.