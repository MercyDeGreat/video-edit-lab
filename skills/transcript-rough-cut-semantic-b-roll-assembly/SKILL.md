---
name: Transcript Rough-Cut & Semantic B-Roll Assembly
description: Named "Transcript Rough-Cut & Semantic B-Roll Assembly". Use when ingesting 15 to 120+ minutes of raw A-roll, multi-cam interviews, podcasts, or unorganized B-roll folders to produce a tight narrative paper edit, prune retakes and dead air, match semantic B-roll, and assemble a verified rough cut.
---

## When to use
Use this skill at the start of any long-form YouTube video, documentary, talking-head tutorial, interview, or multi-cam shoot where raw footage must be distilled into a structured story before polish, motion graphics, or grading begins.

## End-to-End 5-Stage Assembly Pipeline

### Stage 1: Media Ingest, Proxy & Shot-Boundary Indexing
1. **Probe Everything First:** Extract codec, resolution, CFR/VFR status, audio channels, and duration via `ffprobe`. Transcode any VFR phone/screen capture to CFR before timestamping.
2. **A-Roll Word-Level Transcription & Diarization:** Run **WhisperX** (forced wav2vec2 alignment + pyannote speaker diarization) on every A-roll and multi-cam file to produce exact word-level start/end timestamps (accurate to ~20 to 40 ms) and speaker labels (`SPEAKER_00`, `SPEAKER_01`).
3. **B-Roll Shot-Boundary Detection:** Run **PySceneDetect** (ContentDetector / AdaptiveDetector) or **TransNetV2** on all B-roll reels to split long raw clips into clean individual shots with exact in/out timecodes.
4. **Semantic Shot Indexing:** Pull 1 to 3 representative keyframes per B-roll shot (avoiding motion-blurred first/last frames) and embed them with **SigLIP** or **CLIP** (plus optional short visual captions) into a local searchable shot index.

### Stage 2: Intelligent Retake, False-Start & Silence Pruning
Never use blind threshold silence cutting on human storytelling. Classify every gap and repetition before cutting:
1. **Retake / False-Start Collapse:** Detect consecutive repeated phrases (high n-gram / fuzzy similarity within a 20-second window). Default to keeping the **final clean delivery** (highest energy, complete sentence, zero stumble) while flagging earlier takes as `[RETAKE_CUT]`.
2. **Filler & Stutter Removal:** Identify isolated `um`, `uh`, `like`, and mouth clicks that sit outside natural emotional emphasis. Keep brief comedic pauses, laughs, and deliberate dramatic beats (250 to 600 ms) so the speaker still sounds human.
3. **Pacing Target by Format:**
   - **Short-form / High-retention YouTube:** Trim dead air above 250 ms; leave 60 to 120 ms breath room before new sentences.
   - **Documentary / Interview / Emotional story:** Preserve 350 to 800 ms reflective pauses after heavyweight statements.

### Stage 3: Mandatory Human-Approved Paper Edit (Review Gate)
Before rendering or cutting pixels, generate a clean **Paper Edit Cut List** (Markdown + JSON) for quick review:
- Group selected soundbites into **Hook (0 to 15 s)**, **Setup**, **Core Beats / Acts**, and **Payoff / CTA**.
- Show kept lines in plain text, pruned retakes in strike-through or collapsible logs, and flag any strong soundbite from later in the interview that should be promoted to the opening cold open.
- Include exact source filename, timecode in/out, speaker ID, and cumulative running time.

### Stage 4: Semantic B-Roll Matching & Multi-Cam Switching
1. **A-Roll Claim to Visual Proof Mapping:** For every concrete noun, action, tool, location, or emotional shift in the kept A-roll transcript, query the SigLIP/CLIP B-roll index for top-3 candidate shots.
2. **Editorial Selection Rules (No Literal Wallpaper):**
   - Prefer **action and proof shots** over generic stock metaphors.
   - Never reuse the exact same B-roll shot twice unless intentionally structured as a callback.
   - Match shot duration to spoken rhythm: 1.8 to 3.5 s for fast explainers, 3.5 to 6.0 s for atmospheric documentary beats.
   - Apply **100 ms J-cuts** (next speaker or B-roll ambience enters slightly ahead of the picture cut) to glue transitions invisibly.
3. **Multi-Cam Switching Rules:** On 2+ camera shoots, anchor cuts to speaker changes (with a 150 to 300 ms reaction delay when cutting to the listener for authentic laughs/nods) and alternate wide/tight angles every 6 to 12 seconds on monologues to refresh visual attention.

### Stage 5: Non-Destructive Rough-Cut Output
Export the approved rough cut as:
1. An editable **`.otio` / `.fcpxml`** timeline (following the NLE Timeline Interchange skill: V1 A-roll, V2 B-roll, A1-A2 Dialogue, A5-A6 Room Tone).
2. A lightweight **720p timecode-burned review proxy MP4** with 15 to 30 ms audio crossfades at every edit point so the creator can watch the story flow before committing to grading, VFX, or final sound design.

## Pre-Flight Checklist
- [ ] All A-roll and multi-cam clips transcribed with word-level timestamps and speaker labels.
- [ ] Repeated takes collapsed to the strongest clean delivery; natural laughs and deliberate dramatic pauses preserved.
- [ ] Paper edit reviewed with exact running time and cold-open hook candidate identified.
- [ ] B-roll shots indexed by real shot boundaries (zero mid-cut flash frames) and matched semantically without repetition.
- [ ] Rough cut exported as editable OTIO/FCPXML plus a clean review proxy with zero audio pops.