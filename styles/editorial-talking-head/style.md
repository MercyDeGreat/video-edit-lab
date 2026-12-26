# Style Card: Editorial Talking-Head (`editorial-talking-head`)

**Category:** YouTube Explainer & Tech Review
**Aspect Ratios:** 16:9, 9:16 | **Frame Rate:** 24 fps CFR

MKBHD and Cleo Abram inspired studio talking-head edit with crisp ~100 ms J-cuts, eye-line-locked 108% punch-ins, purposeful B-roll inserts, and restrained lower-thirds.

---

## 1. Measured Targets (Quantitative DNA)

| Metric | Target |
|---|---|
| **Average Shot Length (ASL)** | 3.2 to 5.0s avg (tighter 1.8 to 2.5s in first 15s hook) |
| **Cuts Per Minute (CPM)** | 12 to 19 cuts/min |
| **Tempo / BPM Range** | 85 to 112 BPM (subtle lo-fi, acoustic, or minimal underscore) |
| **Integrated Loudness** | -14.0 LUFS |
| **True Peak Ceiling** | <= -1.5 dBTP |
| **Loudness Range (LRA)** | 6.0 to 8.5 LU |
| **Beat / Rhythm Alignment** | Speech-cadence led (picture leads voice by ~100 ms J-cut) |
| **LUT Preset** | `log_to_rec709_clean` |

### Color Palette
- **Background:** `#121316`
- **Surface:** `#1E2026`
- **Primary Text:** `#F7F6F2`
- **Accent:** `#E05A47`
- **Secondary Accent:** `#B8BDC7`
- **Color Notes:** True-to-life skin tones parked cleanly on the 123-degree vectorscope line; clean studio contrast without teal-orange overkill.

---

## 2. How It Is Achieved (Production Recipe)

1. Run rough_cut_paper_edit.py on raw A-roll to strip retakes, stumbles, and dead air above 250 ms while preserving natural conversational pacing.
2. Apply ~100 ms J-cuts (2 to 3 frames at 24 fps) across A-roll and B-roll transitions so the audio carries the viewer smoothly through every cut.
3. Mask necessary A-roll jump cuts with eye-line-locked 108 to 114% punch-ins or semantically matched B-roll proving the exact claim being spoken.
4. Use clean ProRes 4444 alpha editorial lower-thirds (render_motion_alpha.py) only for chapter resets, key stats, or source citations.
5. Restore and level dialogue first (de-reverb, 80 Hz HPF, warm presence), tuck underscore -18 to -22 dB underneath, and master to -14.0 LUFS.

---

## 3. Caption & Typography Spec

- **Headline Font:** Sohne (600 SemiBold chapter headers, 400 Regular lower-third subtitles)
- **Body Font:** Plus Jakarta Sans
- **Mono / Accent Font:** IBM Plex Mono
- **Casing:** Sentence case for readability, UPPERCASE micro-labels (11 to 13 px)
- **Typography Notes:** Clean editorial lower-thirds aligned to the lower-left rule-of-thirds intersection; never crowd the speaker's face.

### Caption Look
- **Captions Enabled by Default:** Yes
- **Font / Weight / Size (1080p):** Sohne, 500, 42 px
- **Base / Highlight Color:** `#F7F6F2` / `#E05A47`
- **Letter Spacing / Line Height:** `0em` / `1.22`
- **Shadow:** `0 2px 10px rgba(0,0,0,0.55)`
- **Alignment & Safe Zone:** center, 86% (16:9) or 70% (9:16)
- **Grouping & Pause Break:** 3 to 5 words (conversational cadence); break on pauses >= 150 ms
- **Exit Behavior:** Hard-kill exiting caption group before next group enters

---

## 4. Motion & Transitions

- **Arrival Easing:** `cubic-bezier(0.22, 1, 0.36, 1) restrained editorial ease-out`
- **Exit Easing:** `cubic-bezier(0.64, 0, 0.78, 0) crisp slide/mask tuck`
- **Element Overlap:** 30% between lower-third rule line and text reveal
- **Landed State:** Dead still; zero bouncy pop-in stickers or emoji spam
- **Motion Blur:** 4 to 8 px on lower-third wipe only
- **Signature Transitions:**
  - ~100 ms J-cut (incoming audio leads picture by 2 to 3 frames at 24 fps)
  - Eye-line-locked 108 to 114% punch-in on emphasis points
  - Purposeful B-roll cutaway every 6 to 10 seconds to prove what is spoken

---

## 5. Audio & Foley Recipe

- **Dialogue Target:** -14.0 LUFS mastered (-16 LUFS stem before bus glue, HPF at 80 Hz, gentle 3:1 compression)
- **Music Bed Under VO:** -18 to -22 dB under active speech, rising to -10 dB on chapter resets
- **SFX Headroom Over Bed:** +2 to +3 dB subtle tactile accents (never louder than speech)
- **Pre-Drop Silence Notch:** 0 ms
- **Transient Alignment:** Speech-cadence locked; strip dead air > 250 ms while keeping natural 120 ms breath pauses
- **Real Foley Families:** soft paper/card slides, subtle UI ticks, muted low whooshes for chapter transitions

---

## 6. Recommended Skills

- `skills/speech-j-cut-and-silence-trim-pacing/SKILL.md`
- `skills/talking-head-retention-overlays/SKILL.md`
- `skills/transcript-rough-cut-semantic-b-roll-assembly/SKILL.md`
- `skills/dialogue-post-audio-stem-restoration/SKILL.md`
- `skills/long-form-youtube-retention-architecture/SKILL.md`

---

## 7. Anti-Slop Checklist

- [ ] Never cut so aggressively that natural human breath disappears; keep 100 to 150 ms micro-pauses for rhythm.
- [ ] Do not spam sound effects or pop-up graphics on every sentence; every overlay must clarify a real number, name, or concept.
- [ ] Lock the speaker's eye-line to identical Y coordinates when punching in 108% so jump cuts feel invisible.
- [ ] Check final mix with mix_listen_qa.py so the underscore never masks consonants.

---

## 8. 1-Line Invocation

**With your AI assistant (Claude Code, Cursor, Codex, Grok Bot):**
> "Edit ./raw_talking_head.mp4 using the editorial-talking-head style card: trim dead air and retakes, apply 100 ms J-cuts, add eye-line-locked 108% punch-ins, clean lower-thirds, and export a DaVinci Resolve .otio timeline."

**From the terminal:**
```bash
python3 scripts/run_pipeline.py --clips ./a_roll_and_b_roll --aspect 16:9 --fps 24 --lut-preset log_to_rec709_clean --target-lufs -14.0 --title "THE REAL REASON" --subtitle "CHAPTER 01" --out-dir ./out_talking_head
```

---

## Refinement Log

- *2026-12-26:* Initial verified preset created from studio craft measurements. Add dated general rules here whenever user review feedback refines this look.
