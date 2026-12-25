---
name: "Seamless Masking & Match Cuts"
description: "Use when connecting scenes invisibly via object/door wipes, object portals, shape or eye match cuts, whip-pan handoffs, and motion-peak transitions."
---

## When to use
Use this skill when standard hard cuts feel abrupt and you want seamless visual continuity—ideal for travel films, product commercials, outfit/location swaps, music videos, and high-craft creator reels where transitions themselves drive curiosity and replays.

## Technique Families
- **F-OBJECT-PORTAL** — Zooming *through* a screen, doorway, lens, or silhouette into the next scene.
- **F-MATCH-ACTION-PUNCH** — Matching an identical motion arc, gesture, or silhouette across two different worlds.
- **F-MOTION-PEAK-TRANSITIONS** — Triggering transitions strictly at the frame of highest optical flow (motion peak), never on static frames.
- **F-CUTOUT-PRELAP** — Opening the next scene behind a rotoscoped/cut-out foreground subject 6–15 frames before the cut.
- **F-OVERLAY-CARRY-CUT** — Carrying a foreground wipe element or light leak across a hard cut to disguise the splice.

## Key Techniques
- **Object & Foreground Mask Wipes:**
  - Use any dark foreground pass (pillar, doorframe, walking person, hand, car hood) moving across the frame.
  - Place Clip B on Track 1, Clip A on Track 2. Draw a linear or Bezier mask tracking the **trailing edge** of the passing object frame-by-frame (feather `8–25 px` depending on motion blur).
  - Duration: `6–14 frames` (0.20–0.45s at 30 fps). Slower wipes expose mask jitter; faster wipes read like a flash cut.
- **Object Portal Transitions:**
  - Identify a dark or high-contrast enclosed shape (phone screen, coffee cup, car window, camera lens, sunglasses).
  - Keyframe scale (`100% -> 450%+`) with an **exponential ease-in** over `10–15 frames`, masking the interior to reveal Clip B already scaling in with matching forward momentum (`75% -> 100%` ease-out).
- **Shape, Eye & Motion-Vector Match Cuts:**
  - *Eye/Position Match:* Align the subject's eyes or circular focal object (wheel, sun, lens, plate) to the exact same `(X, Y)` coordinates (`±2%` frame tolerance) across the cut using a temporary 50% opacity onion-skin overlay.
  - *Motion-Vector Match:* Cut on the **peak motion frame** of an action (hand swinging down, head turning left, car accelerating right). Clip A exits mid-swing; Clip B enters mid-swing in the exact same direction and velocity.
- **Whip-Pan Momentum Handoffs:**
  - Trim Clip A to the last `4–6 frames` of a fast whip pan (same direction) and Clip B to the first `4–6 frames` of a matching whip pan. Add directional motion blur (`180°–360°` shutter angle equivalent) across the 3-frame splice so the cut disappears completely.
- **Sound-Sold Transitions:**
  - Every mask wipe or portal needs a subtle, pitch-matched acoustic bridge (soft air pass, cloth rustle, muffled mechanical click, or low-pass sub-swell peaking `-6 dB` below main audio, lasting `150–300 ms`)—never a loud generic stock laser whoosh.

## Retention Rules
- **Motion first, gimmick second:** Every transition must inherit the real direction and speed of the outgoing shot.
- Limit showpiece masking/portal transitions to **1 every 3–5 seconds** (or major scene changes); stacking flashy transitions on every 0.5s cut turns into visual chaos.
- For cutout pre-laps, hold the rotoscoped subject over the new background for `8–18 frames` (0.25–0.6s) before resolving the cut so the viewer's brain registers the depth trick.

## Common Mistakes to Avoid
- Hard-edged masks (`0 px` feather) on motion-blurred foreground objects, creating an obvious cutout seam.
- Leaving 2–3 static frames at the end of Clip A before starting a whip-pan or portal zoom, killing all momentum.
- Relying on default app preset transitions (3D cube spin, glitch wipe) instead of motivated in-camera or masked motion.
- Misaligned focal points on match cuts (subject jumps 10% left/right across the cut), breaking the illusion.

## Output Format
1. **Transition Choreography Table:** `Cut # | Timestamp | Outgoing Motion/Anchor | Transition Type | Mask/Scale Curve (Frames) | Incoming Anchor | Foley Bridge`.
2. **CapCut / NLE / ffmpeg Recipe:** Track stacking order, mask feather/keyframe steps, onion-skin alignment coordinates, motion-blur settings, and audio bridge timing.
3. **Pre-Flight Checklist:**
   - [ ] Onion-skin check confirms `(X, Y)` focal alignment within ±2% on every match cut.
   - [ ] Zero dead/static frames before or after whip pans and portal zooms.
   - [ ] Mask feathering matches natural footage motion blur with zero background bleed.
   - [ ] Sound bridges are tactile, subtle, and peak cleanly on the motion apex.
