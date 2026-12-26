---
name: NLE Timeline Interchange (OTIO, FCPXML, Resolve & Premiere)
description: Named "NLE Timeline Interchange (OTIO, FCPXML, Resolve & Premiere)". Use when exporting any Video Edit Lab edit plan, beat map, or rough cut into a real, non-destructive editable timeline (.otio, .fcpxml, CMX 3600 .edl, or live DaVinci Resolve / Premiere Pro MCP project) instead of a baked MP4.
---

## When to use
Use this skill whenever an editor, agency, or creator wants an editable project file they can open, tweak, grade, or finish in DaVinci Resolve, Adobe Premiere Pro, Final Cut Pro, CapCut, or Avid Media Composer. Never trap a complex edit inside a flattened FFmpeg render when an editable timeline is the real deliverable.

## Core Interchange Standard: OpenTimelineIO First
Treat **OpenTimelineIO (`.otio`)** as the canonical master timeline representation. From one verified `.otio` graph, adapt cleanly to every major NLE:
- **DaVinci Resolve Studio / Free:** Import `.otio` natively (Resolve 18.5+ supports direct OTIO import/export) or drive live via DaVinci Resolve Scripting API / `davinci-resolve-mcp`.
- **Final Cut Pro & DaVinci Resolve (legacy/universal):** Export **FCPXML v1.10 / v1.11** (`.fcpxml`) via `otio-fcpx-xml-adapter` or direct XML builder.
- **Adobe Premiere Pro:** Export **FCP7 XML (`.xml`)** or drive live via Premiere Pro CEP / UXP / MCP (`Adobe_Premiere_Pro_MCP`).
- **Color Conform / Online Finishing:** Export **CMX 3600 EDL (`.edl`)** for clean single-track picture conform with source reel names and frame-accurate timecode.

## Mandatory Timeline Architecture
Every exported timeline must follow studio track discipline so a human editor can read it in 3 seconds:

### Video Tracks
- **V1 (A-Roll / Primary Story):** Continuous narrative spine, source timecode intact, zero orphaned gaps.
- **V2 (B-Roll / Proof & Inserts):** Cutaways, screen captures, and visual proof aligned cleanly to V1 audio cues.
- **V3 (Graphics / Motion / Collages):** Lower thirds, callouts, paper cutouts, or nested compound clips.
- **V4 (Adjustment Layers / Finishing):** Global grade, halation, grain, and aspect-ratio framing guides.

### Audio Tracks (4-Stem Discipline)
- **A1-A2 (Dialogue / VO):** Mono dialogue tracks with 30 ms to 100 ms J-cut/L-cut overlaps and 15 ms crossfades at every hard cut to eliminate clicks.
- **A3-A4 (SFX & Real Foley):** Frame-locked impacts, UI clicks, paper textures, and organic whooshes.
- **A5-A6 (Ambience / Room Tone):** Continuous bed spanning cuts so silence never drops to digital zero.
- **A7-A8 (Music Bed):** Beat-aligned stereo track with volume keyframe dips (-12 to -18 dB under speech) and 150 to 350 ms pre-drop silence notches preserved as clip gaps or mute keyframes.

## Metadata, Markers, and Timecode Conformity Rules
1. **Strict Timebase Lock:** Lock every clip, timeline, and marker to one exact frame rate (`23.976`, `24.0`, `25.0`, `29.97`, or `30.0` fps). Never mix VFR (variable frame rate) phone/screen recordings into an interchange timeline; transcode VFR sources to CFR (constant frame rate) ProRes 422 LT or DNxHR SQ first.
2. **Rational Time Math:** Compute all in/out points in exact integer frames (`RationalTime(value, rate)`), never floating-point seconds, to prevent 1-frame cumulative drift across long timelines.
3. **Color-Coded Editorial Markers:**
   - **Blue:** Musical beat / downbeat grid hits.
   - **Red:** Drop / climax / pre-drop silence notch.
   - **Yellow:** Human review flag (alternate take, missing B-roll, or client approval check).
   - **Green:** Hook boundary (0 to 3 s) and chapter/act transitions.
4. **Media Path Hygiene:** Store relative or clean absolute file URIs (`file:///...`) and preserve original reel names / clip metadata so NLE relinking works in one click.

## DaVinci Resolve & Premiere Pro Live MCP Workflow
When connected to `davinci-resolve-mcp` or `Adobe_Premiere_Pro_MCP`:
1. **Read-Only Audit First:** Query current project settings (fps, resolution, color space), media pool bins, and active timeline before mutating anything.
2. **Non-Destructive Duplication:** Always duplicate the active timeline (`Timeline_v1_AI_Edit`) before making automated cuts, trims, or marker drops.
3. **Bin Organization:** Auto-sort ingested media into `01_A_ROLL`, `02_B_ROLL`, `03_AUDIO_FOLEY`, `04_MUSIC`, and `05_GRAPHICS`.
4. **Round-Trip Verification:** After writing the timeline, read back track count, total duration, clip count, and offline media count. Zero offline clips allowed before handoff.

## Hand-Edit Handback Diff (Protect Human Craft)
When a human editor tweaks an exported `.otio` / `.fcpxml` timeline manually and hands it back for another automated pass:
1. **Keep the Last Exported Version:** always retain the exact timeline the automation last exported (for example `timeline_v2_export.otio`) alongside the returned hand-edited file (`timeline_v2_handedit.otio`).
2. **Diff Clip by Clip:** compare both files per track and clip, matching clips by stable clip name or metadata ID rather than position. Record changes to timing (start, duration, trim), source in-point, text content, position/scale, speed/retime, effects/transitions, and typography (font, size, weight, color, tracking).
3. **Write a Compact Diff:** produce a short handback diff listing **up to 12 changed clips**, most significant first, one line each: `Track | Clip | Property | Exported Value -> Hand-Edited Value | Locked`. If more than 12 clips changed, summarize the rest by track and change type.
4. **Lock Manual Edits:** mark every hand-edited clip or property as locked (for example a `hand_edit_locked` metadata flag or a yellow review marker). The next AI pass must read the diff first, build on the hand-edited timeline as the new base, and never overwrite, re-time, or restyle locked edits unless the editor explicitly asks.
5. **Report Back:** tell the editor which manual changes were detected and preserved before applying any new automated changes.

## Pre-Flight Checklist
- [ ] All source clips verified as CFR (zero VFR sources in the XML/OTIO).
- [ ] Frame rate and resolution match across project header, timeline, and every clip `RationalTime`.
- [ ] Video tracks (V1 to V4) and 4-stem audio tracks (A1 to A8) cleanly separated and named.
- [ ] Every audio edit point has a short crossfade (10 to 30 ms) or J/L overlap to prevent digital pops.
- [ ] Beat markers, hook markers, and review flags embedded in the timeline.
- [ ] Exported `.otio` / `.fcpxml` validated with `otiocat` / schema check and confirmed zero missing media URIs.
- [ ] On handback, manual edits diffed (up to 12 changed clips), locked, and preserved as the base for the next automated pass.