---
name: cinematic-color-grading-and-film-emulation
description: Named "Cinematic Color Grading & Film Emulation". Use when managing real camera LOG footage (S-Log3, C-Log3, Apple Log, V-Log, ARRI LogC4), working in ACEScct or DaVinci Wide Gamut, verifying exposure and skin tones on Waveform and Vectorscope (123-degree line), building 3D .cube LUTs, and applying zero-plugin Kodak Vision3 halation, split luma/chroma grain, and optical finishing.
---

## When to use
Use this skill whenever footage needs studio-grade color management, multi-camera matching (e.g., Sony + iPhone Apple Log + drone), protected human skin tones, narrative color-block arcs, custom 3D `.cube` LUT creation, or organic photochemical film emulation.

## Stage 1: Proper Color Management Pipeline (Never Grade Raw LOG by Eye)
Always separate **technical color-space conversion** from **creative look development**:
1. **Identify Source Input Color Space & Gamma:**
   - Sony: `S-Gamut3.Cine / S-Log3`
   - Canon: `Cinema Gamut / C-Log2` or `C-Log3`
   - Apple iPhone Pro: `Rec.2020 / Apple Log`
   - Panasonic: `V-Gamut / V-Log`
   - ARRI: `ARRI Wide Gamut 4 / LogC4`
   - DJI Drone: `D-Gamut / D-Log M`
   - Standard Consumer / Screen Captures: `Rec.709 / Gamma 2.4`
2. **Choose a Wide Working Space:** Work inside **DaVinci Wide Gamut / Intermediate (DWG)** or **ACEScct** (via **OpenColorIO / OCIO** in Resolve, Nuke, Blender, or FFmpeg `libplacebo` / `lut3d`). Never crush highlights or clip gamut early inside a narrow Rec.709 working node.
3. **Output Display Transform (ODT):** Convert cleanly at the final node to `Rec.709 (Gamma 2.4)` for web/YouTube/TikTok (tag NCLC `1-1-1` or `1-2-1` properly so macOS/iOS QuickTime gamma shift never washes out blacks).

## Stage 2: Scope-Verified Primary Balance & Multi-Cam Matching
Never trust your eyes alone on an uncalibrated screen. Verify every hero shot on scopes:
1. **Luma Waveform (Exposure & Contrast):**
   - Deep shadows / black floor: **5 to 12 IRE** (avoid crushing to 0 IRE unless intentional silhouette).
   - Middle gray (18% card / neutral concrete): **38 to 45 IRE**.
   - Human skin tones (key side): **50 to 70 IRE** depending on complexion; never clip highlights on foreheads or cheeks.
   - Specular highlights: soft roll-off below **95 to 98 IRE**.
2. **RGB Parade (White Balance):** Align neutral whites, grays, and blacks across R, G, and B channels before adding any creative warmth or teal tint. Match secondary B-cameras to the hero A-camera here.
3. **Vectorscope (Skin-Tone Protection):**
   - Lock all human skin tones (regardless of ethnicity) tightly along the **Skin-Tone Indicator Line at ~123 degrees** (between Red and Yellow).
   - Keep skin saturation natural (roughly 20% to 35% of the vectorscope radius); isolate skin via Hue-vs-Hue and Hue-vs-Sat or a gentle qualifier before pushing stylized shadow/highlight splits.

## Stage 3: Fixed Node / Adjustment Tree Architecture
Keep grading modular and repeatable across an entire project:
1. **Node 01 (Noise Reduction):** Temporal NR (mild, before color transforms so grain is not amplified).
2. **Node 02 (CST In):** Camera LOG -> Working Space (DWG / ACEScct).
3. **Node 03 (Exposure & Contrast):** Primaries, pivot, shadow/highlight roll-off.
4. **Node 04 (White Balance & Multi-Cam Match):** Offset / Temp / Tint.
5. **Node 05 (Skin Tone Isolation / Secondaries):** Protect 123-degree line, tame distracting neon background colors.
6. **Node 06 (Creative Look / Split-Toning / Color-Block Arc):** Subtle shadow/highlight color separation (e.g., warm golden key + cool muted slate shadows) tied to story acts.
7. **Node 07 (CST Out / Film Print Emulation):** Working Space -> Rec.709 (e.g., Kodak 2383 PFE curve with soft highlight compression).
8. **Node 08 (Optical Finishing):** Halation, gentle bloom, and split luma/chroma film grain.

## Stage 4: Zero-Plugin Photochemical Film Emulation & 3D `.cube` LUTs
- **Kodak Vision3 Red-Orange Halation:** Extract bright luminance peaks above 85 IRE -> blur red channel heavily (radius 18 to 35 px at 1080p) and green channel lightly (radius 6 to 10 px, 35% gain) -> blend back over the plate via **Screen** at 10% to 22% opacity (strictly in planar RGB `format=gbrp` in FFmpeg so YUV never introduces magenta tint). Keep it subtle so high-contrast edges glow organically rather than bleeding neon red.
- **Split Luma/Chroma Grain:** Apply fine organic 35mm-style luminance grain concentrated in midtones (rolled off in pure blacks and peak whites) with minimal low-frequency chroma noise. Never slap uniform digital static over the frame.
- **3D `.cube` LUT Creation & QA:** Export creative looks as **33x33x33** (or 65x65x65 for finishing) `.cube` LUTs with `DOMAIN_MIN 0.0 0.0 0.0` and `DOMAIN_MAX 1.0 1.0 1.0`. Always stress-test a new LUT on a smooth color gradient ramp to verify zero banding, clipping, or hue inversions.

## Pre-Flight Checklist
- [ ] Source camera LOG profiles identified and converted cleanly through DWG or ACEScct (zero raw LOG graded by eye).
- [ ] Waveform confirms clean black floor (5 to 12 IRE), rolled-off highlights (<98 IRE), and balanced RGB Parade on neutrals.
- [ ] Vectorscope confirms all skin tones sit cleanly on the 123-degree line with natural saturation.
- [ ] Color-block arc shifts intentionally across story beats without jarring shot-to-shot jumps.
- [ ] Halation and grain are organic and invisible at normal viewing distance (zero heavy filter look).
- [ ] Export color tags (`Rec.709 / bt709`) verified so web browsers and iOS/macOS render identical contrast.