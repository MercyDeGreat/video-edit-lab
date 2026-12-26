# Style Card: Dark Cinema Product Launch (`dark-cinema-product-launch`)

**Category:** SaaS & Software Launch Film
**Aspect Ratios:** 16:9 | **Frame Rate:** 60 fps CFR

Linear, Apple, and Stripe inspired 30 to 60s software launch film built from real 2x product captures, 3D perspective camera rigs, and tactile UI foley.

---

## 1. Measured Targets (Quantitative DNA)

| Metric | Target |
|---|---|
| **Average Shot Length (ASL)** | 2.8 to 3.6s avg (9 to 16 scenes over 30 to 50s) |
| **Cuts Per Minute (CPM)** | 17 to 22 cuts/min |
| **Tempo / BPM Range** | 105 to 124 BPM (clean electronic pulse or minimalist percussion) |
| **Integrated Loudness** | -14.0 LUFS |
| **True Peak Ceiling** | <= -1.5 dBTP |
| **Loudness Range (LRA)** | 6.0 to 9.0 LU |
| **Beat / Rhythm Alignment** | 85 to 95% on major UI state changes and scene reveals |
| **LUT Preset** | `dark_minimal_ui` |

### Color Palette
- **Background:** `#0A0A0C`
- **Surface:** `#14151A`
- **Primary Text:** `#F5F5F7`
- **Accent:** `#6E8BFF`
- **Secondary Accent:** `#A1A1AA`
- **Color Notes:** Deep obsidian stage with soft studio rim light; let the real product UI colors supply the focal contrast.

---

## 2. How It Is Achieved (Production Recipe)

1. Capture real 2x retina product states (clean demo data, zero lorem ipsum, zero messy browser chrome) before animating a single camera move.
2. Open by naming the product and core promise immediately, then bring the real interface onto an obsidian #0A0A0C stage with subtle 3D perspective tilt (6 to 14 deg).
3. Choreograph a registered cursor moving on damped spring curves into 1 to 2 hero interactions per scene, holding each landed state dead still for 1.2 to 2.0s for legibility.
4. Connect chapters with motivated transitions (zooming through a clicked button or expanding from a card) paired with real recorded UI clicks and soft air whooshes.
5. Close with a clean 2.5D pull-back and a high-contrast wordmark + URL card at 70 to 80% runtime.

---

## 3. Caption & Typography Spec

- **Headline Font:** PP Neue Montreal (600 SemiBold headlines, 400 Regular clean labels)
- **Body Font:** Plus Jakarta Sans
- **Mono / Accent Font:** JetBrains Mono
- **Casing:** Sentence case editorial headlines (Apple/Linear discipline)
- **Typography Notes:** Use the product's actual font inside UI captures; avoid generic Inter/Geist on standalone hero title cards unless it is the product's own UI font.

### Caption Look
- **Captions Enabled by Default:** No (title cards only unless VO is added)
- **Font / Weight / Size (1080p):** PP Neue Montreal, 500, 46 px
- **Base / Highlight Color:** `#F5F5F7` / `#6E8BFF`
- **Letter Spacing / Line Height:** `-0.015em` / `1.18`
- **Shadow:** `0 2px 12px rgba(0,0,0,0.4)`
- **Alignment & Safe Zone:** center, 84% (minimal optional subtitle bar when VO is present)
- **Grouping & Pause Break:** 4 to 6 words (calm editorial cadence); break on pauses >= 150 ms
- **Exit Behavior:** Clean 4-frame fade or hard cut on scene change; zero bounce

---

## 4. Motion & Transitions

- **Arrival Easing:** `cubic-bezier(0.16, 1, 0.3, 1) damped spring / long-tailed ease-out`
- **Exit Easing:** `cubic-bezier(0.7, 0, 0.84, 0) 40% faster exit`
- **Element Overlap:** 35 to 50% between UI card and headline reveals
- **Landed State:** Dead still on rested UI frames so the viewer can actually read the product
- **Motion Blur:** 8 to 14 px on 3D camera pans, 15 to 20 px on full-frame zoom transitions
- **Signature Transitions:**
  - Motivated zoom-through clicked UI button into next workspace view
  - Iris reveal expanding from a cursor click point
  - 3-frame 40% dip cut between major feature chapters

---

## 5. Audio & Foley Recipe

- **Dialogue Target:** -14.0 LUFS (optional calm founder VO; many Linear-style films run music + foley only)
- **Music Bed Under VO:** -14 dB under VO, 0 dB in instrumental feature showcases
- **SFX Headroom Over Bed:** +3 to +5 dB over bed on cursor clicks and modal reveals
- **Pre-Drop Silence Notch:** 200 ms
- **Transient Alignment:** Start camera moves 60 to 120 ms before the beat so the UI settles cleanly on the downbeat
- **Real Foley Families:** real trackpad/mouse clicks, soft glass taps, subtle air whooshes, low-end modal thuds, clean chime resolve

---

## 6. Recommended Skills

- `skills/dark-cinematic-ui-product-promo/SKILL.md`
- `skills/3d-ui-camera-choreography-motion-physics/SKILL.md`
- `skills/screen-recording-and-ui-zoom-choreography/SKILL.md`
- `skills/cinematic-sound-design-and-foley-mixing/SKILL.md`
- `skills/visual-storyboard-pre-render-qa-gate/SKILL.md`

---

## 7. Anti-Slop Checklist

- [ ] Name the product and show real 2x high-DPI UI within the first 5 to 9 seconds; never hide the product behind abstract 3D blobs.
- [ ] Keep generous negative space (35 to 45% open dark canvas) around tilted 3D UI frames.
- [ ] Never put floating/bobbing idle animations on landed product cards or titles.
- [ ] Register the cursor strictly inside the 3D UI coordinate space so clicks align pixel-for-pixel with real buttons.

---

## 8. 1-Line Invocation

**With your AI assistant (Claude Code, Cursor, Codex, Grok Bot):**
> "Create a 40-second dark-cinema-product-launch promo from my 2x product captures in ./ui_captures: obsidian #0A0A0C stage, 60 fps spring camera moves, motivated zoom-through transitions, and real UI click foley."

**From the terminal:**
```bash
python3 scripts/run_pipeline.py --clips ./ui_captures --aspect 16:9 --fps 60 --lut-preset dark_minimal_ui --target-lufs -14.0 --max-duration 45 --title "INTRODUCING V2" --subtitle "BUILT FOR SPEED" --out-dir ./out_launch
```

---

## Refinement Log

- *2026-12-26:* Initial verified preset created from studio craft measurements. Add dated general rules here whenever user review feedback refines this look.
