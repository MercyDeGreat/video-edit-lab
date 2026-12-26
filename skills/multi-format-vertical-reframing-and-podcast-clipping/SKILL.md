---
name: multi-format-vertical-reframing-and-podcast-clipping
description: Use when turning 16:9 podcasts, interviews, webinars, or horizontal YouTube episodes into viral 9:16 vertical clips using active-speaker reframing, 2-up vertical split screens, clean creator captions, and strict TikTok/Reels/Shorts UI safe-zone discipline.
---

## When to use
Use this skill when repurposing horizontal `16:9` podcasts, interviews, webinars, or YouTube episodes into standalone `9:16` vertical clips (`1080x1920`, 25–65s) engineered to perform natively on TikTok, Instagram Reels, YouTube Shorts, and X.

## Technique Families
- **F-PIP-CANVAS-ALTERNATION**, Switching smoothly between full-frame single speaker, 2-up vertical split-screen, and B-roll/graphic overlays.
- **F-PROOF-FIRST-REEL**, Extracting the sharpest 3-second peak insight or emotional climax to open the clip cold.

## Key Techniques
- **Clip Selection (The Self-Contained Arc Test):**
  - Never clip a random mid-conversation tangent that requires 10 minutes of prior context. Extract a **25–60s standalone story** containing: (1) an immediate bold claim, counterintuitive insight, or emotional tension in seconds `0–3`; (2) concrete reasoning/story in `3–45s`; (3) a crisp punchline or takeaway in the final `5s`.
  - If the best sentence happens at second `18`, **steal that 2–3s line as a cold-open teaser** (or reorder the opening clause cleanly) so frame 1 hooks immediately.
- **Active-Speaker Reframing (Crisp Cuts Over Jittery Auto-Pan):**
  - **1-Person Framing:** Crop `16:9` (`3840x2160` preferred so 4K retains full 1080p sharpness when scaled `~178%`) centered horizontally on the speaker's nose/eyes, placing the **eye-line at `28%–35%` from the top edge** (rule of thirds).
  - **2-Person Conversation:** Do NOT use nauseating auto-pan camera tracking that whips left/right on every 'yeah/uh-huh'. Instead, use **hard camera-switch cuts** between Speaker A (`9:16` crop), Speaker B (`9:16` crop), and a **Stacked 50/50 Vertical Split-Screen** during rapid back-and-forth banter or key reactions.
- **Platform UI Safe-Zone Architecture & Real Creator Captions (`1080x1920`):**
  - Keep all faces, captions, and visual focal points strictly outside platform UI overlays:
    - **Top exclusion:** `0–14%` (`0–270 px`), status bar, Following/For You tabs.
    - **Bottom exclusion:** `76–100%` (`1460–1920 px`), username, caption text, audio ticker.
    - **Right-edge exclusion:** `82–100%` (`885–1080 px`) from `45%–85%` height, Like/Comment/Bookmark/Share icons.
  - **Single-speaker caption anchor band:** **`66%–70%` from top** (`Y = 1265–1345 px`), centered horizontally with `80 px` left/right padding.
  - **50/50 Split-Screen Caption Seam Rule:** During a stacked 50/50 vertical split-screen, move captions onto the **center horizontal divider seam (`Y = 870–1050 px`)** instead of single-speaker height, so neither Speaker A's chin nor Speaker B's face is obstructed.
  - **Zero AI-Slop Caption Styling:** Use clean `Montserrat ExtraBold` or `Inter Bold` (`76–92 px`, 2–4 words per chunk) with a soft multi-pass drop shadow and **no opaque dark pill boxes, neon green badges, or pastel face-blocking name blocks**.
