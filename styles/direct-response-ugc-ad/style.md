# Style Card: Direct-Response UGC Ad (`direct-response-ugc-ad`)

**Category:** Performance Marketing & UGC
**Aspect Ratios:** 9:16 | **Frame Rate:** 30 fps CFR

Conversion-engineered 25 to 40s native vertical ad with a 0 to 3s pattern-interrupt hook, proof-first before/after cuts, native phone authenticity, and frictionless CTA.

---

## 1. Measured Targets (Quantitative DNA)

| Metric | Target |
|---|---|
| **Average Shot Length (ASL)** | 1.4 to 2.2s avg (0.8 to 1.2s rapid proof cuts in first 3 seconds) |
| **Cuts Per Minute (CPM)** | 28 to 42 cuts/min |
| **Tempo / BPM Range** | 105 to 125 BPM (light upbeat background groove, never overpowering voice) |
| **Integrated Loudness** | -14.0 LUFS |
| **True Peak Ceiling** | <= -1.5 dBTP |
| **Loudness Range (LRA)** | 4.5 to 6.5 LU |
| **Beat / Rhythm Alignment** | Speech-cadence led with tight 0-dead-air trim |
| **LUT Preset** | `none` |

### Color Palette
- **Background:** `#121212`
- **Surface:** `#FFFFFF`
- **Primary Text:** `#FFFFFF`
- **Accent:** `#FACC15`
- **Secondary Accent:** `#22C55E`
- **Color Notes:** Preserve authentic native smartphone exposure and natural daylight; over-graded cinema LUTs reduce UGC trust and CTR.

---

## 2. How It Is Achieved (Production Recipe)

1. Structure the 25 to 40s timeline into 4 tight beats: 0 to 3s visual + spoken pattern-interrupt hook, 3 to 12s relatable problem + instant demo, 12 to 26s tangible before/after proof, 26 to 35s clear single CTA.
2. Trim every pause longer than 150 ms with J-cuts so the speaker sounds naturally energetic without feeling sped-up or robotic.
3. Show the physical product or real screen outcome on camera every 2 to 3 seconds to back up every spoken claim.
4. Keep lighting and color native to smartphone video (lut-preset: none, clean white balance only) so the ad blends organically into the feed.
5. Place 2 to 4 word captions in the 66 to 70% vertical safe zone and run audit_master.py + mix_listen_qa.py before launch.

---

## 3. Caption & Typography Spec

- **Headline Font:** Plus Jakarta Sans (800 ExtraBold hook banner, 700 Bold captions)
- **Body Font:** DM Sans
- **Mono / Accent Font:** Space Grotesk
- **Casing:** Sentence case native social styling
- **Typography Notes:** Looks native to TikTok/Reels/Shorts feeds; clean high-contrast text without agency-corporate gloss or fake AI HUDs.

### Caption Look
- **Captions Enabled by Default:** Yes
- **Font / Weight / Size (1080p):** Plus Jakarta Sans, 700, 60 px
- **Base / Highlight Color:** `#FFFFFF` / `#FACC15`
- **Letter Spacing / Line Height:** `-0.01em` / `1.12`
- **Shadow:** `0 3px 12px rgba(0,0,0,0.8)`
- **Alignment & Safe Zone:** center, 66 to 70% height (Y 1265 to 1345 px safe zone)
- **Grouping & Pause Break:** 2 to 4 words (high-energy conversion cadence); break on pauses >= 150 ms
- **Exit Behavior:** Hard-kill exiting group; zero overlap

---

## 4. Motion & Transitions

- **Arrival Easing:** `Crisp 2-frame pop-in on proof callouts (scale 0.96 -> 1.0, zero overshoot wobble)`
- **Exit Easing:** `Hard cut on beat/clause`
- **Element Overlap:** 0%
- **Landed State:** Dead still so proof numbers and product demos are effortless to read
- **Motion Blur:** 0 px
- **Signature Transitions:**
  - Hard cut directly into visual proof within frame 1 to 15
  - Split-screen or wipe before-and-after proof cut at 4 to 8 seconds
  - Tight J-cut trimming every breath > 150 ms to keep momentum high

---

## 5. Audio & Foley Recipe

- **Dialogue Target:** -14.0 LUFS upfront crisp vocal presence (+2 dB @ 3.5 kHz clarity)
- **Music Bed Under VO:** -20 to -24 dB subtle upbeat bed
- **SFX Headroom Over Bed:** +2 to +4 dB clean tactile pop/whoosh only on before/after proof reveals
- **Pre-Drop Silence Notch:** 0 ms
- **Transient Alignment:** Frame-1 audio starts at 0.00s (zero silent lead-in)
- **Real Foley Families:** real product handling foley (unboxing, clicks, pours), subtle transition whooshes, soft tactile pop

---

## 6. Recommended Skills

- `skills/direct-response-ugc-and-vsl-conversion-editing/SKILL.md`
- `skills/first-3-second-viral-hook-architect/SKILL.md`
- `skills/before-and-after-proof-cuts/SKILL.md`
- `skills/speech-j-cut-and-silence-trim-pacing/SKILL.md`
- `skills/visual-storyboard-pre-render-qa-gate/SKILL.md`

---

## 7. Anti-Slop Checklist

- [ ] Frame 1 must never be empty or black; open on visual action, product in hand, or an immediate proof contrast.
- [ ] Do not apply heavy cinema LUTs or fake AI neon borders that scream 'ad' and trigger instant scroll-past.
- [ ] Keep all hook text and captions readable at 360 px phone width and clear of bottom/right platform UI.
- [ ] Never fabricate fake reviews, fake metrics, or misleading before/after frames; use real product proof.

---

## 8. 1-Line Invocation

**With your AI assistant (Claude Code, Cursor, Codex, Grok Bot):**
> "Edit my raw UGC clips in ./ugc_takes using the direct-response-ugc-ad style card: 30s 9:16 native vertical ad, 0-3s visual proof hook, tight zero-dead-air J-cuts, before/after proof demo, and safe-zone captions."

**From the terminal:**
```bash
python3 scripts/run_pipeline.py --clips ./ugc_takes --aspect 9:16 --fps 30 --lut-preset none --target-lufs -14.0 --max-duration 35 --out-dir ./out_ugc_ad
```

---

## Refinement Log

- *2026-12-26:* Initial verified preset created from studio craft measurements. Add dated general rules here whenever user review feedback refines this look.
