---
name: "Cinematic Color Grading & Film Emulation"
description: "Use when balancing multi-camera footage, protecting natural skin tones, designing color-block story arcs, or applying tasteful 16mm/35mm film emulation."
---

## When to use
Use this skill whenever footage needs cohesive visual polish, multi-camera matching, mood-driven color storytelling, or tactile film character—whether grading log/RAW camera clips in DaVinci Resolve/Premiere or Rec.709 phone footage in CapCut.

## Technique Families
- **F-COLOR-BLOCK-ARC** — Assigning distinct color temperatures/palettes to each story chapter so energy shifts visually.
- **F-ACCENT-COLOR-GRADE** — Subtle desaturation of surroundings while preserving one signature accent color shared by subject and graphics.
- **F-DRIP-MELT-RELIGHT** — Shifting lighting temperature and contrast across matched framing to signify time or mood transitions.

## Key Techniques
- **3-Stage Node / Adjustment Order (Never Skip Stage 1):**
  1. **Primary Balance (Shot-to-Shot Match):** Correct exposure, white balance, and black/white points *per clip* first. On a Waveform monitor, anchor true shadows at `5–10 IRE` (never crushed flat at `0`), midtones/skin at `55–70 IRE` (light-medium skin) or `35–55 IRE` (darker skin), and highlights below `95 IRE` with soft roll-off.
  2. **Look / Creative Grade (Shared Adjustment Layer):** Apply your creative LUT or color curve at **`25%–55%` intensity** (rarely 100%) on top of balanced shots so the look enhances rather than destroys exposure.
  3. **Texture & Finish:** Add subtle sharpening (`+5 to +12` on midtone detail only), film grain, and vignette last.
- **Skin-Tone Protection (The I-Line Rule):**
  - Open the Vectorscope and verify human skin sits cleanly along the **Skin-Tone / I-Line** (between red and yellow).
  - When pushing cool cyan/teal shadows (`-8` to `-15` blue/cyan in Lift/Shadows), counter-balance midtones/highlights slightly warm (`+4` to `+8` in Gamma/Gain) or use an HSL qualifier to isolate skin hues (`15°–35°`) so faces never turn orange or green.
- **Color-Block Storytelling Arcs:**
  - Map color temperature to narrative acts: **Problem/Tension Act** = cooler slate/desaturated (`-10` Temp, `-12` Saturation); **Discovery/Process Act** = neutral crisp clean tech (`0` Temp, crisp contrast); **Payoff/Climax Act** = warm golden highlights (`+8` Temp, `+6` Vibrance).
- **Tasteful 16mm/35mm Film Emulation:**
  - **Highlight Roll-Off:** Pull top curve point (`100%`) down gently to `94–96%` and curve the shoulder smoothly so bright windows/lamps glow softly instead of clipping harsh digital white.
  - **Halation:** Add subtle red-orange glow (`radius 8–18 px`, `opacity 8–15%`) strictly on specular highlights above `85 IRE`.
  - **Fine Grain:** Apply fine 35mm monochromatic grain (`size 0.25–0.35`, `strength 10–18%`) to unify mixed cameras and hide compression banding.
  - **Lifted Matte Blacks (Optional):** Lift shadow floor slightly to `6–8 IRE` for editorial/documentary looks; keep `3–5 IRE` for crisp modern tech/product looks.

## Retention Rules
- **Visual consistency prevents subconscious friction:** Jarring exposure or white-balance jumps between A-cam and B-roll make viewers perceive an edit as amateur within 2 seconds.
- **Preserve brand/subject readability:** Color grades should guide the eye to the subject (slightly brighter exposure + subtle `-12%` edge vignette), never bury faces in muddy shadows.
- **Match B-roll to A-cam:** Always sample A-cam's black level and highlight warmth when grading stock or secondary B-roll clips.

## Common Mistakes to Avoid
- Slapping a 100%-opacity teal-and-orange LUT onto un-balanced Rec.709 footage, clipping highlights and ruining skin tones.
- Crushing blacks to `0 IRE` so dark hair, jackets, and shadows turn into flat blocky compression artifacts on mobile screens.
- Over-sharpening talking-head footage, exaggerating skin pores and creating white halos around edges.
- Using heavy fake VHS/chromatic-aberration glitches on clean modern footage where they don't fit the story.

## Output Format
1. **Color Script & Look Sheet:** `Act/Section | Palette Hex (Shadows/Mids/Highlights/Accent) | Temp/Tint Shift | Contrast/Roll-Off Target | Texture Notes`.
2. **CapCut / DaVinci Resolve / Premiere / ffmpeg Grade Recipe:** Exact node/adjustment order, IRE targets, LUT blend percentage, skin-tone HSL guardrails, and optional `ffmpeg eq/curves/noise` command.
3. **Pre-Flight Checklist:**
   - [ ] All clips primary-balanced on Waveform before creative look applied.
   - [ ] Skin tones sit cleanly on the Vectorscope I-line across every talking shot.
   - [ ] Highlights roll off smoothly below `95 IRE`; blacks sit cleanly above `3 IRE`.
   - [ ] Grade checked on a mobile OLED screen at 50% brightness for shadow legibility.