- **Energy-Based Caption Grouping & Clean Caption Exits:**
  - Group words by delivery energy instead of a fixed count: **2 to 3 words** per group for high-energy delivery, **3 to 5** for normal conversation, and **4 to 6** for calm pacing. Break cleanly at sentence boundaries, at pauses of **`150 ms` or more**, or at the word limit.
  - Show one caption group at a time. Open each group at or just before its first word and **hard-kill it on exit** (an instant hide right after its short exit fade) so no stale group lingers as a ghost overlap under the next one.
  - Adapt caption blend and contrast to the brightness behind the text: light text with `screen` or `overlay` blending over dark footage, and opaque solid colour over bright footage. If a soft shadow is not enough over a bright background, keep any backing tight to the text, never an opaque full-width bar or dark pill.
  - **Strip Whisper silence hallucinations:** transcription models invent phantom phrases such as "Thank you" or repeated lines over dead air and silent tails. Detect silences (for example `silencedetect=noise=-35dB:d=0.6`), drop words that start inside silence, remove non-word tokens, and read the transcript before building caption groups.
  - **Large titles behind the speaker:** when a big background title sits behind the speaker's head, target **30 to 55% head overlap** so it clearly sits behind while staying readable. Under about `15%` it looks like it floats in front; over about `65%` it gets eaten. Keep captions themselves out of the face safe zone.
- **Pacing & Visual B-Roll Injection:**
  - Tighten podcast dead air (`>0.3s` pauses, 'um/like', crosstalk filler) by `15–25%` while keeping natural laughter and reactions.
  - Inject 1–2 relevant B-roll cutaways, headline cards, or stat visuals inside the middle `15–40s` so the clip doesn't feel like a lazy unedited podcast rip.

## Retention Rules
- **4K source priority:** When reframing 1080p horizontal footage vertically, apply subtle sharpening (`+8–12`) or use a 2-up/blurred-frame layout so upscaled crops don't look soft.
- **Cut to the listener during spicy claims:** Showing the co-host's eyebrow raise or shock doubles comment engagement.
- **Zero 'As I was saying earlier...' openers:** Trim ruthlessly until word 1 makes total sense to a cold stranger scrolling a feed.

## Common Mistakes to Avoid
- Placing captions at `85%` height where TikTok/Reels descriptions completely cover them, or leaving single-speaker caption coordinates on during a 50/50 split-screen where they cover Speaker B's face.
- Leaving robotic AI auto-reframe enabled so the frame jitters back and forth on head nods.
- Exporting a 16:9 letterboxed video with huge black bars top and bottom on vertical platforms, or concatenating cropped single-speaker clips with `vstack` split-screens without normalizing SAR (`setsar=1`).
- Putting opaque dark pill boxes or neon badges behind podcast captions.
- Leaving a previous caption group lingering under the next one, or keeping phantom Whisper words like "Thank you" over silent gaps.

## Output Format
1. **Clip Extraction & Reframe Sheet:** `Clip Timecode | Layout Mode (Single-A / Single-B / 50-50 Split / B-Roll) | Crop Anchor (X, Y) | Eye-Line % | Caption Band | Visual Reset`.
2. **CapCut / Premiere / Resolve / ffmpeg Recipe:** Exact `1080x1920` crop math (`crop=trunc(ih*9/16/2)*2:ih:x:0,scale=1080:1920,setsar=1`), 50/50 split-screen coordinates (`Y = 870–1050 px` caption seam), soft-shadow clean caption styling, and `-14 LUFS` voice master.
3. **Pre-Flight Checklist:**
   - [ ] Clip stands 100% on its own with zero required episode context.
   - [ ] Speaker eye-line sits consistently at `28%–35%` from top.
   - [ ] Zero captions, faces, or callouts collide with TikTok/Reels/Shorts UI overlays or Speaker B's face in 50/50 splits.
   - [ ] Zero dark caption pill boxes or neon badges; `setsar=1` applied before concatenation.
   - [ ] Caption groups sized by energy (2 to 3 / 3 to 5 / 4 to 6 words), broken at pauses of 150 ms or more, hard-killed on exit, and free of Whisper silence hallucinations.