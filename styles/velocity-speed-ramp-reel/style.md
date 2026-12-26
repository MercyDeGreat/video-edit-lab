# Style Card: Velocity Speed-Ramp Reel (`velocity-speed-ramp-reel`)

**Category:** Automotive, Sports & Action
**Aspect Ratios:** 9:16, 16:9 | **Frame Rate:** 60 fps CFR

Beat-locked 9:16 velocity montage built from 60/120 fps action footage with smooth 300% -> 40% speed curves, optical-flow slow-mo, and directional match cuts.

---

## 1. Measured Targets (Quantitative DNA)

| Metric | Target |
|---|---|
| **Average Shot Length (ASL)** | 0.75 to 1.40s avg (speed curves carry internal beat hits) |
| **Cuts Per Minute (CPM)** | 42 to 75 cuts/min |
| **Tempo / BPM Range** | 120 to 150 BPM (phonk, trap, electronic bass, or percussive hip-hop) |
| **Integrated Loudness** | -14.0 LUFS |
| **True Peak Ceiling** | <= -1.5 dBTP |
| **Loudness Range (LRA)** | 5.5 to 8.0 LU |
| **Beat / Rhythm Alignment** | 95 to 100% (speed trough lands exactly on snare/bass hit) |
| **LUT Preset** | `dark_minimal_ui` |

### Color Palette
- **Background:** `#090A0D`
- **Surface:** `#14161D`
- **Primary Text:** `#F4F4F5`
- **Accent:** `#FF5A1F`
- **Secondary Accent:** `#71717A`
- **Color Notes:** High-microcontrast metallic sheen with deep asphalt blacks and rich tail-light/ember warm accents.

---

## 2. How It Is Achieved (Production Recipe)

1. Ingest 60 fps or 120 fps action footage (rolling wheels, tracking pans, orbit walk-arounds) and map exact beat timestamps from beat index.
2. Build smooth S-curve speed ramps inside each clip: accelerate to 300 to 450% into the cut, drop smoothly to 40% slow motion right on the downbeat, and ramp back out at peak motion.
3. Connect consecutive shots by matching camera travel direction (left-to-right into left-to-right) or cutting behind a passing foreground object.
4. Layer real footage nat sound (engine revs, footsteps, impacts) with directional whip whooshes and a 180 ms pre-drop silence notch before the main chorus hit.
5. Master to -14.0 LUFS with >= 5.5 LU dynamic range so the bass drop punches cleanly without distorting on phone speakers.

---

## 3. Caption & Typography Spec

- **Headline Font:** Archivo Black (900 Black display opener, 600 SemiBold spec callout)
- **Body Font:** Space Grotesk
- **Mono / Accent Font:** IBM Plex Mono
- **Casing:** UPPERCASE punchy single-word or 2-word opener
- **Typography Notes:** Keep typography ultra-minimal (1 opener frame or end stamp); let raw motion and speed curves own the frame.

### Caption Look
- **Captions Enabled by Default:** No (title cards only unless VO is added)
- **Font / Weight / Size (1080p):** Archivo Black, 900, 74 px
- **Base / Highlight Color:** `#F4F4F5` / `#FF5A1F`
- **Letter Spacing / Line Height:** `-0.02em` / `0.98`
- **Shadow:** `0 4px 16px rgba(0,0,0,0.6)`
- **Alignment & Safe Zone:** center, 50% (brief beat-hit title flash only)
- **Grouping & Pause Break:** 1 to 2 words max; break on pauses >= 150 ms
- **Exit Behavior:** Hard cut on beat transient

---

## 4. Motion & Transitions

- **Arrival Easing:** `S-curve velocity ramp: 300 to 500% fast approach easing smoothly into 40% slow-mo trough on the beat`
- **Exit Easing:** `Accelerate back to 350% across the final 6 frames into the next directional cut`
- **Element Overlap:** 0% (cuts happen at peak camera velocity)
- **Landed State:** Silky 40% slow-motion hero hold during the beat trough
- **Motion Blur:** 15 to 20 px directional motion blur during 300%+ ramp peaks
- **Signature Transitions:**
  - Match-on-action directional cut at peak whip velocity
  - Foreground wipe / pillar mask pass-through transition
  - 1-frame subtle exposure punch (+0.35 EV decay over 4 frames) on major bass drops

---

## 5. Audio & Foley Recipe

- **Dialogue Target:** N/A (engine/action nat-sound + music + foley)
- **Music Bed Under VO:** Full music bed with sidechained notch for real engine rev / impact hits
- **SFX Headroom Over Bed:** +3 to +6 dB on whip whooshes, exhaust pops, and 60 Hz sub-drops
- **Pre-Drop Silence Notch:** 180 ms
- **Transient Alignment:** Start fast speed-ramp approach 80 to 160 ms before the beat so the 40% slow-motion trough lands dead-on the hit
- **Real Foley Families:** real engine/tire/sport nat sound, directional whip whooshes, metal/mechanical latches, 60 Hz sub-drops, tension risers

---

## 6. Recommended Skills

- `skills/beat-sync-velocity-and-speed-ramps/SKILL.md`
- `skills/seamless-masking-and-match-cuts/SKILL.md`
- `skills/adaptive-audio-visual-rhythm-and-beat-sync-director/SKILL.md`
- `skills/cinematic-sound-design-and-foley-mixing/SKILL.md`
- `skills/seamless-loop-and-end-card-retention-engineering/SKILL.md`

---

## 7. Anti-Slop Checklist

- [ ] Source 60 fps or 120 fps clips for slow-motion troughs so optical flow never creates warped jelly artifacts.
- [ ] Preserve real location nat sound (engine revs, shoe squeaks, wind) layered under the track rather than muting the footage completely.
- [ ] Skip cheap preset glitch/RGB-split transitions; earn energy from real camera movement and velocity S-curves.
- [ ] Engineer the final whip-out frame to match the opening frame for a clean seamless short-form loop.

---

## 8. 1-Line Invocation

**With your AI assistant (Claude Code, Cursor, Codex, Grok Bot):**
> "Cut my 60 fps clips in ./action_clips using the velocity-speed-ramp-reel style card: 9:16 60 fps, beat-locked 300% -> 40% speed curves, directional match cuts, 180 ms pre-drop notch, and seamless loop ending."

**From the terminal:**
```bash
python3 scripts/run_pipeline.py --clips ./action_clips --aspect 9:16 --fps 60 --lut-preset dark_minimal_ui --target-lufs -14.0 --max-duration 18 --out-dir ./out_velocity_reel
```

---

## Refinement Log

- *2026-12-26:* Initial verified preset created from studio craft measurements. Add dated general rules here whenever user review feedback refines this look.
