# Style Card: Tech Hype Montage (`tech-hype-montage`)

**Category:** Music-Driven Montage
**Aspect Ratios:** 16:9, 9:16 | **Frame Rate:** 24 fps CFR

High-energy 15-clip hardware and builder montage with accelerating beat-locked cuts, dark studio grade, and dynamic foley sub-drop.

---

## 1. Measured Targets (Quantitative DNA)

| Metric | Target |
|---|---|
| **Average Shot Length (ASL)** | 0.91s avg (accelerating 1.30s hook down to 0.45s rapid-fire climax) |
| **Cuts Per Minute (CPM)** | 62 to 70 cuts/min |
| **Tempo / BPM Range** | 128 to 142 BPM (verified benchmark: 136.0 BPM) |
| **Integrated Loudness** | -14.9 LUFS |
| **True Peak Ceiling** | <= -1.5 dBTP |
| **Loudness Range (LRA)** | 4.4 to 6.5 LU |
| **Beat / Rhythm Alignment** | 95 to 100% (within +-25 ms on 8th/quarter grid) |
| **LUT Preset** | `dark_minimal_ui` |

### Color Palette
- **Background:** `#0B0C10`
- **Surface:** `#15171F`
- **Primary Text:** `#F4F3EF`
- **Accent:** `#E8A23A`
- **Secondary Accent:** `#8E9AAF`
- **Color Notes:** Deep obsidian shadows with clean neutral skin and warm amber highlights; never crush blacks past 5% IRE.

---

## 2. How It Is Achieved (Production Recipe)

1. Select 12 to 18 distinct real filmed tech, studio, and hardware clips with varied focal lengths (wide establishing, medium hands-on-craft, macro lens/keyboard/screen details).
2. Detect tempo and compute beat timestamps directly from beat index (t = t0 + i * 60 / BPM) to keep 0-frame drift across the full sequence.
3. Shape the cut-length curve in three phases: 1.2 to 1.4s establishing hook shots, 0.7 to 0.9s mid-body build, and 0.45s rapid-fire climax hits.
4. Cut the music bed completely for 150 ms right before the climax shot, drop a real 60 Hz sub-drop on the downbeat, and land a clean two-line closing card with a mechanical lock foley hit.
5. Unify mixed camera sources with the dark_minimal_ui 3D .cube LUT plus subtle organic film grain, then verify 8/8 gates in audit_master.py.

---

## 3. Caption & Typography Spec

- **Headline Font:** Space Grotesk (700 Bold headline, 500 Medium subhead)
- **Body Font:** Plus Jakarta Sans
- **Mono / Accent Font:** IBM Plex Mono
- **Casing:** UPPERCASE closing card, Title Case lower-thirds
- **Typography Notes:** Tight -0.02em tracking on closing statement; zero outline strokes or drop-shadow neon glows.

### Caption Look
- **Captions Enabled by Default:** No (title cards only unless VO is added)
- **Font / Weight / Size (1080p):** Space Grotesk, 700, 54 px
- **Base / Highlight Color:** `#F4F3EF` / `#E8A23A`
- **Letter Spacing / Line Height:** `-0.02em` / `1.08`
- **Shadow:** `0 4px 18px rgba(0,0,0,0.45)`
- **Alignment & Safe Zone:** center, 50% (closing title card only; footage stays clean)
- **Grouping & Pause Break:** 2 to 4 words on title beats; break on pauses >= 150 ms
- **Exit Behavior:** Hard cut on next beat transient; landed titles stay dead still

---

## 4. Motion & Transitions

- **Arrival Easing:** `cubic-bezier(0.16, 1, 0.3, 1) long-tailed ease-out`
- **Exit Easing:** `cubic-bezier(0.7, 0, 0.84, 0) 45% faster accelerating exit`
- **Element Overlap:** 35 to 45% between staggered title lines
- **Landed State:** Dead still once settled (zero idle floating or pulsing loops)
- **Motion Blur:** 6 to 12 px on title arrival, 0 px on static footage cuts
- **Signature Transitions:**
  - Hard cut locked to index-calculated beat grid (zero stacked frame drift)
  - 150 ms dead-silence pre-drop notch before climax shot
  - 3-frame 40% brightness dip cut into final brand card

---

## 5. Audio & Foley Recipe

- **Dialogue Target:** N/A (music and foley driven; optional brief VO at -14 LUFS)
- **Music Bed Under VO:** 0 dB full bed (ducked -12 dB if VO enters)
- **SFX Headroom Over Bed:** +3 to +5 dB above music bed on primary transients
- **Pre-Drop Silence Notch:** 150 ms
- **Transient Alignment:** Align impacts and clicks on first strong transient; align risers by arrival peak
- **Real Foley Families:** organic whooshes, pre-drop tension risers, mechanical clicks, 60 Hz sub-drops, warm low-end impacts

---

## 6. Recommended Skills

- `skills/adaptive-audio-visual-rhythm-and-beat-sync-director/SKILL.md`
- `skills/beat-sync-velocity-and-speed-ramps/SKILL.md`
- `skills/cinematic-sound-design-and-foley-mixing/SKILL.md`
- `skills/cinematic-color-grading-and-film-emulation/SKILL.md`
- `skills/visual-storyboard-pre-render-qa-gate/SKILL.md`

---

## 7. Anti-Slop Checklist

- [ ] Use 100% real filmed HD/4K footage (zero generic stock CGI or synthetic neon HUD overlays).
- [ ] Calculate every beat timestamp from beat index rather than summing rounded intervals so 32+ beats never drift.
- [ ] Preserve real dynamic range (LRA >= 4.4 LU) instead of brickwall-limiting the mix flat.
- [ ] Never reuse a music track from a previous edit; pull an unused BPM-matched bed from the asset library.

---

## 8. 1-Line Invocation

**With your AI assistant (Claude Code, Cursor, Codex, Grok Bot):**
> "Edit the clips in ./my_clips using the tech-hype-montage style card: 136 BPM accelerating beat-locked montage, dark_minimal_ui LUT, 150 ms pre-drop silence notch + sub-drop, and export editable .otio/.fcpxml timelines."

**From the terminal:**
```bash
python3 scripts/run_pipeline.py --clips ./my_clips --aspect 16:9 --fps 24 --lut-preset dark_minimal_ui --target-lufs -14.0 --max-duration 15 --title "BUILD FAST." --subtitle "VIDEO EDIT LAB" --out-dir ./out_tech_hype
```

---

## Refinement Log

- *2026-12-26:* Initial verified preset created from studio craft measurements. Add dated general rules here whenever user review feedback refines this look.
