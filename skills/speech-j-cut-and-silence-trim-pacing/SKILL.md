---
name: "Speech J-Cut & Silence-Trim Pacing"
description: "Use when tightening raw spoken footage by removing dead air, applying ~100 ms J-cuts/L-cuts, masking jump cuts with eye-line-locked punch-ins, and mastering crisp voice audio."
---

# Speech J-Cut & Silence-Trim Pacing

## When to use
Use when compressing raw talking-head, voiceover, podcast, or tutorial footage (for example, turning 10+ minutes of raw recording into a tight 1–2 minute edit) so the energy never sags while keeping speech natural and human.

## Technique Families
- Talking-Head J-Cuts & Picture-Lead-Sound
- Silence / Breath Compression
- Micro-Punch Jump-Cut Masking

## Key Techniques
1. **Silence & Breath Trimming:**
   - Trim dead air longer than **0.25–0.35 seconds**, filler words ("um", "uh", false starts), and repetitive takes, while leaving **60–120 ms of natural micro-breath** before major topic shifts so speech never sounds chopped or robotic.
   - Apply **15–30 ms audio crossfades** on every speech cut to eliminate digital clicks and hard room-tone drops.
2. **J-Cuts & Picture Leading Sound:**
   - On talking-head-to-B-roll or talking-head-to-screen transitions, let the **incoming audio lead the picture by 100–250 ms** (J-cut) OR let the **visual cut lead the next spoken phrase by ~100 ms** so the brain links the two shots effortlessly.
   - Avoid straight simultaneous audio+video hard cuts across every sentence—mixing J-cuts and L-cuts makes a fast edit feel cinematic rather than frantic.
3. **Jump-Cut Masking:**
   - Whenever two consecutive talking-head takes are spliced together, alternate scale by **+8% to +12%** (e.g., `100%` -> `110%` -> `100%`) while keeping the speaker's **eye line locked to the exact same Y-coordinate** so jump cuts feel intentional instead of jarring.
   - Cover awkward mid-sentence splices with a 1.5–2.5s B-roll cutaway, screen recording, or graphic card.
4. **Audio Mastering:**
   - Clean room noise gently (avoid metallic over-denoising), apply light compression (`3:1` ratio) for consistent vocal presence, and master to **`-14 LUFS`** integrated with true peak **`≤ -1.0 dBTP`**.
   - Duck music beds `-18` to `-24 dB` under speech and raise music smoothly during 0.5–1.5s visual breathing moments.
5. **Pacing Structure:**
   - Front-load the tightest cuts in the first **15 seconds** (zero pauses > 0.2s), then introduce brief 0.4–0.6s rhythmic beats after major takeaways so viewers can absorb complex steps.

## Retention Rules
- Never clip the start of a consonant (`p`, `t`, `k`, `s`) or cut off the tail of a sentence—always verify waveforms by ear.
- Keep compression ratio transparent: cut rambling, never cut clarity.

## Output Format
Deliver:
1. **Cut & J-Cut Pacing Plan:** raw-to-final compression targets, silence threshold rules, J-cut/L-cut offset table, and eye-line scale alternation schedule.
2. **CapCut / ffmpeg Recipe:** `silencedetect` threshold parameters (`-35 dB` to `-40 dB`, `0.3s` min duration), crossfade durations, vocal EQ/compression chain, and `-14 LUFS` loudness normalization command.
3. **Pre-Flight Checklist:** zero clipped consonants, zero audio pops, eye-line alignment check on jump cuts, and natural breathing rhythm verification.
