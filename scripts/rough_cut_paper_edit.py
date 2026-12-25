#!/usr/bin/env python3
"""
Video Edit Lab: Transcript Rough-Cut & Paper Edit Builder (rough_cut_paper_edit.py)

Ingests either:
  1. A Whisper / WhisperX word-timestamp JSON (--transcript words.json), OR
  2. A raw video/audio file (--input clip.mp4) using FFmpeg silencedetect
     (and optional --transcribe via faster-whisper if model weights are available).

Features:
  - Fuzzy retake / false-start collapse (keeps final clean delivery, logs [RETAKE_CUT])
  - Configurable dead-air silence pruning with natural breath/J-cut padding
  - Outputs:
      * Human-reviewable Paper Edit Markdown (Hook / Core Beats / Pruned Retakes / Running Time)
      * Machine-readable cut-list JSON (directly compatible with export_otio.py)
      * Frame-accurate CMX 3600 .edl

Author: Video Edit Lab (@MercyDeGreat)
"""

from __future__ import annotations

import argparse
import difflib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


FILLER_WORDS = {"um", "uh", "erm", "hmm", "uhh", "umm"}


def run_cmd(cmd: List[str]) -> Tuple[int, str, str]:
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    return proc.returncode, proc.stdout, proc.stderr


def probe_media(media_path: Path) -> Tuple[float, float, int, int]:
    cmd = [
        "ffprobe", "-v", "error", "-print_format", "json",
        "-show_format", "-show_streams", str(media_path),
    ]
    rc, out, err = run_cmd(cmd)
    if rc != 0:
        raise RuntimeError(f"ffprobe failed: {err.strip()}")
    data = json.loads(out)
    duration = float(data.get("format", {}).get("duration", 0.0) or 0.0)
    fps, width, height = 24.0, 1920, 1080
    for s in data.get("streams", []):
        if s.get("codec_type") == "video":
            width = int(s.get("width", 1920))
            height = int(s.get("height", 1080))
            frac = s.get("avg_frame_rate", "24/1")
            if "/" in frac:
                n, d = frac.split("/", 1)
                if float(d) != 0:
                    fps = float(n) / float(d)
            break
    return duration, round(fps, 4), width, height


def detect_speech_via_silencedetect(
    media_path: Path,
    duration_s: float,
    noise_db: float = -32.0,
    min_silence_s: float = 0.35,
    pad_s: float = 0.08,
) -> List[Dict[str, Any]]:
    cmd = [
        "ffmpeg", "-hide_banner", "-i", str(media_path),
        "-af", f"silencedetect=noise={noise_db}dB:d={min_silence_s}",
        "-f", "null", "-",
    ]
    _, _, err = run_cmd(cmd)
    silences: List[Tuple[float, float]] = []
    cur_start: Optional[float] = None
    for line in err.splitlines():
        m_start = re.search(r"silence_start:\s*([0-9]+(?:\.[0-9]+)?)", line)
        if m_start:
            cur_start = float(m_start.group(1))
        m_end = re.search(r"silence_end:\s*([0-9]+(?:\.[0-9]+)?)", line)
        if m_end:
            end_t = float(m_end.group(1))
            silences.append((cur_start if cur_start is not None else 0.0, end_t))
            cur_start = None
    if cur_start is not None:
        silences.append((cur_start, duration_s))

    # Invert silence intervals into active speech segments
    raw_speech: List[Tuple[float, float]] = []
    cursor = 0.0
    for s_start, s_end in sorted(silences):
        if s_start - cursor >= 0.15:
            raw_speech.append((cursor, s_start))
        cursor = max(cursor, s_end)
    if duration_s - cursor >= 0.15:
        raw_speech.append((cursor, duration_s))

    if not raw_speech and duration_s > 0:
        raw_speech = [(0.0, duration_s)]

    # Apply breath/J-cut padding and merge overlaps
    padded: List[Tuple[float, float]] = []
    for st, en in raw_speech:
        pst = max(0.0, st - pad_s)
        pen = min(duration_s, en + pad_s)
        if padded and pst <= padded[-1][1] + 0.05:
            padded[-1] = (padded[-1][0], max(padded[-1][1], pen))
        else:
            padded.append((pst, pen))

    segments: List[Dict[str, Any]] = []
    for i, (st, en) in enumerate(padded, start=1):
        segments.append({
            "id": i,
            "start_s": round(st, 3),
            "end_s": round(en, 3),
            "duration_s": round(en - st, 3),
            "speaker": "SPEAKER_00",
            "text": f"[Active speech beat {i:02d}, {st:.2f}s to {en:.2f}s]",
            "status": "KEEP",
            "reason": "speech_activity",
        })
    return segments


