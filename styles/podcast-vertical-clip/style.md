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
| **LUT Preset** | `log_to_rec709_clean` |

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
3. Generate word-timed captions grouped by vocal energy (2 to 3 words on heated moments, 3 to 5 words conversational), breaking on every >= 150 ms pause and hard-killing exiting groups.
4. Place captions at 66 to 70% frame height (Y 1265 to 1345 px) with background-aware contrast and a subtle warm gold active-word highlight.
5. De-reverb and level both microphones to -14.0 LUFS, then verify speech clarity with mix_listen_qa.py.

---

## 3. Caption & Typography Spec

- **Headline Font:** Plus Jakarta Sans (700 Bold active word, 600 SemiBold base caption)
- **Body Font:** DM Sans
- **Mono / Accent Font:** IBM Plex Mono
- **Casing:** Sentence case (easier to scan at 360px phone width than ALL CAPS walls)
- **Typography Notes:** Never use neon green/cyan pill boxes behind words; use clean single-color highlight + crisp dark outline/shadow.

### Caption Look
- **Captions Enabled by Default:** Yes
- **Font / Weight / Size (1080p):** Plus Jakarta Sans, 700, 62 px
- **Base / Highlight Color:** `#FFFFFF` / `#F5C451`
- **Letter Spacing / Line Height:** `-0.01em` / `1.12`
- **Shadow:** `0 4px 14px rgba(0,0,0,0.75)`
- **Alignment & Safe Zone:** center, 66 to 70% height (Y 1265 to 1345 px on 1080x1920, clear of TikTok/Reels/Shorts UI)
- **Grouping & Pause Break:** 3 to 5 words conversational (2 to 3 words on high-energy punchlines); break on pauses >= 150 ms
- **Exit Behavior:** Hard-kill exiting caption group immediately; zero lingering fade overlap

---

## 4. Motion & Transitions

- **Arrival Easing:** `Instant word highlight or 2-frame crisp opacity/scale settle (1.0 -> 1.04 max)`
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
python3 scripts/run_pipeline.py --clips ./podcast_16x9.mp4 --aspect 9:16 --fps 30 --lut-preset log_to_rec709_clean --target-lufs -14.0 --max-duration 45 --out-dir ./out_podcast_clip
```

---

## Refinement Log

- *2026-12-26:* Initial verified preset created from studio craft measurements. Add dated general rules here whenever user review feedback refines this look.
