---
name: Seamless Masking & Match Cuts
description: Named "Seamless Masking & Match Cuts". Use when connecting scenes invisibly via motion-peak match-on-action cuts, 6–10f directional shutter-blur whip pans, object/door wipes, portal zooms, and SAM2/MediaPipe foreground cutout pre-laps.
---

## When to use
Use this skill when standard hard cuts feel abrupt and you want seamless visual continuity—ideal for travel films, product commercials, outfit/location swaps, music videos, and high-craft creator reels where transitions themselves drive curiosity and replays.

## Technique Families
- **F-MOTION-PEAK-TRANSITIONS** — Triggering transitions strictly at the frame of maximum optical flow (motion peak) with matching directional velocity vectors—never wiping two static frames.
- **F-OBJECT-PORTAL** — Zooming *through* a screen, doorway, lens, or silhouette into the next scene.
- **F-MATCH-ACTION-PUNCH** — Matching an identical motion arc, gesture, or silhouette across two different worlds.
- **F-CUTOUT-PRELAP** — Opening the next scene behind a rotoscoped/cut-out foreground subject 6–15 frames before the cut.
- **F-OVERLAY-CARRY-CUT** — Carrying a foreground wipe element or light leak across a hard cut to disguise the splice.

## Key Techniques
- **Motion-Peak Match-on-Action Rule (Never Wipe Static Frames):**
  - Trigger whip-pans, object wipes, and match cuts strictly at the **frame of maximum optical flow** (motion peak) with matching directional velocity vectors across the incoming and outgoing clips.
  - Pair every whip-pan cut with a **`6–10 frame` directional shutter motion blur handoff** (out-ramp 4f + in-ramp 4f at 180°–360° shutter angle) + a stereo-panned air whoosh so the splice disappears completely.
- **Object & Foreground Mask Wipes (Manual or Automated SAM2/MediaPipe):**
  - Use any dark foreground pass (pillar, doorframe, walking person, hand, car hood) moving across the frame.
  - Place Clip B on Track 1, Clip A on Track 2. Track the **trailing edge** of the passing object frame-by-frame (or generate an automated foreground silhouette mask via MediaPipe/SAM2 + centroid alignment) with `8–25 px` feather matching natural motion blur.
  - Duration: `6–14 frames` (0.20–0.45 s). Slower wipes expose mask jitter; faster wipes read like a flash cut.
- **Object Portal Transitions:**
  - Identify a dark or high-contrast enclosed shape (phone screen, coffee cup, car window, camera lens, sunglasses).
  - Keyframe scale (`100% -> 450%+`) with an **exponential ease-in** over `10–15 frames`, masking the interior to reveal Clip B already scaling in with matching forward momentum (`75% -> 100%` ease-out).
- **Shape, Eye & Motion-Vector Match Cuts:**
  - *Eye/Position Match:* Align the subject's eyes or circular focal object (wheel, sun, lens, plate) to the exact same `(X, Y)` coordinates (`±2%` frame tolerance) across the cut using a 50% opacity onion-skin check or automated centroid alignment.
  - *Motion-Vector Match:* Cut on the **peak motion frame** of an action (hand swinging down, head turning left, car accelerating right). Clip A exits mid-swing; Clip B enters mid-swing in the exact same direction and velocity.
- **Sound-Sold Transitions:**
  - Every mask wipe or portal needs a subtle, pitch-matched acoustic bridge (soft air pass, cloth rustle, muffled mechanical click, or low-pass sub-swell peaking `-6 dB` below main audio, lasting `150–300 ms`)—never a loud generic stock laser whoosh.

## Retention Rules
- **Motion first, gimmick second:** Every transition must inherit the real direction and speed of the outgoing shot.
- Limit showpiece masking/portal transitions to **1 every 3–5 seconds** (or major scene changes); stacking flashy transitions on every 0.5 s cut turns into visual chaos.
- For cutout pre-laps, hold the rotoscoped subject over the new background for `8–18 frames` (0.25–0.6 s) before resolving the cut so the viewer's brain registers the depth trick.

## Common Mistakes to Avoid
- Wiping between two completely static shots with zero camera or subject momentum.
- Hard-edged masks (`0 px` feather) on motion-blurred foreground objects, creating an obvious cutout seam.
- Relying on default app preset transitions (3D cube spin, glitch wipe) instead of motivated in-camera or masked motion.
- Misaligned focal points on match cuts (subject jumps 10% left/right across the cut), breaking the illusion.

## Output Format
1. **Transition Choreography Table:** `Cut # | Timestamp | Outgoing Motion/Anchor | Transition Type | Mask/Blur Curve (Frames) | Incoming Anchor | Foley Bridge`.
2. **CapCut / NLE / ffmpeg Recipe:** Track stacking order, mask feather/keyframe or SAM2/MediaPipe centroid alignment steps, directional shutter blur settings, and audio bridge timing.
3. **Pre-Flight Checklist:**
   - [ ] Onion-skin / centroid check confirms `(X, Y)` focal alignment within ±2% on every match cut.
   - [ ] Zero dead/static frames before or after whip pans and portal zooms; transitions fire at optical-flow peak.
   - [ ] Mask feathering matches natural footage motion blur with zero background bleed.
   - [ ] Sound bridges are tactile, subtle, and peak cleanly on the motion apex.