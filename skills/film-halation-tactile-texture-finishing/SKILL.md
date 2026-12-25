---
name: Film Halation & Tactile Texture Finishing
description: Use as the final visual finishing pass on any edited video, UI launch film, documentary collage, or hybrid montage to eliminate sterile digital flatness using zero-plugin planar-RGB Kodak Vision3 halation, split luma/chroma grain, subtle optical aberration, and 8–12 fps tactile paper texture.
---

# Film Halation & Tactile Texture Finishing

Final visual finishing pass to eliminate sterile digital/AI flatness and unify live footage, 3D UI renders, and editorial collages into one cohesive analog cinema world, using zero-plugin FFmpeg `lavfi` filtergraphs and handcrafted frame textures.

## Zero-Plugin FFmpeg Finishing Chains
1. **Planar-RGB Highlight-Only Kodak Vision3 250D Halation (No YUV Magenta Cast):**
   - Always run highlight halation in **planar RGB (`format=gbrp`)** rather than YUV `lumakey` + `screen` (which can introduce a pink/magenta cast on neutral whites and skin).
   ```
   format=gbrp,split=2[a][b];
   [a]curves=master='0/0.02 0.5/0.5 1/0.96'[base];
   [b]lutrgb=r='if(gt(val,205),(val-205)*4,0)':g='if(gt(val,205),(val-205)*2.2,0)':b='if(gt(val,205),(val-205)*1.1,0)',boxblur=10:1[halo];
   [base][halo]blend=all_mode=screen:all_opacity=0.28,format=yuv420p
   ```
   - Lifts pure digital black to a subtle matte film toe (`0/0.02`), rolls off harsh clipped highlights (`1/0.96`), and blooms warm red-orange halation strictly on highlights above `205/255` while preserving pure `#FFFFFF` cards and natural skin tones.
2. **Clean Digital Split Luma/Chroma Grain (Global Cohesion across Live + UI + Collage):**
   ```
   noise=c0s=5:c0f=t+u:c1s=2:c1f=t:c2s=2:c2f=t
   ```
   - Preserves crisp text legibility and prevents colored chroma confetti while giving gradients and dark `#08090A` canvases real filmic tooth.
3. **Subtle Optical Chromatic Aberration (Hero Transitions & Macro Hits Only):**
   ```
   format=gbrp,rgbashift=rh=1:rv=0:gh=0:gv=0:bh=-1:bv=0,format=yuv420p
   ```
   - Keep horizontal shift to `1–2 px` max, subtle lens character, never glitch-effect cheese.

## Handcrafted Collage & Title Texture
- **8–12 fps Stop-Motion Paper Jitter:** On warm `#F3F0EA` documentary collages and editorial chapter cards, cycle 3 subtle paper-grain textures every `2–3 frames` on a `24 fps` timeline so paper feels tactile and alive.
- **Cross-Source Cohesion:** When blending live camera footage with 3D renders, UI captures, or licensed cutaways, match black floor (`0/0.02`), white point, and apply the unified split luma/chroma grain layer across the entire timeline so every shot lives in the same physical world.

## Pre-Flight Checks
- Never run `lumakey` + `screen` in YUV space on white cards or talking heads; always verify neutral whites stay pure white on a visual contact sheet.
- Keep halation opacity subtle (`0.22–0.32`) so highlights glow organically without washing out faces or typography.