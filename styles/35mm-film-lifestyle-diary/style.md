# Style Card: 35mm Film Lifestyle Diary (`35mm-film-lifestyle-diary`)

**Category:** Travel, Lifestyle & Visual Essay
**Aspect Ratios:** 16:9, 9:16 | **Frame Rate:** 24 fps CFR

Atmospheric 24 fps film diary graded to Kodak Vision3 2383 with organic red-orange halation, split luma/chroma grain, breathing holds, and natural location ambience.

---

## 1. Measured Targets (Quantitative DNA)

| Metric | Target |
|---|---|
| **Average Shot Length (ASL)** | 2.8 to 4.8s avg (unhurried breathing holds mixed with 1.2s tactile detail inserts) |
| **Cuts Per Minute (CPM)** | 12 to 20 cuts/min |
| **Tempo / BPM Range** | 72 to 104 BPM (warm indie, acoustic piano, ambient guitar, or live jazz) |
| **Integrated Loudness** | -14.5 LUFS |
| **True Peak Ceiling** | <= -1.5 dBTP |
| **Loudness Range (LRA)** | 7.5 to 11.0 LU |
| **Beat / Rhythm Alignment** | 60 to 75% (emotional phrase and swell sync; ignore phantom beats on calm passages) |
| **LUT Preset** | `kodak2383_warm` |

### Color Palette
- **Background:** `#161412`
- **Surface:** `#24201C`
- **Primary Text:** `#F3ECE0`
- **Accent:** `#D97A4A`
- **Secondary Accent:** `#6B8E8A`
- **Color Notes:** Kodak 2383 D60 warmth: lifted milky-charcoal shadows, creamy rolled highlights, rich warm skin, subtle teal-cyan shadow coolness.

---

## 2. How It Is Achieved (Production Recipe)

1. Sequence shots using 5-shot visual storytelling (wide place-setter, medium human action, tight hands/texture macro, over-the-shoulder perspective, quiet reaction/sky hold).
2. Color-manage camera footage cleanly, apply kodak2383_warm 3D .cube LUT, and finish with subtle highlight-only halation plus split luma/chroma 35mm grain.
3. Layer real location ambience (wind, cafe murmur, footsteps) with 0.5 to 1.0s L-cuts across scene changes so transitions breathe naturally.
4. Score with an unused organic acoustic or ambient track and cut on musical phrases rather than forcing frantic 8th-note edits.
5. Use small, understated Fraunces serif titles and cinema-style 4 to 6 word subtitles only where narration needs support.

---

## 3. Caption & Typography Spec

- **Headline Font:** Fraunces (400 Regular italic serif titles, 400 Regular quiet subtitles)
- **Body Font:** DM Sans
- **Mono / Accent Font:** IBM Plex Mono
- **Casing:** lowercase or Sentence case editorial titles
- **Typography Notes:** Small, understated film-festival typography with generous breathing room; never shout with huge bold sans-serif text.

### Caption Look
- **Captions Enabled by Default:** Yes
- **Font / Weight / Size (1080p):** DM Sans, 400, 36 px
- **Base / Highlight Color:** `#F3ECE0` / `#F3ECE0`
- **Letter Spacing / Line Height:** `0.01em` / `1.28`
- **Shadow:** `0 2px 8px rgba(0,0,0,0.65)`
- **Alignment & Safe Zone:** center, 88% (16:9) or 74% (9:16)
- **Grouping & Pause Break:** 4 to 6 words (calm cinema subtitle cadence); break on pauses >= 200 ms
- **Exit Behavior:** Soft 3-frame opacity dissolve on phrase end

---

## 4. Motion & Transitions

- **Arrival Easing:** `Natural optical handheld drift or gentle 1.0 -> 1.03 slow push over 4 seconds`
- **Exit Easing:** `Clean hard cut or occasional 8-frame organic film-burn/dissolve on time jumps`
- **Element Overlap:** 20% gentle L-cut audio overlaps across scene changes
- **Landed State:** Organic filmed motion only; text stays dead still
- **Motion Blur:** Natural 180-degree shutter motion blur (1/48s at 24 fps)
- **Signature Transitions:**
  - Hard cut on emotional musical swell or natural subject movement
  - L-cut letting location ambience (rain, cafe chatter, wind) carry 0.5 to 1.2s over the next shot
  - Rare 10-frame cross-dissolve strictly to signal passage of hours or days

---

## 5. Audio & Foley Recipe

- **Dialogue Target:** -15.0 LUFS intimate voiceover if present
- **Music Bed Under VO:** -14 to -18 dB under soft narration, -4 dB in open visual passages
- **SFX Headroom Over Bed:** Location ambience sits naturally at -20 to -16 dB (never muted)
- **Pre-Drop Silence Notch:** 0 ms
- **Transient Alignment:** Ignore rigid beat grids on quiet passages; cut on melodic swells and human micro-moments
- **Real Foley Families:** real room/street/nature ambience, subtle coffee/footstep/fabric foley, gentle 35mm film leader texture

---

## 6. Recommended Skills

- `skills/cinematic-color-grading-and-film-emulation/SKILL.md`
- `skills/film-halation-tactile-texture-finishing/SKILL.md`
- `skills/cinematic-b-roll-and-product-macro-storytelling/SKILL.md`
- `skills/emotional-pacing-and-comedic-timing/SKILL.md`
- `skills/cinematic-sound-design-and-foley-mixing/SKILL.md`

---

## 7. Anti-Slop Checklist

- [ ] Never slap heavy orange-and-teal LUTs or fake VHS scanlines onto clean footage; use restrained Kodak 2383 highlight roll-off.
- [ ] Apply subtle red-orange halation strictly to bright specular edges (> 85% luma) rather than blooming the whole image.
- [ ] Keep real location ambience alive underneath the music so the world feels inhabited and human.
- [ ] Allow 3 to 5 second holds on genuinely beautiful frames instead of over-cutting to a mechanical TikTok timer.

---

## 8. 1-Line Invocation

**With your AI assistant (Claude Code, Cursor, Codex, Grok Bot):**
> "Edit my travel footage in ./trip_clips using the 35mm-film-lifestyle-diary style card: 24 fps, kodak2383_warm LUT + subtle halation/grain, natural ambience L-cuts, and unhurried emotional pacing."

**From the terminal:**
```bash
python3 scripts/run_pipeline.py --clips ./trip_clips --aspect 16:9 --fps 24 --lut-preset kodak2383_warm --target-lufs -14.5 --title "late autumn" --subtitle "lagos, 2026" --out-dir ./out_35mm_diary
```

---

## Refinement Log

- *2026-12-26:* Initial verified preset created from studio craft measurements. Add dated general rules here whenever user review feedback refines this look.
