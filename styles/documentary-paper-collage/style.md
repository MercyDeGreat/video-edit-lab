# Style Card: Documentary Paper Collage (`documentary-paper-collage`)

**Category:** Editorial Documentary & Explainer
**Aspect Ratios:** 16:9, 9:16 | **Frame Rate:** 24 fps CFR

Johnny Harris and Vox inspired tactile explainer built from real scanned paper textures, cut-out newsprint highlighters, animated map camera pans, and organic paper/pen foley.

---

## 1. Measured Targets (Quantitative DNA)

| Metric | Target |
|---|---|
| **Average Shot Length (ASL)** | 2.4 to 4.2s avg (faster 1.0 to 1.5s archival bursts during timeline recaps) |
| **Cuts Per Minute (CPM)** | 15 to 25 cuts/min |
| **Tempo / BPM Range** | 90 to 118 BPM (percussive documentary pulse, plucked strings, or warm analog synth) |
| **Integrated Loudness** | -14.0 LUFS |
| **True Peak Ceiling** | <= -1.5 dBTP |
| **Loudness Range (LRA)** | 6.5 to 9.5 LU |
| **Beat / Rhythm Alignment** | 75 to 85% on archival flips and map pins; VO-driven elsewhere |
| **LUT Preset** | `vox_editorial` |

### Color Palette
- **Background:** `#EAE3D2`
- **Surface:** `#F6F2E8`
- **Primary Text:** `#181715`
- **Accent:** `#C83E2B`
- **Secondary Accent:** `#E8C547`
- **Color Notes:** Warm daylight newsprint base (#EAE3D2) with ink charcoal type, crimson pin/route lines, and translucent yellow highlighter accents.

---

## 2. How It Is Achieved (Production Recipe)

1. Build every explainer board on a real scanned newsprint or warm kraft paper canvas (#EAE3D2) rather than flat digital solid backgrounds.
2. Layer archival headlines, photos, and clean vector map routes with realistic multiply shadows and a 16mm film grain pass (~30% Overlay).
3. Animate map camera moves smoothly at 24 fps while stepping paper cutout appearances at a tactile 12 fps cadence to evoke physical craft.
4. Pair every physical visual action with real recorded foley from the sound catalog: paper flips for cards, felt marker strokes for yellow highlighters, and camera shutters for archival stills.
5. Grade narrator A-roll with vox_editorial LUT so live studio shots share the exact warm ink-and-paper palette as the motion graphics.

---

## 3. Caption & Typography Spec

- **Headline Font:** Newsreader (700 Bold editorial serif headlines, 500 Medium map coordinates)
- **Body Font:** Plus Jakarta Sans
- **Mono / Accent Font:** IBM Plex Mono
- **Casing:** Title Case serif headlines, UPPERCASE mono date stamps and map labels
- **Typography Notes:** Pair high-contrast editorial serifs (Newsreader or Playfair Display) with clean monospace archival stamps.

### Caption Look
- **Captions Enabled by Default:** Yes
- **Font / Weight / Size (1080p):** Plus Jakarta Sans, 600, 42 px
- **Base / Highlight Color:** `#F6F2E8` / `#E8C547`
- **Letter Spacing / Line Height:** `0em` / `1.2`
- **Shadow:** `0 2px 8px rgba(0,0,0,0.65)`
- **Alignment & Safe Zone:** center, 86% (16:9) or 70% (9:16)
- **Grouping & Pause Break:** 3 to 5 words; break on pauses >= 150 ms
- **Exit Behavior:** Clean cut synced to narrator clauses

---

## 4. Motion & Transitions

- **Arrival Easing:** `cubic-bezier(0.16, 1, 0.3, 1) tactile 12 fps stop-motion feel on paper cutouts, smooth 24 fps on map cameras`
- **Exit Easing:** `cubic-bezier(0.7, 0, 0.84, 0) crisp pull-away`
- **Element Overlap:** 30 to 40% between paper card drop and highlighter sweep
- **Landed State:** Dead still on paper cards (only subtle 12 fps texture grain boil if archival)
- **Motion Blur:** 6 to 10 px on map camera pans, 0 px on stepped cutout drops
- **Signature Transitions:**
  - Map camera pan + zoom from macro region down to pinned city
  - Layered paper cutout stack with realistic soft drop shadow (multiply blend)
  - Archival rapid-flip montage (4 to 6 frames per clipping) on historical dates

---

## 5. Audio & Foley Recipe

- **Dialogue Target:** -14.0 LUFS warm narrative VO
- **Music Bed Under VO:** -16 to -20 dB under narration, blooming to -8 dB on map transitions
- **SFX Headroom Over Bed:** +3 to +5 dB above music bed on paper tears, marker sweeps, and camera shutters
- **Pre-Drop Silence Notch:** 150 ms
- **Transient Alignment:** Sync paper-drop and shutter transients directly to cutout land frames
- **Real Foley Families:** real paper tears and page turns, felt marker highlighter strokes, typewriter/print clicks, vintage camera shutters, subtle 16mm projector texture

---

## 6. Recommended Skills

- `skills/documentary-collage-map-and-data-animation/SKILL.md`
- `skills/film-halation-tactile-texture-finishing/SKILL.md`
- `skills/cinematic-sound-design-and-foley-mixing/SKILL.md`
- `skills/long-form-youtube-retention-architecture/SKILL.md`
- `skills/visual-storyboard-pre-render-qa-gate/SKILL.md`

---

## 7. Anti-Slop Checklist

- [ ] Use real photographed newsprint/kraft paper textures multiplied lightly over maps and graphics (never flat sterile white PowerPoint slides).
- [ ] Overlay genuine 16mm film grain at ~25 to 35% Overlay blend to unify archival photos, maps, and modern footage.
- [ ] Cite real dates, numbers, and source headlines cleanly in monospace; never invent fake newspaper clippings.
- [ ] Keep highlighter sweeps strictly behind text (multiply blend) so ink stays razor sharp.

---

## 8. 1-Line Invocation

**With your AI assistant (Claude Code, Cursor, Codex, Grok Bot):**
> "Turn my script and archival assets in ./doc_assets into a documentary-paper-collage explainer: warm newsprint textures, Newsreader serif titles, yellow highlighter sweeps, animated map pans, and real paper/marker foley."

**From the terminal:**
```bash
python3 scripts/run_pipeline.py --clips ./doc_assets --aspect 16:9 --fps 24 --lut-preset vox_editorial --target-lufs -14.0 --title "HOW IT HAPPENED" --subtitle "ARCHIVE 1998-2026" --out-dir ./out_doc_collage
```

---

## Refinement Log

- *2026-12-26:* Initial verified preset created from studio craft measurements. Add dated general rules here whenever user review feedback refines this look.
