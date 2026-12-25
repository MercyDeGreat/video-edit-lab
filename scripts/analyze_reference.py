#!/usr/bin/env python3
"""
Video Edit Lab: Reference Video Analyzer (analyze_reference.py)

Extracts quantitative editing intelligence from any reference video:
  - ffprobe technical metadata (codec, resolution, fps, CFR vs VFR, duration, audio)
  - Shot/cut boundary detection (PySceneDetect with automatic FFmpeg scene fallback)
  - Beat, BPM, onset peak detection, and beat-sync alignment ratio (via librosa)
  - EBU R128 loudness audit (Integrated LUFS, True Peak dBTP, Loudness Range LRA)
  - Recommended Video Edit Lab beat-sync law

Outputs both machine-readable JSON and a human-readable Markdown breakdown.
Author: Video Edit Lab (@MercyDeGreat)
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import statistics
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


def run_cmd(cmd: List[str]) -> Tuple[int, str, str]:
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    return proc.returncode, proc.stdout, proc.stderr


def parse_fraction(frac: str) -> float:
    if not frac or frac in ("0/0", "N/A"):
        return 0.0
    if "/" in frac:
        num, den = frac.split("/", 1)
        try:
            d = float(den)
            return float(num) / d if d != 0 else 0.0
        except ValueError:
            return 0.0
    try:
        return float(frac)
    except ValueError:
        return 0.0


def probe_video(input_path: Path) -> Dict[str, Any]:
    cmd = [
        "ffprobe", "-v", "error",
        "-print_format", "json",
        "-show_format", "-show_streams",
        str(input_path),
    ]
    rc, out, err = run_cmd(cmd)
    if rc != 0:
        raise RuntimeError(f"ffprobe failed: {err.strip()}")
    data = json.loads(out)
    streams = data.get("streams", [])
    fmt = data.get("format", {})

    v_stream = next((s for s in streams if s.get("codec_type") == "video"), None)
    a_stream = next((s for s in streams if s.get("codec_type") == "audio"), None)
    if v_stream is None:
        raise RuntimeError("No video stream found in input file.")

    r_fps = parse_fraction(v_stream.get("r_frame_rate", "0/1"))
    avg_fps = parse_fraction(v_stream.get("avg_frame_rate", "0/1"))
    fps = avg_fps if avg_fps > 0 else r_fps
    cfr = abs(r_fps - avg_fps) <= 0.15 if (r_fps > 0 and avg_fps > 0) else True

    duration = float(fmt.get("duration") or v_stream.get("duration") or 0.0)
    width = int(v_stream.get("width", 0))
    height = int(v_stream.get("height", 0))

    audio_info = None
    if a_stream is not None:
        audio_info = {
            "codec": a_stream.get("codec_name"),
            "sample_rate": int(a_stream.get("sample_rate", 0) or 0),
            "channels": int(a_stream.get("channels", 0) or 0),
            "channel_layout": a_stream.get("channel_layout"),
            "bit_rate": int(a_stream.get("bit_rate", 0) or 0),
        }

    return {
        "file": str(input_path),
        "filename": input_path.name,
        "duration_s": round(duration, 4),
        "format_name": fmt.get("format_name"),
        "size_bytes": int(fmt.get("size", 0) or 0),
        "video": {
            "codec": v_stream.get("codec_name"),
            "width": width,
            "height": height,
            "pix_fmt": v_stream.get("pix_fmt"),
            "r_frame_rate": round(r_fps, 4),
            "avg_frame_rate": round(avg_fps, 4),
            "fps": round(fps, 4),
            "is_cfr": cfr,
            "color_space": v_stream.get("color_space"),
            "color_primaries": v_stream.get("color_primaries"),
            "color_transfer": v_stream.get("color_transfer"),
        },
        "audio": audio_info,
    }


def detect_cuts_scenedetect(input_path: Path, threshold: float = 27.0) -> Optional[List[float]]:
    try:
        from scenedetect import SceneManager, open_video
        from scenedetect.detectors import ContentDetector

        video = open_video(str(input_path))
        manager = SceneManager()
        manager.add_detector(ContentDetector(threshold=threshold))
        manager.detect_scenes(video, show_progress=False)
        scene_list = manager.get_scene_list()
        cuts = [round(getattr(s[0], 'seconds', s[0].get_seconds()), 4) for s in scene_list[1:]]
        return cuts
    except Exception:
        return None


def detect_cuts_ffmpeg(input_path: Path, threshold: float = 0.32) -> List[float]:
    cmd = [
        "ffmpeg", "-hide_banner", "-i", str(input_path),
        "-vf", f"select='gt(scene,{threshold})',showinfo",
        "-f", "null", "-",
    ]
    _, _, err = run_cmd(cmd)
    cuts: List[float] = []
    for match in re.finditer(r"pts_time:([0-9]+(?:\.[0-9]+)?)", err):
        t = round(float(match.group(1)), 4)
        if not cuts or (t - cuts[-1]) >= 0.08:
            cuts.append(t)
    return cuts


def detect_cuts(input_path: Path, duration_s: float, ffmpeg_thresh: float = 0.32) -> Dict[str, Any]:
    method = "scenedetect"
    cuts = detect_cuts_scenedetect(input_path)
    if cuts is None:
        method = "ffmpeg_scene"
        cuts = detect_cuts_ffmpeg(input_path, threshold=ffmpeg_thresh)
    elif len(cuts) == 0:
        ff_cuts = detect_cuts_ffmpeg(input_path, threshold=ffmpeg_thresh)
        if ff_cuts:
            method = "ffmpeg_scene_fallback"
            cuts = ff_cuts

    boundaries = [0.0] + [c for c in cuts if 0.05 < c < max(0.05, duration_s - 0.05)] + [duration_s]
    shots: List[Dict[str, Any]] = []
    durations: List[float] = []
    for idx in range(len(boundaries) - 1):
        start = round(boundaries[idx], 4)
        end = round(boundaries[idx + 1], 4)
        dur = round(max(0.0, end - start), 4)
        durations.append(dur)
        shots.append({"index": idx + 1, "start_s": start, "end_s": end, "duration_s": dur})

    total_cuts = max(0, len(shots) - 1)
    cpm = round((total_cuts / duration_s) * 60.0, 2) if duration_s > 0 else 0.0
    median_shot = round(statistics.median(durations), 3) if durations else 0.0
    avg_shot = round(sum(durations) / len(durations), 3) if durations else 0.0

    return {
        "method": method,
        "cut_timestamps_s": [round(c, 4) for c in cuts],
        "total_cuts": total_cuts,
        "total_shots": len(shots),
        "cuts_per_minute": cpm,
        "median_shot_length_s": median_shot,
        "avg_shot_length_s": avg_shot,
        "shots": shots,
    }


def measure_loudness(input_path: Path) -> Dict[str, Any]:
    cmd = [
        "ffmpeg", "-hide_banner", "-nostats",
        "-i", str(input_path),
        "-af", "ebur128=peak=true",
        "-f", "null", "-",
    ]
    _, _, err = run_cmd(cmd)
    summary_idx = err.rfind("Summary:")
    summary = err[summary_idx:] if summary_idx != -1 else err

    def extract_summary(pattern: str) -> Optional[float]:
        m = re.search(pattern, summary)
        return float(m.group(1)) if m else None

    lufs = extract_summary(r"I:\s*(-?[0-9]+(?:\.[0-9]+)?)\s*LUFS")
    lra = extract_summary(r"LRA:\s*([0-9]+(?:\.[0-9]+)?)\s*LU")
    true_peak = extract_summary(r"Peak:\s*(-?[0-9]+(?:\.[0-9]+)?)\s*dBFS")

    return {
        "integrated_lufs": lufs,
        "true_peak_dbtp": true_peak,
        "lra_lu": lra,
    }


def analyze_beats(input_path: Path, cut_timestamps: List[float]) -> Dict[str, Any]:
    try:
        import librosa
        import numpy as np
    except ImportError:
        return {"available": False, "reason": "librosa not installed"}

    with tempfile.TemporaryDirectory() as tmpdir:
        wav_path = Path(tmpdir) / "audio.wav"
        cmd = [
            "ffmpeg", "-hide_banner", "-y",
            "-i", str(input_path),
            "-vn", "-ac", "1", "-ar", "22050",
            str(wav_path),
        ]
        rc, _, err = run_cmd(cmd)
        if rc != 0 or not wav_path.exists():
            return {"available": False, "reason": f"audio extract failed: {err.strip()[:160]}"}

        y, sr = librosa.load(str(wav_path), sr=22050, mono=True)
        if y.size == 0:
            return {"available": False, "reason": "empty audio track"}

        onset_env = librosa.onset.onset_strength(y=y, sr=sr)
        tempo, beat_frames = librosa.beat.beat_track(onset_envelope=onset_env, sr=sr)
        if hasattr(tempo, "__len__"):
            bpm = float(tempo[0]) if len(tempo) > 0 else 0.0
        else:
            bpm = float(tempo)

        beat_times = [round(float(t), 4) for t in librosa.frames_to_time(beat_frames, sr=sr)]
        onset_frames = librosa.onset.onset_detect(onset_envelope=onset_env, sr=sr, backtrack=False)
        onset_times = [round(float(t), 4) for t in librosa.frames_to_time(onset_frames, sr=sr)]

        all_hits = sorted(set(beat_times + onset_times))
        aligned = 0
        if cut_timestamps and all_hits:
            for c in cut_timestamps:
                nearest = min(abs(c - h) for h in all_hits)
                if nearest <= 0.055:
                    aligned += 1
        align_ratio = round((aligned / len(cut_timestamps)) * 100.0, 1) if cut_timestamps else None

        ibi_std = None
        if len(beat_times) >= 3:
            ibis = [beat_times[i + 1] - beat_times[i] for i in range(len(beat_times) - 1)]
            ibi_std = round(float(np.std(ibis)), 4)

        return {
            "available": True,
            "tempo_bpm": round(bpm, 2),
            "beat_count": len(beat_times),
            "beat_timestamps_s": beat_times,
            "onset_peak_count": len(onset_times),
            "onset_timestamps_s": onset_times[:60],
            "ibi_std_s": ibi_std,
            "cuts_aligned_within_55ms_pct": align_ratio,
        }


def recommend_sync_law(cuts_info: Dict[str, Any], beats_info: Dict[str, Any], loudness: Dict[str, Any]) -> Dict[str, str]:
    cpm = cuts_info.get("cuts_per_minute", 0.0)
    bpm = beats_info.get("tempo_bpm", 0.0) if beats_info.get("available") else 0.0
    ibi_std = beats_info.get("ibi_std_s") if beats_info.get("available") else None
    lra = loudness.get("lra_lu") or 0.0

    if not beats_info.get("available") or bpm <= 0:
        return {
            "sync_law": "Talking-Head / Speech-Led (~100 ms J-Cut Rule)",
            "rationale": "No strong musical beat grid detected. Let dialogue lead picture by ~100 ms and cut on idea shifts.",
        }
    if ibi_std is not None and ibi_std > 0.06:
        return {
            "sync_law": "Drifting / Live Music (Loudest Transient Hits + Real Foley SFX)",
            "rationale": f"Tempo drifts slightly (IBI std {ibi_std}s around {bpm} BPM). Lock cuts to loudest drum/vocal hits and reinforce transitions with recorded foley.",
        }
    if cpm >= 25 and bpm >= 105:
        return {
            "sync_law": "Steady High-Energy Tempo (8th-Note Beat Grid + Speed Ramps / Hit-Frames)",
            "rationale": f"Fast edit cadence ({cpm} CPM) over steady {bpm} BPM groove. Lock primary cuts and 2-frame hit-frames within +/-25 ms of the 8th-note grid.",
        }
    if cpm <= 12 and lra >= 6.0:
        return {
            "sync_law": "Beauty / Cinematic Footage (Beat Inside Speed Curves & Camera Motion)",
            "rationale": f"Measured pacing ({cpm} CPM, LRA {lra} LU) at {bpm} BPM. Express the rhythm inside smooth velocity curves and camera moves rather than rapid hard cuts.",
        }
    return {
        "sync_law": "Editorial Steady Groove (Downbeat / Bar-Phrase Cuts + Layered Real Foley)",
        "rationale": f"Balanced pacing ({cpm} CPM) over {bpm} BPM bed. Anchor major visual reveals to bar downbeats and bridge speech with 80 to 100 ms J-cuts.",
    }


def render_markdown(report: Dict[str, Any]) -> str:
    meta = report["metadata"]
    v = meta["video"]
    a = meta["audio"]
    cuts = report["cuts"]
    beats = report["beats"]
    loud = report["loudness"]
    rec = report["recommendation"]
    bt = chr(96)

    audio_str = (
        f"{bt}{a['codec']}{bt} | {bt}{a['sample_rate']} Hz{bt} | {bt}{a['channels']} ch{bt}"
        if a else "None"
    )
    cfr_label = "CFR" if v["is_cfr"] else "VFR WARNING"
    lines = [
        f"# Reference Analysis: {meta['filename']}",
        "",
        "## 1. Technical Metadata",
        f"- **Duration:** {meta['duration_s']:.2f} s",
        f"- **Video:** {bt}{v['codec']}{bt} | {bt}{v['width']}x{v['height']}{bt} | {bt}{v['fps']:.3f} fps{bt} ({cfr_label}) | {bt}{v['pix_fmt']}{bt}",
        f"- **Audio:** {audio_str}",
        "",
        "## 2. Pacing & Cut Structure",
        f"- **Detector:** {bt}{cuts['method']}{bt}",
        f"- **Total Cuts / Shots:** {cuts['total_cuts']} cuts ({cuts['total_shots']} shots)",
        f"- **Cuts Per Minute (CPM):** {cuts['cuts_per_minute']}",
        f"- **Median Shot Length:** {cuts['median_shot_length_s']} s (avg {cuts['avg_shot_length_s']} s)",
        "",
        "## 3. Beat, Tempo & Rhythm",
    ]
    if beats.get("available"):
        lines.extend([
            f"- **Estimated Tempo:** {bt}{beats['tempo_bpm']} BPM{bt} ({beats['beat_count']} beats detected)",
            f"- **Onset Peaks Detected:** {beats['onset_peak_count']}",
            f"- **Inter-Beat Std Dev:** {beats['ibi_std_s']} s",
            f"- **Cuts Aligned Within +/-55 ms of Beat/Onset:** {beats['cuts_aligned_within_55ms_pct']}%",
        ])
    else:
        lines.append(f"- Beat analysis unavailable: {beats.get('reason', 'unknown')}")

    lines.extend([
        "",
        "## 4. EBU R128 Loudness Audit",
        f"- **Integrated Loudness:** {bt}{loud['integrated_lufs']} LUFS{bt}",
        f"- **True Peak:** {bt}{loud['true_peak_dbtp']} dBTP{bt}",
        f"- **Loudness Range (LRA):** {bt}{loud['lra_lu']} LU{bt}",
        "",
        "## 5. Recommended Video Edit Lab Sync Law",
        f"- **Law:** **{rec['sync_law']}**",
        f"- **Why:** {rec['rationale']}",
        "",
        "## 6. Shot-by-Shot Breakdown",
        "| Shot | Start (s) | End (s) | Duration (s) |",
        "|---:|---:|---:|---:|",
    ])
    for s in cuts["shots"]:
        lines.append(f"| {s['index']:02d} | {s['start_s']:.3f} | {s['end_s']:.3f} | {s['duration_s']:.3f} |")

    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="Analyze a reference video for cuts, BPM/beats, loudness, and Video Edit Lab sync law.")
    parser.add_argument("--input", required=True, help="Path to input video file")
    parser.add_argument("--out", required=True, help="Path to output JSON report")
    parser.add_argument("--md", help="Optional path to output Markdown report")
    parser.add_argument("--scene-threshold", type=float, default=0.32, help="FFmpeg scene threshold fallback (default: 0.32)")
    args = parser.parse_args()

    input_path = Path(args.input).resolve()
    if not input_path.exists():
        print(f"ERROR: Input file not found: {input_path}", file=sys.stderr)
        return 1

    if shutil.which("ffprobe") is None or shutil.which("ffmpeg") is None:
        print("ERROR: ffmpeg and ffprobe must be installed on PATH.", file=sys.stderr)
        return 1

    metadata = probe_video(input_path)
    cuts = detect_cuts(input_path, metadata["duration_s"], ffmpeg_thresh=args.scene_threshold)
    loudness = measure_loudness(input_path)
    beats = analyze_beats(input_path, cuts["cut_timestamps_s"]) if metadata["audio"] else {"available": False, "reason": "no audio stream"}
    recommendation = recommend_sync_law(cuts, beats, loudness)

    report = {
        "tool": "video-edit-lab/analyze_reference.py",
        "metadata": metadata,
        "cuts": cuts,
        "beats": beats,
        "loudness": loudness,
        "recommendation": recommendation,
    }

    out_json = Path(args.out)
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(report, indent=2), encoding="utf-8")

    md_text = render_markdown(report)
    if args.md:
        out_md = Path(args.md)
        out_md.parent.mkdir(parents=True, exist_ok=True)
        out_md.write_text(md_text, encoding="utf-8")

    v = metadata["video"]
    bpm_val = beats.get("tempo_bpm", "N/A")
    print(
        f"OK: {input_path.name} | {v['width']}x{v['height']} @ "
        f"{v['fps']:.2f} fps ({'CFR' if v['is_cfr'] else 'VFR'}) | "
        f"{cuts['total_cuts']} cuts | "
        f"BPM={bpm_val} | "
        f"{loudness['integrated_lufs']} LUFS / {loudness['true_peak_dbtp']} dBTP | "
        f"Law: {recommendation['sync_law']}"
    )
    print(f"JSON: {out_json}")
    if args.md:
        print(f"MD:   {args.md}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
