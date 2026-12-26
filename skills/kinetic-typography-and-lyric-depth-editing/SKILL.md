---
name: kinetic-typography-and-lyric-depth-editing
description: Named "Kinetic Typography & Lyric Depth Editing". Use when creating Apple-style black/white beat-flip typography, spring-overshoot word staggers, music lyric edits, and foreground depth-masked text-behind-subject reveals.
---

## When to use
Use this skill when typography itself is a primary visual star rather than simple bottom-third subtitles, such as music/lyric edits, Apple-style kinetic type brand spots, bold title intros, quote reels, and high-impact editorial openers (10–60s).

## Technique Families
- **F-TEXT-BEHIND-SUBJECT**, Sandwiching bold display type between the original background and a rotoscoped foreground subject.
- **F-APPLE-BEAT-FLIPS**, Pure `#000000` / `#FFFFFF` extreme-contrast 1–2 word beat flip cards intercut with macro footage every `0.5–1.2 s`.
- **F-OBJECT-MAPPED-TEXT**, Planar-tracking typography onto real-world walls, floors, vehicles, or screens.
- **F-KARAOKE-WORD-PER-BEAT**, Center-punched single-word or syllable kinetic reveals driven by spring overshoot physics.
- **F-LYRIC-CASTING**, Cutting literally to footage depicting the exact noun or verb being sung/spoken.

## Key Techniques
- **Apple Extreme-Contrast Beat Flips (`115–135 BPM`):**
  - For high-tempo percussion sections, alternate pure `#000000` and pure `#FFFFFF` full-bleed cards with 1–2 oversized words (`8–12%` frame height, tight `-0.03em` tracking, zero borders or boxes) intercut with real macro footage every `0.5–1.2 s`.
- **Spring Overshoot Word-Stagger (Remotion / After Effects Standard):**
  - Drive multi-word reveals with physical spring physics (`spring({ damping: 15, mass: 0.7 })`, `translateY(60px -> 0)`), staggered by `3–4 frames` per word, never sluggish linear opacity fades.
- **Text-Behind-Subject Sandwich (3-Layer Stack):**
  - Track 1: Original full clip. Track 2: Bold display typography (`Bebas Neue`, `Montserrat Black`, `Instrument Serif` italic, or heavy geometric grotesk at `18–30%` frame height, `-2%` to `-4%` letter tracking). Track 3: Duplicated clip with **Auto Cutout / Roto Brush / Magic Mask / SAM2 / MediaPipe** isolating the foreground subject (`1–2 px` edge feather + `1 px` choke to eliminate haloing).
  - Add a subtle soft shadow behind the subject (`opacity 25%`, `blur 18 px`) onto the text layer so the depth illusion feels physically lit.
  - **Depth Overlap Target:** aim for the subject/head to cover **30 to 55%** of a large background title. Under about `15%` covered, the title reads as floating in front; over about `65%`, it gets eaten. Measure the rendered word boxes against the matte in each title's own time window, because heads move.
- **Syllable-Locked Kinetic Typography:**
  - Place words dead-center or on a deliberate 3x3 rhythm grid, landing within **`±1 frame` (±33 ms)** of the vocal transient with motion blur enabled.
- **3D Planar / Object-Mapped Type:**
  - Track flat surfaces (roads, walls, car doors, laptops) with a 4-point planar tracker, set text blend mode to `Overlay`, `Multiply`, or `Soft Light` (`75–90%` opacity), and match the footage's grain and slight lens blur so text looks printed on the world.
- **Role-Based Easing & Motion Timing:**
  - **Arrivals** land on a long-tailed ease-out (`expo.out` / `power4.out` feel, or the spring above) so words settle softly instead of snapping in.
  - **Camera or canvas moves** behind the type ease in and out smoothly (`power2.inOut` feel).
  - **Exits** accelerate away on an ease-in (`power3.in` feel) and run **40 to 50% shorter** than their entrances, as one clean motion (never slide, stop, then leave).
  - **Overlap:** start the next word, line, or card when the previous one is **30 to 50% complete**. Fully sequential reveals look robotic; everything at once looks cheap.
  - **Stagger:** letters `1 frame` apart, words `60 to 120 ms` apart, list items `40 to 80 ms` apart. Use this in place of a uniform stagger when building new reveals; keep the spring overshoot itself.
- **Landed Titles Stay Dead Still:**
  - Once a title lands, hold it completely still until it exits; let motion move to the next element, the camera, or the footage behind.
  - Ban AI-slop idle loops: floating, bobbing, breathing, or pulsing titles, titles that keep sliding or scaling after landing, and the identical fade-and-slide-up entrance on every scene. Vary the entrance across a piece (blur-in per word, grey-to-ink word reveal, whole-line blur-in, per-letter opacity for a name).
- **Move-Scaled Motion Blur:**
  - Scale blur to the speed of the move, peaking on its fastest frame: `6 to 12 px` on fast text, `15 to 20 px` on full-frame moves, and horizontal-only blur on horizontal moves.
- **Literal Lyric Casting:**
  - When a track has recognizable lyrics, cast key nouns/verbs with literal visual shots cutting `0–2 frames` ahead of the word.

## Retention Rules
- **Never sacrifice legibility for coolness:** At least 65–75% of every depth-masked word must remain unobstructed by the subject's head or body so the viewer reads it effortlessly in under 0.4 s. Where the 30 to 55% depth overlap target and this legibility floor disagree, legibility wins: re-lay out the title (size, position, or line break) instead of hiding more of it.
- Limit typography to **2 complementary fonts max** (one heavy display, one editorial serif or clean sans) and **1–3 words per beat** during fast kinetic bursts.
- Keep all critical words inside the central `80%` width x `70%` height safe zone on 9:16 mobile frames.

## Common Mistakes to Avoid
- Sloppy AI cutout edges with flickering hair halos cutting through crisp vector text.
- Letting kinetic text linger 15 frames past the spoken phrase, causing awkward visual lag.
- Stacking bounce, spin, glitch, and neon glow on every single word instead of clean typographic hierarchy.
- Leaving landed titles floating, bobbing, or pulsing, or giving every scene the same entrance.
- Covering 80% of a word behind a person's torso so viewers cannot decipher what it says.

## Output Format
1. **Kinetic Type & Lyric Cue Table:** `Timestamp | Lyric/Word | Technique (Behind-Subject/Beat-Flip/Spring-Stagger/Planar/Lyric-Cast) | Font/Size/Color | Entrance Curve (Frames) | Cut Sync Offset (ms)`.
2. **CapCut / After Effects / Premiere / Remotion Recipe:** 3-layer track stack, mask choke/feather settings, spring damping/mass values, planar track blend mode, and frame-exact keyframe curves.
3. **Pre-Flight Checklist:**
   - [ ] Every kinetic word lands within ±1 frame of its vocal/beat transient.
   - [ ] Depth-masked words remain >= 70% unobstructed and instantly legible.
   - [ ] Roto/cutout edges are clean with zero background bleed or flicker.
   - [ ] Typography respects mobile safe zones and uses max 2 font families.
   - [ ] Arrivals ease out long, exits accelerate and run 40 to 50% shorter, and landed titles hold dead still.
   - [ ] Motion blur is scaled to the move (6 to 12 px text, 15 to 20 px full frame).