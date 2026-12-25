# Video Edit Lab: Executable CLI Scripts Toolkit

Five deterministic Python CLI tools built by Video Edit Lab (`@MercyDeGreat`) to pair the 32 editorial skills with real, repeatable post-production execution: reference analysis, editable NLE timeline interchange, transcript rough cuts, automated post-render QC, and 33x33x33 `.cube` 3D LUT generation.

## Setup

Requires Python 3.10+ and `ffmpeg` / `ffprobe` on `PATH`.

```bash
pip install -r scripts/requirements.txt
```

## 1. Reference Video Analyzer (`analyze_reference.py`)

Measures resolution, CFR/VFR, shot/cut boundaries (PySceneDetect with FFmpeg scene fallback), BPM/beat grid and beat-sync alignment (librosa), EBU R128 loudness (LUFS, True Peak, LRA), and recommends the exact Video Edit Lab beat-sync law.

```bash
python3 scripts/analyze_reference.py \
  --input showcase/03_beat-sync-velocity-hit-frames.mp4 \
  --out out/ref_report.json \
  --md out/ref_report.md
```

## 2. Multi-Format NLE Timeline Exporter (`export_otio.py`)

Compiles a Video Edit Lab JSON edit plan into frame-accurate, 7-track studio timelines (`V1_A_ROLL`, `V2_B_ROLL`, `V3_GRAPHICS`, `A1_DIALOGUE`, `A3_FOLEY_SFX`, `A5_AMBIENCE`, `A7_MUSIC`) with color-coded editorial markers (`BLUE` beats, `RED` drops/silence notches, `GREEN` hook/acts, `YELLOW` review).

```bash
# Generate a sample 7-track timeline JSON and export .otio, .fcpxml, and .edl
python3 scripts/export_otio.py --demo --out-dir out/nle_exports --formats otio,fcpxml,edl

# Or compile your own JSON edit plan (including cutlists from rough_cut_paper_edit.py)
python3 scripts/export_otio.py --input out/rough_cut_cutlist.json --out-dir out/nle_exports --formats otio,fcpxml,edl
```

## 3. Transcript Rough-Cut & Paper Edit Builder (`rough_cut_paper_edit.py`)

Ingests either a Whisper/WhisperX word-timestamp JSON (`--transcript`) or a raw video/audio clip (`--input`, using FFmpeg `silencedetect`), collapses repeated takes (`[RETAKE_CUT]`), trims dead air with natural J-cut/breath padding, and emits a Paper Edit Markdown, an OTIO-ready cut-list JSON, and a CMX 3600 `.edl`.

```bash
python3 scripts/rough_cut_paper_edit.py \
  --input showcase/08_talking-head-jcut-clean-captions.mp4 \
  --out-dir out/rough_cut
```

## 4. Automated Post-Render Master QC Gate (`audit_master.py`)

Checks pixel format (`yuv420p`), CFR lock, Rec.709 color tags, unintended black frames and freeze frames, and EBU R128 loudness (`-14.0 LUFS`, `<= -1.5 dBTP`, LRA), builds a labeled 12-frame QA contact sheet with safe-zone corner ticks, and exits `0` on PASS/WARN or `1` on FAIL.

```bash
python3 scripts/audit_master.py \
  --input showcase/08_talking-head-jcut-clean-captions.mp4 \
  --sheet out/qa_sheet.jpg \
  --json out/audit.json \
  --target-lufs -14.0 \
  --max-tp -1.5
```

## 5. 33x33x33 `.cube` 3D LUT Generator & Verifier (`build_lut.py`)

Generates standard `33x33x33` (`35,937` RGB triplets) `.cube` 3D LUTs (`kodak2383_warm`, `dark_minimal_ui`, `vox_editorial`, `log_to_rec709_clean`, plus custom overrides) and runs an automatic FFmpeg `lut3d` tetrahedral verification pass onto a synthetic grayscale, rainbow, and skin-tone QA ramp.

```bash
python3 scripts/build_lut.py \
  --preset kodak2383_warm \
  --size 33 \
  --out out/kodak2383_warm.cube \
  --test-ramp out/kodak2383_warm_qa.png
```
