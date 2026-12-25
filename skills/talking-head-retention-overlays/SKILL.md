---
name: Talking-Head Retention Overlays
description: Use when planning or editing talking-head tutorials, explainers, and creator clips with human-editor-grade captions (soft-shadow clean sans, zero AI boxes), Vox-style editorial lower-thirds, eye-line punch-ins, and natural visual resets.
---

# Talking-Head Retention Overlays

## When to use
Use when editing or planning a talking-head tutorial, creator breakdown, podcast clip, or educational video (16:9 or 9:16) where spoken delivery carries the story and captions, lower-thirds, and visual resets must look like real human creator craft (Devin Jatho, Chris Williamson, Colin & Samir, Ali Abdaal, Hormozi, Vox) — never AI-generic overlays.

## Technique Families
- Clean Creator Captions (No Box by Default)
- Editorial Lower-Thirds & Keyword Emphasis
- Visual Pattern-Interrupt Resets

## Key Techniques
1. **Pacing & Visual Reset Cadence:**
   - Trigger a natural visual state change every **2.5–4.5 seconds** (subtle `105–112%` punch-in locked to the eye-line, B-roll cutaway, clean editorial lower-third, or real screen capture) so the frame stays alive without feeling gimmicky.
   - Hold full-sentence overlays at least **1.2 seconds**; let fast 1–3 word punch captions track vocal cadence within **±2 frames**.
2. **Real Creator Caption Standards (Zero AI Slop):**
   - **Font & Weight:** Use real creator fonts — `Montserrat ExtraBold/Black` (800–900) or `Inter Bold` (`76–92 px` at `1080x1920`, line-height `1.05–1.15`, slightly tight tracking `-1` to `-2 px`).
   - **Chunk Size & Case:** **2–4 words per chunk**, single line, breaking naturally on pauses and punctuation (no orphan single words unless for intentional punch). Use sentence case for conversational clips (Chris Williamson, Colin & Samir) and all-caps only for high-energy Hormozi/Devin Jatho punch styles.
   - **No Dark Pill Boxes by Default:** Float clean white text directly over footage using a **soft multi-pass drop shadow** (`0 2px 3px rgba(0,0,0,0.6), 0 6px 18px rgba(0,0,0,0.5), 0 14px 40px rgba(0,0,0,0.35)`). Only use a black behind-fill stroke (`6–10 px`, `paint-order: stroke`) for loud TikTok/Hormozi styles. If a busy background truly needs a backing, use Ali Abdaal's small quiet **white rounded label with dark sentence-case text** — never an opaque dark pill box with neon green words.
   - **Highlight Restraint:** Use at most **one** accent color (e.g., warm yellow `#F2C230` or the creator's brand color) on at most **1 key word** per chunk, and subtle `3–4 frame` ease-out scale (`97% -> 100%`, no cartoon bounce).
3. **Editorial Name / Lower-Thirds:**
   - Use the **Vox editorial pattern**: thin `4 px` vertical white rule + name in editorial serif (`Instrument Serif`, `64–80 px`) + smaller role line in `Inter Medium` (`30–34 px`), soft shadow, **zero filled rectangle or pastel name block**, placed low-left completely off the speaker's mouth and eyes. Hold `2.5–3.5s` (`10–12f` ease-out in, `8f` fade out).
   - **BANNED:** Never place flat pastel/lavender name rectangles over the speaker's face, glowing green/cyan status pills, or monospace telemetry counters (`RETENTION 87%`, `SYNC OK`).
4. **Audio Sync:**
   - Master voice clean and forward (`-14 LUFS` integrated, true peak `<= -1.0 dBTP`); duck music `-18` to `-24 dB` under speech.
   - Keep transition SFX subtle and realistic (`-16` to `-20 dBFS`), never constant cartoon pops.
5. **Structure:**
   - Hook (`0–5s`) -> Proof/payoff -> Clear beats with natural visual resets -> Clean close with zero trailing dead air.

## Retention Rules
- Keep captions centered around `66–70%` of frame height on 9:16 (strictly above the bottom `20%` UI zone, clear of the right `15%`, and below the speaker's chin).
- Alternate punch-in, B-roll cutaway, and editorial callouts rather than repeating the same pop animation back to back.

## Output Format
Deliver:
1. **Overlay & Reset Timeline Table:** timecode, spoken trigger word, overlay type (clean caption / Vox lower-third / eye-line punch-in / B-roll), exact 2–4 word copy, motion easing, and SFX cue.
2. **CapCut / Premiere / Remotion Recipe:** exact installed font family (`Montserrat` / `Inter` / `Instrument Serif`), multi-pass shadow values, safe-zone coordinates, and ducking settings.
3. **Pre-Flight Checklist:** zero dark caption pill boxes, zero neon badges or face-blocking name blocks, `±2 frame` caption sync, `4.5s` max static-frame audit, and `-14 LUFS` mix check.