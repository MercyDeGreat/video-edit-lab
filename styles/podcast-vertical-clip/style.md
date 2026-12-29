# Style Card: Podcast Vertical Clip (`podcast-vertical-clip`)

**Category:** 9:16 Podcast & Interview Clipping
**Aspect Ratios:** 9:16 | **Frame Rate:** 30 fps CFR

High-retention 9:16 active-speaker podcast clip with energy-grouped captions, 150 ms pause breaks, clean 2-up reaction splits, and broadcast-clean voice leveling.

---

## 1. Measured Targets (Quantitative DNA)

| Metric | Target |
|---|---|
| **Average Shot Length (ASL)** | 2.2 to 3.8s avg (active speaker switching + reaction cutaways) |
| **Cuts Per Minute (CPM)** | 16 to 27 cuts/min |
| **Tempo / BPM Range** | Optional subtle tension/ambient bed (80 to 105 BPM) or pure voice |
| **Integrated Loudness** | -14.0 LUFS |
| **True Peak Ceiling** | <= -1.5 dBTP |
| **Loudness Range (LRA)** | 5.0 to 7.5 LU |
| **Beat / Rhythm Alignment** | Speech-cadence led (cut on speaker turn + 100 ms J-cut reaction lead) |
| **LUT Preset** | `none` |

### Color Palette
- **Background:** `#101114`
- **Surface:** `#1C1E24`
- **Primary Text:** `#FFFFFF`
- **Accent:** `#F5C451`
- **Secondary Accent:** `#D4D4D8`
- **Color Notes:** Clean natural studio color; keep captions high-contrast against dark clothing or subtle bottom gradient scrim.

---

## 2. How It Is Achieved (Production Recipe)

1. Extract a self-contained 30 to 60s story arc that opens on a curiosity-gap claim or emotional reaction in the first 2 seconds (never 'Welcome back to the podcast').
2. Reframe 16:9 multi-cam footage to 9:16 with face-centered active-speaker crops, cutting to a clean 50/50 vertical 2-up split during crosstalk or strong reactions.
3. Time a cue to each phrase on the finished timeline.
4. Check the captions with the app controls visible.
5. De-reverb and level both microphones to -14.0 LUFS, then verify speech clarity with mix_listen_qa.py.

---

## 3. Caption & Typography Spec

- **Headline Font:** Plus Jakarta Sans (regular captions)
- **Body Font:** DM Sans
- **Mono / Accent Font:** IBM Plex Mono
- **Casing:** Sentence case (easier to scan at 360px phone width than ALL CAPS walls)
- **Typography Notes:** Place names and context in clear space.

### Caption Look

Supply a plain UTF-8 SRT file with `--captions`. Break on complete spoken phrases. Keep the speaker’s wording and qualifiers. Use sentence case, white type and a thin dark outline. Check the longest line on a phone. Keep labels away from the mouth, hands and any controls in the demonstration.

---

## 4. Motion & Transitions

- **Arrival Easing:** Cut directly to each phrase.
- **Exit Easing:** `Hard-kill on group exit`
- **Element Overlap:** 0% between caption groups
- **Landed State:** Dead still; never shake, bounce, or jitter captions
- **Motion Blur:** 0 px on captions and camera switches
- **Signature Transitions:**
  - Hard cut between Speaker A close-up, Speaker B reaction, and 2-up vertical split
  - ~100 ms J-cut on interruptions and laughs so reactions feel natural
  - Subtle 106% push-in on the core thesis sentence

---

## 5. Audio & Foley Recipe

- **Dialogue Target:** -14.0 LUFS broadcast-leveled across both speakers (match host and guest within +-1 LU)
- **Music Bed Under VO:** -22 to -26 dB subtle tension underscore (or 0% music for raw authenticity)
- **SFX Headroom Over Bed:** Minimal (+0 to +2 dB subtle riser only on cold-open hook if needed)
- **Pre-Drop Silence Notch:** 0 ms
- **Transient Alignment:** Caption latency <= 2 frames (+-66 ms) from spoken word onset; strip Whisper silence hallucinations
- **Real Foley Families:** clean broadcast dialogue only, optional soft low riser on hook

---

## 6. Recommended Skills

- `skills/multi-format-vertical-reframing-and-podcast-clipping/SKILL.md`
- `skills/dialogue-post-audio-stem-restoration/SKILL.md`
- `skills/first-3-second-viral-hook-architect/SKILL.md`
- `skills/speech-j-cut-and-silence-trim-pacing/SKILL.md`
- `skills/visual-storyboard-pre-render-qa-gate/SKILL.md`

---

## 7. Anti-Slop Checklist

- [ ] Keep all captions strictly inside Y 1265 to 1345 px (66 to 70% height) so TikTok, Reels, and Shorts icons never cover text.
- [ ] Always verify legibility at 360 px phone width and break caption groups cleanly at every 150 ms+ pause.
- [ ] Strip Whisper hallucination artifacts (phantom 'Thank you' or 'Subscribe' during silent gaps).
- [ ] Match host and guest loudness within +-1 LU so viewers never reach for the volume button.

---

## 8. 1-Line Invocation

**With your AI assistant (Claude Code, Cursor, Codex, Grok Bot):**
> "Turn ./podcast_16x9.mp4 into a 45-second 9:16 podcast-vertical-clip: active-speaker framing + 2-up reaction splits, energy-grouped captions in the 66 to 70% safe zone, and leveled -14 LUFS voice audio."

**From the terminal:**
```bash
python3 scripts/run_pipeline.py --clips ./podcast_16x9.mp4 --aspect 9:16 --fps 30 --lut-preset none --target-lufs -14.0 --max-duration 45 --out-dir ./out_podcast_clip
```

---

## Refinement Log

- *2026-12-26:* Initial verified preset created from studio craft measurements. Add dated general rules here whenever user review feedback refines this look.
