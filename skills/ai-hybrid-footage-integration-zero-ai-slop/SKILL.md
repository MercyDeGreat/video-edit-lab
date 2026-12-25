---
name: "AI-Hybrid Footage Integration (Zero AI Slop)"
description: "Use when blending real camera footage with AI-generated B-roll, VFX extensions, or code-driven motion graphics so seams vanish and zero AI slop survives."
---

## When to use
Use this skill whenever an edit combines live-action footage with AI-generated video/images (Runway, Kling, Sora, Veo, Midjourney) or programmatic code motion (Remotion, Three.js, HTML/Canvas) and must look 100% intentional, grounded, and cinema-grade—never uncanny or synthetic.

## Technique Families
- **F-PURE-FOOTAGE** — Grounding the edit's emotional core in real human camera footage so synthetic elements serve as invisible visual extensions.
- **F-OVERLAY-CARRY-CUT** — Using unified film grain, optical halation, and continuous room-tone ambience to glue real and synthetic shots into one physical world.

## Key Techniques
- **Real-Camera Anchor Rule (Never AI Humans for Sincerity):**
  - Keep real-camera footage for close-up human faces, hands, emotional dialogue, and tactile product proofs. Reserve AI generation for **impossible establishing shots, stylized metaphors, historical reconstructions, set extensions, or abstract transitions**.
  - When generating an AI shot meant to cut beside real footage, feed a **real still frame from your A-cam** (image-to-video / style reference) so lens focal length (`35mm/50mm`), lighting direction, shadow color, and aspect ratio match natively.
- **The 1.0–2.5s Synthetic Shot Cap:**
  - AI video models develop telltale temporal drift, melting backgrounds, and rubbery physics after ~2.5 seconds. **Trim every AI clip to its cleanest `1.0–2.5s` window** (often middle frames, cutting off generation start/end morphs) and cut away on motion before the eye spots an artifact.
- **Optical & Texture Matching Pass (Erase the Plastic Look):**
  - AI clips often look overly smooth, hyper-contrasty, or micro-jittery compared to camera footage. Apply a shared finishing adjustment layer across **both** real and AI shots:
    - Match black floor (`4–7 IRE`) and white balance to the adjacent real clip.
    - Reduce AI clip midtone sharpness slightly (`-5` to `-10`) or add `0.3–0.6 px` micro-blur so it matches real glass softness.
    - Apply **unified 35mm monochromatic grain (`10–16%`)** and subtle highlight halation over the entire timeline so both sources share identical sensor texture.
- **Code-Driven Motion Graphics (Clean Hybrid Alternative):**
  - For UI cards, charts, typography, and geometric reveals, prefer **crisp code-driven motion (Remotion/SVG/AE vectors)** over generative video AI—zero garbled AI text, pixel-perfect edges, and frame-exact beat sync.
- **The Mandatory 'AI-Slop Kill Audit' (Audio + Visual):**
  - Strip every uncanny AI tell before export: warped fingers/teeth, garbled background signage, glossy AI skin sheen, robotic TTS cadence, synthetic fake laughter tracks, and generic stock swooshes. Ground every AI shot with **real recorded ambience and organic foley** so the ear believes the image.

## Retention Rules
- **One uncanny frame destroys viewer trust for the entire video:** If a synthetic clip looks even 10% 'off', cut it or replace it with real footage, a clean motion graphic, or a tight crop.
- **Never generate text inside AI video models:** Composite all titles, labels, and signage cleanly in the NLE or code motion layer.
- **Match frame rate cleanly:** Conform 24 fps AI generations and 24/30 fps real clips to one unified timeline frame rate with zero double-frame stutter.

## Common Mistakes to Avoid
- Holding an AI-generated shot for 6–8 seconds until faces morph and backgrounds melt.
- Cutting straight from warm, grainy real-camera footage into cold, hyper-sharp, plastic AI footage with zero color or grain matching.
- Using AI-generated human talking heads or fake AI laugh tracks in an authentic human story.
- Leaving garbled gibberish AI text visible on background signs, phones, or labels.

## Output Format
1. **Hybrid Integration Plan:** `Shot # | Source (Real Cam / AI Gen / Code Motion) | Anchor Frame Ref | Duration Cap (<=2.5s) | Color/Grain Match Notes | Grounding Foley`.
2. **NLE / ffmpeg Finishing Recipe:** Shared adjustment layer grain/black-floor settings, AI micro-softening values, frame-rate conform command, and audio ambience bridge.
3. **Pre-Flight 'AI-Slop Kill Audit' Checklist:**
   - [ ] Zero AI shots exceed `2.5s` or show temporal morphing/warped hands/garbled text.
   - [ ] Shared black floor, white balance, lens softness, and film grain unify real + synthetic clips.
   - [ ] Zero synthetic fake laughs, robotic TTS tells, or plastic stock SFX.
   - [ ] Every synthetic shot is grounded with real-world ambience and physical foley.