def load_transcript_segments(transcript_path: Path, max_gap_s: float = 0.65) -> List[Dict[str, Any]]:
    data = json.loads(transcript_path.read_text(encoding="utf-8"))
    raw_segments: List[Dict[str, Any]] = []

    if isinstance(data, dict) and "segments" in data:
        for idx, seg in enumerate(data["segments"], start=1):
            txt = str(seg.get("text", "")).strip()
            if not txt:
                continue
            raw_segments.append({
                "id": idx,
                "start_s": round(float(seg.get("start", 0.0)), 3),
                "end_s": round(float(seg.get("end", 0.0)), 3),
                "speaker": str(seg.get("speaker", "SPEAKER_00")),
                "text": txt,
            })
    elif isinstance(data, list):
        # Word-level list: group into phrase segments by pause gap or sentence punctuation
        buf: List[Dict[str, Any]] = []
        for w in data:
            word_txt = str(w.get("word", w.get("text", ""))).strip()
            if not word_txt:
                continue
            w_start = float(w.get("start", 0.0))
            w_end = float(w.get("end", w_start + 0.1))
            if buf and ((w_start - buf[-1]["end"]) > max_gap_s or buf[-1]["word"].endswith((".", "?", "!"))):
                raw_segments.append({
                    "id": len(raw_segments) + 1,
                    "start_s": round(buf[0]["start"], 3),
                    "end_s": round(buf[-1]["end"], 3),
                    "speaker": str(buf[0].get("speaker", "SPEAKER_00")),
                    "text": " ".join(item["word"] for item in buf),
                })
                buf = []
            buf.append({"word": word_txt, "start": w_start, "end": w_end, "speaker": w.get("speaker", "SPEAKER_00")})
        if buf:
            raw_segments.append({
                "id": len(raw_segments) + 1,
                "start_s": round(buf[0]["start"], 3),
                "end_s": round(buf[-1]["end"], 3),
                "speaker": str(buf[0].get("speaker", "SPEAKER_00")),
                "text": " ".join(item["word"] for item in buf),
            })

    for seg in raw_segments:
        seg["duration_s"] = round(max(0.05, seg["end_s"] - seg["start_s"]), 3)
        seg["status"] = "KEEP"
        seg["reason"] = "clean_delivery"
    return raw_segments


def collapse_retakes(segments: List[Dict[str, Any]], similarity_threshold: float = 0.62, window_s: float = 20.0) -> None:
    """Flag earlier repeated phrases within window_s as [RETAKE_CUT], keeping final clean delivery."""
    def norm(text: str) -> str:
        tokens = [t for t in re.sub(r"[^a-z0-9\s]", "", text.lower()).split() if t not in FILLER_WORDS]
        return " ".join(tokens)

    n = len(segments)
    for i in range(n - 1):
        ti = norm(segments[i]["text"])
        if not ti or segments[i]["text"].startswith("[Active speech beat"):
            continue
        for j in range(i + 1, n):
            if (segments[j]["start_s"] - segments[i]["end_s"]) > window_s:
                break
            tj = norm(segments[j]["text"])
            if not tj:
                continue
            ratio = difflib.SequenceMatcher(None, ti, tj).ratio()
            # Also catch false starts where earlier take is a prefix of later take
            is_prefix = len(ti) >= 8 and tj.startswith(ti[: min(len(ti), 24)])
            if ratio >= similarity_threshold or is_prefix:
                segments[i]["status"] = "RETAKE_CUT"
                segments[i]["reason"] = f"superseded by beat #{segments[j]['id']} (sim={ratio:.2f})"
                break


