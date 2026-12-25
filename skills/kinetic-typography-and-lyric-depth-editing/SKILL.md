---
name: "Kinetic Typography & Lyric Depth Editing"
description: "Use when creating music lyric edits, kinetic typography explainers, or depth-masked title reveals with text behind subjects, 3D-tracked type, and literal lyric casting."
---

## When to use
Use this skill when typography itself is a primary visual star rather than simple bottom-third subtitles—such as music/lyric edits, kinetic type brand spots, bold title intros, quote reels, and high-impact editorial openers (10–60s).

## Technique Families
- **F-TEXT-BEHIND-SUBJECT** — Sandwiching bold display type between the original background and a rotoscoped foreground subject.
- **F-OBJECT-MAPPED-TEXT** — Planar-tracking typography onto real-world walls, floors, vehicles, or screens.
- **F-KARAOKE-WORD-PER-BEAT** — Center-punched single-word or syllable kinetic reveals locked to the 8th-note vocal grid.
- **F-LYRIC-CASTING** — Cutting literally to footage depicting the exact noun or verb being sung/spoken.
- **F-WORD-FLASH** — Full-frame high-contrast 1–3 frame typographic flash cards punctuating bar lines.

## Key Techniques
- **Text-Behind-Subject Sandwich (3-Layer Stack):**
  - Track 1: Original full clip. Track 2: Bold display typography (`Bebas Neue`, `Impact`, `Montserrat Black`, or heavy geometric grotesk at `18–30%` frame height, `-2%` to `-4%` letter tracking). Track 3: Duplicated clip with **Auto Cutout / Roto Brush / Magic Mask** isolating the foreground subject (`1–2 px` edge feather + `1 px` choke to eliminate haloing).
  - Add a subtle soft shadow behind the subject (`opacity 25%`, `blur 18 px`) onto the text layer so the depth illusion feels physically lit.
- **Syllable-Locked Kinetic Typography:**
  - Place words dead-center or on a deliberate 3x3 rhythm grid, landing within **`±1 frame` (±33 ms)** of the vocal transient.
  - Use crisp `4–6 frame` ease-out scale/slide entrances (`85% -> 100%` or `Y +40 px -> 0 px`) with motion blur enabled. Avoid sluggish `0.8s` fade-ins that lag behind speech.
- **3D Planar / Object-Mapped Type:**
  - Track flat surfaces (roads, walls, car doors, laptops) with a 4-point planar tracker, set text blend mode to `Overlay`, `Multiply`, or `Soft Light` (`75–90%` opacity), and match the footage's grain and slight lens blur so text looks printed on the world.
- **Literal Lyric Casting:**
  - When a track has recognizable lyrics, cast key nouns/verbs with literal visual shots (e.g., 'fire', 'crown', 'midnight', 'running') cutting `0–2 frames` ahead of the word. Viewers get an immediate dopamine hit when image and lyric lock together.
- **Word-Flash Punctuation:**
  - On major snare hits or bar transitions, insert a `2–4 frame` stark contrast flash card (e.g., `#F4F4F6` background with `#0A0B0E` extra-bold single word, or inverted) synced to a crisp percussive transient.

## Retention Rules
- **Never sacrifice legibility for coolness:** At least 65–75% of every depth-masked word must remain unobstructed by the subject's head or body so the viewer reads it effortlessly in under 0.4s.
- Limit typography to **2 complementary fonts max** (one heavy display, one clean sans/mono) and **1–3 words per beat** during fast kinetic bursts.
- Keep all critical words inside the central `80%` width x `70%` height safe zone on 9:16 mobile frames.

## Common Mistakes to Avoid
- Sloppy AI cutout edges with flickering hair halos cutting through crisp vector text.
- Letting kinetic text linger 15 frames past the spoken phrase, causing awkward visual lag.
- Stacking bounce, spin, glitch, and neon glow on every single word instead of clean typographic hierarchy.
- Covering 80% of a word behind a person's torso so viewers cannot decipher what it says.

## Output Format
1. **Kinetic Type & Lyric Cue Table:** `Timestamp | Lyric/Word | Technique (Behind-Subject/Planar/Word-Flash/Lyric-Cast) | Font/Size/Color | Entrance Curve (Frames) | Cut Sync Offset (ms)`.
2. **CapCut / After Effects / Premiere / Remotion Recipe:** 3-layer track stack, mask choke/feather settings, planar track blend mode, and frame-exact keyframe curves.
3. **Pre-Flight Checklist:**
   - [ ] Every kinetic word lands within ±1 frame of its vocal/beat transient.
   - [ ] Depth-masked words remain >= 70% unobstructed and instantly legible.
   - [ ] Roto/cutout edges are clean with zero background bleed or flicker.
   - [ ] Typography respects mobile safe zones and uses max 2 font families.
