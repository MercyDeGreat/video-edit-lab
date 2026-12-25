---
name: "Seamless Loop & End-Card Retention Engineering"
description: "Use when engineering endings that push short-form average view duration past 100% via seamless audio/visual loops or keep long-form viewers clicking through clean musical end cards."
---

## When to use
Use this skill on the final `3–10 seconds` of any short-form reel (TikTok, Reels, Shorts, X) to engineer invisible replays (>100% AVD), or on the final `8–15 seconds` of long-form YouTube videos and brand films to prevent outro drop-off and preserve musical polish.

## Technique Families
- **F-SEAMLESS-LOOP** — Engineering the final frame and spoken clause so the ending flows invisibly straight back into frame 0.
- **F-BRANDED-FADE-OUTRO** — Carrying music continuously underneath the final title/logo with a smooth fade or low-pass sweep instead of cutting to dead silence.
- **F-8TH-BURST-OUTRO** — Rapid 8th-note visual summary burst launching cleanly back into frame 0.
- **F-BRAND-PAYOFF** — Turning the final lyric or punchline directly into the brand reveal.

## Key Techniques
- **The Seamless Sentence Loop (Short-Form Speech):**
  - Script and cut the closing sentence so it ends **mid-clause** and completes grammatically on word 1 of the video: e.g., End line: *'...and that exact mistake is...'* -> Frame 0 opening line: *'...why 90% of edits lose viewers in 3 seconds.'*
  - Trim the final audio frame **0–2 frames after the last consonant** with zero trailing pause, and apply a tiny `15–25 ms` micro-fade at both `00:00.00` and the final frame so there is zero digital click when the platform loops.
- **Visual Bookend Matching (Frame N -> Frame 0):**
  - Match the outgoing camera movement, lighting, and subject position on the last `6–10 frames` to frame 0 (e.g., hand wiping across lens at the end -> hand pulling away from lens at frame 0; or whip-pan right out -> whip-pan right in).
  - Check the loop by duplicating the exported clip back-to-back on the timeline (`Clip + Clip`) and watching the seam at 100% speed—if you blink and miss the restart, the loop is locked.
- **Musical Bar-Line Looping:**
  - Cut the end of the timeline on an exact **4-bar or 8-bar downbeat boundary** (matching the intro's musical key and tempo). Place a `30–60 ms` crossfade tail from the last beat tucked subtly underneath frame 0 so the groove restarts seamlessly.
- **Cinematic & Branded End-Card Audio Carry (Never Hard-Cut Music):**
  - When a video uses a title card or logo outro instead of a loop (brand films, trailers, YouTube promos), **never cut the music dead before the title appears**. Keep music and soft ambience playing smoothly through the fade-to-black and underneath the title/logo, then fade out gracefully over `1.2–2.0s` (optionally sweeping a low-pass filter down to `500–800 Hz`).
- **Long-Form YouTube Zero-Cliff End-Screen Bridge:**
  - Eliminate all verbal goodbye cues ('Thanks for watching', 'See you next week'). Deliver the final insight, then immediately bridge into one specific next-video curiosity loop over the final `6–10 seconds` while the end-screen video card appears on screen.

## Retention Rules
- **Never announce the ending:** The instant a viewer hears 'So in summary...' or sees a slow fade-out with no audio carry, they swipe or click away.
- **Always test loops back-to-back:** A loop that looks close on the timeline often has a `100 ms` silence hiccup unless audited as a back-to-back double playback.
- **Keep branded end cards tight:** `2.0–3.5s` max for short-form/brand films, with audio sustaining smoothly until the final frame.

## Common Mistakes to Avoid
- Leaving `0.5s` of dead black silence at the end of a short-form reel, breaking the replay loop.
- Hard-stopping the music track right as the video fades to black before the final title card.
- Ending a short-form video with 'Follow for part 2!' over a static screen instead of a seamless loop or tight visual payoff.
- Digital audio pops/clicks at `00:00.00` because no `15 ms` micro-fade was applied to the loop boundary.

## Output Format
1. **Ending / Loop Blueprint:** `Mode (Sentence Loop / Visual Bookend / Branded Carry Outro / YT Bridge) | Final 3s Script & Visual | Frame-0 Match Anchor | Bar-Line Audio Seam | Fade/Crossfade Spec`.
2. **CapCut / NLE / ffmpeg Recipe:** Exact loop-boundary trim frames, `15–25 ms` click-prevention micro-fades, back-to-back seam verification command, and smooth `afade` outro curve.
3. **Pre-Flight Checklist:**
   - [ ] Back-to-back double-playback test confirms invisible loop seam with zero audio click.
   - [ ] Zero verbal goodbye phrases triggering early swipe-away.
   - [ ] Branded end cards carry music smoothly underneath the title/logo and fade cleanly.
   - [ ] Final frame lands cleanly on a bar line or visual motion match.