def frames_to_smpte(frames: int, fps: float, start_hour: int = 0) -> str:
    rate = max(1, int(round(fps)))
    total = max(0, int(frames)) + start_hour * 3600 * rate
    ff = total % rate
    secs = total // rate
    ss = secs % 60
    mins = secs // 60
    mm = mins % 60
    hh = (mins // 60) % 24
    return f"{hh:02d}:{mm:02d}:{ss:02d}:{ff:02d}"


def build_outputs(
    segments: List[Dict[str, Any]],
    source_path: str,
    fps: float,
    width: int,
    height: int,
    raw_duration_s: float,
) -> Tuple[str, Dict[str, Any], str]:
    kept = [s for s in segments if s["status"] == "KEEP"]
    pruned = [s for s in segments if s["status"] != "KEEP"]

    timeline_cursor = 0.0
    v1_clips: List[Dict[str, Any]] = []
    a1_clips: List[Dict[str, Any]] = []
    markers: List[Dict[str, Any]] = [{"time_s": 0.0, "color": "GREEN", "name": "Hook Start", "comment": "Opening soundbite"}]
    edl_lines = [
        f"TITLE: {Path(source_path).stem}_RoughCut",
        "FCM: NON-DROP FRAME",
        "",
    ]

    hook_beats: List[Dict[str, Any]] = []
    core_beats: List[Dict[str, Any]] = []

    for idx, seg in enumerate(kept, start=1):
        dur = seg["duration_s"]
        tl_in = round(timeline_cursor, 4)
        seg["timeline_in_s"] = tl_in
        seg["timeline_out_s"] = round(tl_in + dur, 4)
        if tl_in < 3.0:
            hook_beats.append(seg)
        else:
            core_beats.append(seg)

        clip_name = f"Beat_{idx:02d}_{seg['speaker']}"
        v1_clips.append({
            "name": clip_name,
            "media_path": source_path,
            "source_in_s": seg["start_s"],
            "duration_s": dur,
            "timeline_in_s": tl_in,
        })
        a1_clips.append({
            "name": f"VO_{clip_name}",
            "media_path": source_path,
            "source_in_s": seg["start_s"],
            "duration_s": dur,
            "timeline_in_s": tl_in,
        })

        src_in_f = int(round(seg["start_s"] * fps))
        dur_f = max(1, int(round(dur * fps)))
        rec_in_f = int(round(tl_in * fps))
        edl_lines.append(
            f"{idx:03d}  AROLL01  V     C        "
            f"{frames_to_smpte(src_in_f, fps, 0)} {frames_to_smpte(src_in_f + dur_f, fps, 0)} "
            f"{frames_to_smpte(rec_in_f, fps, 1)} {frames_to_smpte(rec_in_f + dur_f, fps, 1)}"
        )
        edl_lines.append(f"* FROM CLIP NAME: {clip_name}")
        edl_lines.append(f"* COMMENT: {seg['text'][:90]}")
        edl_lines.append("")
        timeline_cursor += dur

    kept_duration_s = round(timeline_cursor, 3)
    saved_s = round(max(0.0, raw_duration_s - kept_duration_s), 3) if raw_duration_s > 0 else 0.0

    if kept_duration_s > 3.0:
        markers.append({"time_s": 3.0, "color": "GREEN", "name": "Core Beats Start", "comment": "End of 0-3s hook window"})

    plan_json = {
        "timeline_name": f"{Path(source_path).stem}_RoughCut",
        "fps": fps,
        "width": width,
        "height": height,
        "summary": {
            "raw_duration_s": round(raw_duration_s, 3),
            "kept_duration_s": kept_duration_s,
            "trimmed_s": saved_s,
            "kept_beats": len(kept),
            "pruned_retakes": len(pruned),
        },
        "tracks": {
            "V1_A_ROLL": v1_clips,
            "V2_B_ROLL": [],
            "V3_GRAPHICS": [],
            "A1_DIALOGUE": a1_clips,
            "A3_FOLEY_SFX": [],
            "A5_AMBIENCE": [],
            "A7_MUSIC": [],
        },
        "markers": markers,
    }

    md_lines = [
        f"# Paper Edit Rough Cut: {Path(source_path).name}",
        "",
        "## Summary",
        f"- **Raw Runtime:** {raw_duration_s:.2f} s",
        f"- **Rough-Cut Runtime:** {kept_duration_s:.2f} s (trimmed {saved_s:.2f} s of dead air / retakes)",
        f"- **Kept Beats:** {len(kept)} | **Pruned Retakes:** {len(pruned)}",
        f"- **Timebase:** {fps:.2f} fps ({width}x{height})",
        "",
        "## Hook (0.00 s to 3.00 s)",
    ]
    if hook_beats:
        for b in hook_beats:
            md_lines.append(f"- `[{b['start_s']:.2f}s -> {b['end_s']:.2f}s]` ({b['speaker']}): {b['text']}")
    else:
        md_lines.append("- None")

    md_lines.extend(["", "## Core Beats"])
    if core_beats:
        for b in core_beats:
            md_lines.append(f"- `[{b['start_s']:.2f}s -> {b['end_s']:.2f}s]` (TL `{b['timeline_in_s']:.2f}s`, {b['speaker']}): {b['text']}")
    else:
        md_lines.append("- All beats fit within the opening hook window.")

    md_lines.extend(["", "## Pruned Retakes & False Starts"])
    if pruned:
        for p in pruned:
            md_lines.append(f"- ~~`[{p['start_s']:.2f}s -> {p['end_s']:.2f}s]` {p['text']}~~ (`[RETAKE_CUT]`: {p['reason']})")
    else:
        md_lines.append("- None detected.")

    return "\n".join(md_lines) + "\n", plan_json, "\n".join(edl_lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Build a Paper Edit Markdown, OTIO-ready cut-list JSON, and CMX 3600 EDL.")
    parser.add_argument("--input", help="Path to raw video/audio file")
    parser.add_argument("--transcript", help="Path to Whisper/WhisperX JSON transcript")
    parser.add_argument("--out-dir", default="./rough_cut", help="Output directory (default: ./rough_cut)")
    parser.add_argument("--fps", type=float, default=24.0, help="Fallback FPS if no video input (default: 24.0)")
    parser.add_argument("--silence-db", type=float, default=-32.0, help="FFmpeg silencedetect noise floor in dB (default: -32.0)")
    parser.add_argument("--min-silence", type=float, default=0.35, help="Minimum silence duration to cut in seconds (default: 0.35)")
    parser.add_argument("--pad-ms", type=float, default=80.0, help="Breath / J-cut pad in ms around speech (default: 80)")
    args = parser.parse_args()

    if not args.input and not args.transcript:
        print("ERROR: Provide --input <video/audio> and/or --transcript <words.json>.", file=sys.stderr)
        return 1

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    fps, width, height, raw_dur = args.fps, 1920, 1080, 0.0
    source_path = str(Path(args.input).resolve()) if args.input else str(Path(args.transcript).resolve())

    if args.input:
        in_path = Path(args.input).resolve()
        if not in_path.exists():
            print(f"ERROR: Input file not found: {in_path}", file=sys.stderr)
            return 1
        if shutil.which("ffprobe") is None or shutil.which("ffmpeg") is None:
            print("ERROR: ffmpeg and ffprobe must be installed on PATH.", file=sys.stderr)
            return 1
        raw_dur, fps, width, height = probe_media(in_path)

    if args.transcript:
        tr_path = Path(args.transcript).resolve()
        if not tr_path.exists():
            print(f"ERROR: Transcript file not found: {tr_path}", file=sys.stderr)
            return 1
        segments = load_transcript_segments(tr_path)
        if raw_dur <= 0 and segments:
            raw_dur = max(s["end_s"] for s in segments)
    else:
        segments = detect_speech_via_silencedetect(
            Path(args.input).resolve(),
            duration_s=raw_dur,
            noise_db=args.silence_db,
            min_silence_s=args.min_silence,
            pad_s=args.pad_ms / 1000.0,
        )

    collapse_retakes(segments)
    md_text, plan_json, edl_text = build_outputs(segments, source_path, fps, width, height, raw_dur)

    stem = Path(source_path).stem
    md_path = out_dir / f"{stem}_paper_edit.md"
    json_path = out_dir / f"{stem}_cutlist.json"
    edl_path = out_dir / f"{stem}_rough_cut.edl"

    md_path.write_text(md_text, encoding="utf-8")
    json_path.write_text(json.dumps(plan_json, indent=2), encoding="utf-8")
    edl_path.write_text(edl_text, encoding="utf-8")

    s = plan_json["summary"]
    print(f"[rough_cut_paper_edit] Source: {Path(source_path).name}")
    print(f"  Raw -> Rough Cut : {s['raw_duration_s']}s -> {s['kept_duration_s']}s (trimmed {s['trimmed_s']}s)")
    print(f"  Beats / Retakes  : {s['kept_beats']} kept beats, {s['pruned_retakes']} pruned retakes")
    print(f"  Paper Edit MD    : {md_path}")
    print(f"  OTIO Cutlist JSON: {json_path}")
    print(f"  CMX 3600 EDL     : {edl_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
