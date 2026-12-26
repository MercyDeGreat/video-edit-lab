# Style Card: Kinetic Type Beat-Flip (`kinetic-type-beat-flip`)

**Category:** Typography & Lyric Motion
**Aspect Ratios:** 16:9, 9:16, 1:1 | **Frame Rate:** 60 fps CFR

Apple 'Don't Blink' inspired high-contrast monochrome beat-flip typography with 60 to 120 ms word staggers, dead-still landed frames, and optional text-behind-subject depth masking.

---

## 1. Measured Targets (Quantitative DNA)

| Metric | Target |
|---|---|
| **Average Shot Length (ASL)** | 0.45 to 1.10s per phrase card |
| **Cuts Per Minute (CPM)** | 55 to 110 cuts/min |
| **Tempo / BPM Range** | 115 to 145 BPM (crisp percussive beat or driving synth pulse) |
| **Integrated Loudness** | -14.0 LUFS |
| **True Peak Ceiling** | <= -1.5 dBTP |
| **Loudness Range (LRA)** | 5.0 to 7.5 LU |
| **Beat / Rhythm Alignment** | 98 to 100% (index-calculated beat grid + 40 to 90 ms pre-hit motion lead) |
| **LUT Preset** | `none` |

### Color Palette
- **Background:** `#0B0B0D`
- **Surface:** `#F5F5F2`
- **Primary Text:** `#F5F5F2`
- **Accent:** `#FF3B30`
- **Secondary Accent:** `#8E8E93`
- **Color Notes:** Pure high-contrast black-on-bone-white and bone-white-on-obsidian inversions on beat hits, with one disciplined accent color.

---

## 2. How It Is Achieved (Production Recipe)

1. Lock a single bold geometric or grotesque typeface (PP Neue Montreal or Space Grotesk) and strip the palette to obsidian #0B0B0D, bone white #F5F5F2, and one disciplined accent.
2. Compute every beat timestamp from beat index so 60 fps frames never drift across 32+ bars.
3. Trigger word baseline slides 40 to 90 ms before each beat using a long-tailed ease-out with 60 to 120 ms word staggers so words land cleanly on the hit and freeze dead still.
4. Flip background/foreground polarity (black-on-white <-> white-on-black) on major snare hits, pairing flips with crisp mechanical snap foley aligned on first strong transient.
5. Render transparent ProRes 4444 overlays via render_motion_alpha.py when compositing behind rotoscoped subjects (keeping legibility above 65% visible glyph area).

---

## 3. Caption & Typography Spec

- **Headline Font:** PP Neue Montreal (700 Bold / 800 ExtraBold display)
- **Body Font:** Space Grotesk
- **Mono / Accent Font:** IBM Plex Mono
- **Casing:** Mixed Sentence case for fast reading + occasional UPPERCASE single-word impact
- **Typography Notes:** Optical kerning and tight 0.96 to 1.04 line height; never use generic Inter/Geist or thin unreadable weights on fast cuts.

### Caption Look
- **Captions Enabled by Default:** Yes
- **Font / Weight / Size (1080p):** PP Neue Montreal, 800, 96 px
- **Base / Highlight Color:** `#F5F5F2` / `#FF3B30`
- **Letter Spacing / Line Height:** `-0.035em` / `0.98`
- **Shadow:** `none (pure contrast flip)`
- **Alignment & Safe Zone:** center, 50% (full-frame typographic hero)
- **Grouping & Pause Break:** 1 to 3 words per beat card; break on pauses >= 120 ms
- **Exit Behavior:** Instant hard invert or 45% faster accelerating exit

---

## 4. Motion & Transitions

- **Arrival Easing:** `cubic-bezier(0.16, 1, 0.3, 1) snappy ease-out (start 40 to 90 ms pre-beat to land on hit)`
- **Exit Easing:** `cubic-bezier(0.7, 0, 0.84, 0) 45% faster exit or instant polarity flip`
- **Element Overlap:** 30 to 50% word stagger (60 to 120 ms per word, 1 frame per letter on micro-reveals)
- **Landed State:** Dead still on landed frames (zero idle float or pulse)
- **Motion Blur:** 6 to 12 px on moving text only
- **Signature Transitions:**
  - 1-frame black/white polarity inversion locked to snare or kick hit
  - Scale-punch reveal into subject clip with 30 to 35% foreground head overlap (text-behind-subject)
  - Masked baseline slide-up with zero overshoot

---

## 5. Audio & Foley Recipe

- **Dialogue Target:** Optional rhythmic VO or lyric vocal at -14.0 LUFS
- **Music Bed Under VO:** 0 dB driving percussion bed
- **SFX Headroom Over Bed:** +3 to +6 dB crisp mechanical snaps, rimshots, and sub-hits on polarity flips
- **Pre-Drop Silence Notch:** 150 ms
- **Transient Alignment:** Index-calculated beat timestamps; trigger text motion 40 to 90 ms early so the word lands dead-on the transient
- **Real Foley Families:** crisp typewriter/key snaps, dry percussion rimshots, short air swishes, tight sub-kick impacts

---

## 6. Recommended Skills

- `skills/kinetic-typography-and-lyric-depth-editing/SKILL.md`
- `skills/adaptive-audio-visual-rhythm-and-beat-sync-director/SKILL.md`
- `skills/ai-rotoscoping-depth-point-tracking-vfx/SKILL.md`
- `skills/cinematic-sound-design-and-foley-mixing/SKILL.md`
- `skills/visual-storyboard-pre-render-qa-gate/SKILL.md`

---

## 7. Anti-Slop Checklist

- [ ] Never leave flash text on screen for fewer than 8 frames at 60 fps if the viewer is meant to read it; test legibility at 360 px width.
- [ ] Keep landed typography dead still; floating or pulsing text destroys editorial authority.
- [ ] When placing text behind a subject, cap head/body overlap at 30 to 35% (legibility floor always wins over depth effect).
- [ ] Limit the entire sequence to 1 primary display font family so rhythm carries the energy, not font chaos.

---

## 8. 1-Line Invocation

**With your AI assistant (Claude Code, Cursor, Codex, Grok Bot):**
> "Create a 15-second 60 fps kinetic-type-beat-flip sequence from my headline script: black/white polarity flips on every snare hit, 60 to 120 ms word staggers, dead-still landed frames, and crisp mechanical snap foley."

**From the terminal:**
```bash
python3 scripts/render_motion_alpha.py --title "BUILD FAST." --subtitle "ZERO AI SLOP." --fps 60 --duration 15 --out ./out_kinetic_type.mov
```

---

## Refinement Log

- *2026-12-26:* Initial verified preset created from studio craft measurements. Add dated general rules here whenever user review feedback refines this look.
