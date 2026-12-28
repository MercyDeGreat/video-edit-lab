#!/usr/bin/env python3
"""
Video Edit Lab: 1-Command Reference Style Recreation & Visual Clip Intelligence (recreate_style.py)

Give it any reference video plus a folder of your own raw clips (or images):
  Stage 1 (Reference DNA): Extracts exact cut timestamps, pacing curve
      (accelerating, decelerating, burst, steady), BPM/beat grid, loudness,
      per-shot motion energy, and color/contrast profile.
  Stage 2 (Visual Clip Intelligence): Scans every user clip for sharpness
      (Laplacian variance), motion energy curve (locating the exact action peak
      for velocity slow-mo), exposure quality, and color signature, writing a
      transparent clip_intelligence.json report.
  Stage 3 (Original Remix + NLE Export): Maps your best clip moments onto the
      reference pacing curve (snapped to your music track's beat grid), applies
      kinetic FX via kinetic_fx.py, grades via build_lut.py, mixes music + real
      foley SFX to -14 LUFS / -1.5 dBTP, renders recreated_master.mp4, exports
      timeline.otio / .fcpxml / .edl via export_otio.py, and generates contact_sheet.jpg.

Zero pixels of the reference video are ever copied.

Author: Video Edit Lab (@MercyDeGreat)
"""

from __future__ import annotations

import argparse
import json
import math
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

import cv2
import numpy as np
from PIL import Image, ImageDraw

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import analyze_reference as ref_mod  # noqa: E402
import cut_review
import editorial
import kinetic_fx as fx_mod  # noqa: E402

VIDEO_EXTS = {".mp4", ".mov", ".mkv", ".webm", ".m4v", ".avi"}
IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp"}
AUDIO_EXTS = {".wav", ".mp3", ".ogg", ".flac", ".m4a", ".aac"}
VALID_LUTS = ("auto", "none", "dark_minimal_ui", "kodak2383_warm", "log_to_rec709_clean", "vox_editorial")


def run_cmd(cmd: List[str], check: bool = False) -> Tuple[int, str, str]:
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if check and proc.returncode != 0:
        raise RuntimeError(
            f"Command failed ({proc.returncode}): {' '.join(cmd[:6])}...\n{proc.stderr[-800:]}"
        )
    return proc.returncode, proc.stdout, proc.stderr


def escape_ffmpeg_filter_path(p: Path) -> str:
    s = str(p.resolve())
    return s.replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'")


def snap_to_frame(seconds: float, fps: float) -> float:
    return round(max(1, round(seconds * fps)) / fps, 6)


def parse_loudnorm_json(stderr_text: str) -> Optional[Dict[str, str]]:
    for m in re.finditer(r"\{[^{}]*\}", stderr_text, re.DOTALL):
        try:
            obj = json.loads(m.group(0))
            if "input_i" in obj and "input_tp" in obj:
                return obj
        except json.JSONDecodeError:
            continue
    return None


def classify_pacing_curve(shot_durations: Sequence[float]) -> str:
    if len(shot_durations) < 3:
        return "steady"
    n = len(shot_durations)
    first_half = float(np.mean(shot_durations[: max(1, n // 2)]))
    second_half = float(np.mean(shot_durations[max(1, n // 2) :]))
    std_ratio = float(np.std(shot_durations) / max(0.05, float(np.mean(shot_durations))))
    if first_half > second_half * 1.18:
        return "accelerating"
    if second_half > first_half * 1.18:
        return "decelerating"
    if std_ratio > 0.42:
        return "burst"
    return "steady"


def analyze_video_color_and_motion(
    video_path: Path,
    cut_times: Sequence[float],
    duration_s: float,
) -> Dict[str, Any]:
    """Sample frames across the reference video to extract color mood and per-shot motion energy."""
    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        return {
            "mean_luma": 110.0,
            "mean_saturation": 80.0,
            "contrast_std": 55.0,
            "warmth_rb": 0.0,
            "recommended_lut": "log_to_rec709_clean",
            "shot_motion_energy": [],
        }

    boundaries = [0.0] + [t for t in cut_times if 0.05 < t < duration_s - 0.05] + [duration_s]

    lumas: List[float] = []
    sats: List[float] = []
    stds: List[float] = []
    warmths: List[float] = []
    shot_energies: List[float] = []

    for i in range(len(boundaries) - 1):
        t0, t1 = boundaries[i], boundaries[i + 1]
        span = max(0.1, t1 - t0)
        sample_ts = np.linspace(t0 + 0.05 * span, max(t0 + 0.05 * span, t1 - 0.05 * span), num=5)
        prev_gray = None
        diffs: List[float] = []
        for ts in sample_ts:
            cap.set(cv2.CAP_PROP_POS_MSEC, float(ts) * 1000.0)
            ok, frame = cap.read()
            if not ok or frame is None:
                continue
            small = cv2.resize(frame, (240, 135), interpolation=cv2.INTER_AREA)
            gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)
            hsv = cv2.cvtColor(small, cv2.COLOR_BGR2HSV)
            lumas.append(float(gray.mean()))
            stds.append(float(gray.std()))
            sats.append(float(hsv[:, :, 1].mean()))
            # R - B balance (+ warm, - cool)
            warmths.append(float(small[:, :, 2].mean() - small[:, :, 0].mean()))
            if prev_gray is not None:
                diffs.append(float(cv2.absdiff(gray, prev_gray).mean()))
            prev_gray = gray
        shot_energies.append(round(float(np.mean(diffs)) if diffs else 0.0, 3))

    cap.release()

    mean_luma = float(np.mean(lumas)) if lumas else 110.0
    mean_sat = float(np.mean(sats)) if sats else 80.0
    contrast_std = float(np.mean(stds)) if stds else 55.0
    warmth_rb = float(np.mean(warmths)) if warmths else 0.0

    # Recommend matching LUT preset purely from measured visual statistics
    if mean_luma < 88.0:
        rec_lut = "dark_minimal_ui"
    elif warmth_rb > 12.0:
        rec_lut = "kodak2383_warm"
    elif mean_sat < 68.0 and mean_luma >= 120.0:
        rec_lut = "vox_editorial"
    else:
        rec_lut = "log_to_rec709_clean"

    return {
        "mean_luma": round(mean_luma, 2),
        "mean_saturation": round(mean_sat, 2),
        "contrast_std": round(contrast_std, 2),
        "warmth_rb": round(warmth_rb, 2),
        "recommended_lut": rec_lut,
        "shot_motion_energy": shot_energies,
        "mean_motion_energy": round(float(np.mean(shot_energies)) if shot_energies else 0.0, 3),
    }


def extract_reference_dna(ref_path: Path, scene_threshold: float = 0.30) -> Dict[str, Any]:
    """Stage 1: Extract full structural, rhythmic, loudness, motion, and color DNA from reference."""
    meta = ref_mod.probe_video(ref_path)
    cuts_info = ref_mod.detect_cuts(ref_path, meta["duration_s"], ffmpeg_thresh=scene_threshold)
    loudness = ref_mod.measure_loudness(ref_path)
    beats_info = ref_mod.analyze_beats(ref_path, cuts_info["cut_timestamps_s"])
    sync_rec = ref_mod.recommend_sync_law(cuts_info, beats_info, loudness)

    cut_ts = cuts_info["cut_timestamps_s"]
    boundaries = [0.0] + [t for t in cut_ts if 0.05 < t < meta["duration_s"] - 0.05] + [meta["duration_s"]]
    shot_durs = [round(max(0.2, boundaries[i + 1] - boundaries[i]), 4) for i in range(len(boundaries) - 1)]
    pacing_curve = classify_pacing_curve(shot_durs)
    visual_dna = analyze_video_color_and_motion(ref_path, cut_ts, meta["duration_s"])

    return {
        "reference_file": str(ref_path),
        "metadata": meta,
        "pacing": {
            "cut_count": len(cut_ts),
            "shot_count": len(shot_durs),
            "cut_timestamps_s": cut_ts,
            "shot_durations_s": shot_durs,
            "avg_shot_len_s": cuts_info["avg_shot_length_s"],
            "median_shot_len_s": cuts_info["median_shot_length_s"],
            "pacing_curve": pacing_curve,
        },
        "rhythm": {
            "bpm": beats_info.get("tempo_bpm"),
            "beat_count": beats_info.get("beat_count", 0),
            "beat_lock_pct": beats_info.get("cuts_aligned_within_55ms_pct"),
            "sync_law": sync_rec,
        },
        "loudness": loudness,
        "visual_profile": visual_dna,
    }


def discover_media(clips_args: Sequence[str]) -> List[Path]:
    found: List[Path] = []
    for raw in clips_args:
        p = Path(raw).expanduser().resolve()
        if p.is_dir():
            for child in sorted(p.iterdir()):
                if child.is_file() and child.suffix.lower() in (VIDEO_EXTS | IMAGE_EXTS):
                    found.append(child)
        elif p.is_file() and p.suffix.lower() in (VIDEO_EXTS | IMAGE_EXTS):
            found.append(p)
    # Deduplicate preserving order
    seen = set()
    uniq: List[Path] = []
    for p in found:
        if p not in seen:
            seen.add(p)
            uniq.append(p)
    if not uniq:
        raise FileNotFoundError(f"No supported video or image files found in: {clips_args}")
    return uniq


BAR_LUMA_MAX = 16.0          # a bar row/column must stay below this luma
BAR_CONTENT_LUMA_MIN = 28.0   # the first content row/column must be clearly brighter
BAR_MIN_FRACTION = 0.012      # ignore tiny 1 to 2 px encode edges
BAR_SYMMETRY_TOL = 0.20       # opposite bars must match within 20% (plus 4 px)
BAR_MIN_CONTENT_FRACTION = 0.50


def _bar_run(profile: np.ndarray, from_end: bool) -> int:
    """Count consecutive dark entries from one edge of a 1D luma profile."""
    seq = profile[::-1] if from_end else profile
    n = 0
    limit = len(seq) // 2
    while n < limit and seq[n] < BAR_LUMA_MAX:
        n += 1
    return n


def _symmetric_pair(a: int, b: int, total: int) -> bool:
    min_bar = max(4, int(round(total * BAR_MIN_FRACTION)))
    if a < min_bar or b < min_bar:
        return False
    if abs(a - b) > max(4.0, BAR_SYMMETRY_TOL * max(a, b)):
        return False
    return True


def _even_box(x: int, y: int, w: int, h: int, src_w: int, src_h: int) -> Tuple[int, int, int, int]:
    """Snap a crop box to even pixels (yuv420 safe) without exposing bar pixels."""
    if x % 2:
        x += 1
        w -= 1
    if y % 2:
        y += 1
        h -= 1
    w -= w % 2
    h -= h % 2
    w = min(w, src_w - x)
    h = min(h, src_h - y)
    return x, y, w, h


def detect_baked_bars(frames: Sequence[np.ndarray]) -> Optional[Dict[str, Any]]:
    """
    Detect baked-in letterbox (top/bottom) or pillarbox (left/right) bars.

    Conservative by design: a bar must be dark (row/column mean luma < 16) on a
    high percentile across sampled frames, both opposite bars must exist and be
    roughly symmetric, the content just inside each bar must be clearly brighter,
    and the remaining content must keep at least 50% of the source dimension.
    Genuine dark scenes, fades, and title cards therefore stay uncropped.
    Returns {"x", "y", "w", "h", "kind", ...} in source pixels, or None.
    """
    if not frames:
        return None
    grays = []
    for f in frames:
        g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY) if f.ndim == 3 else f
        grays.append(g.astype(np.float32))
    src_h, src_w = grays[0].shape[:2]
    # Drop near-black frames (fades, black title cards) so they cannot fake bars
    usable = [g for g in grays if float(g.mean()) >= 20.0 and g.shape[:2] == (src_h, src_w)]
    if len(usable) < 3:
        return None

    rows = np.stack([g.mean(axis=1) for g in usable])
    cols = np.stack([g.mean(axis=0) for g in usable])
    # Per-line peak luma: real picture lines carry bright pixels even when their
    # average is dark (e.g. a shadowed floor right above a letterbox bar).
    rows_max = np.stack([g.max(axis=1) for g in usable])
    cols_max = np.stack([g.max(axis=0) for g in usable])
    # 85th percentile: a row counts as a bar only if it is dark in most frames
    row_prof = np.percentile(rows, 85, axis=0)
    col_prof = np.percentile(cols, 85, axis=0)
    row_peak = np.percentile(rows_max, 85, axis=0)
    col_peak = np.percentile(cols_max, 85, axis=0)

    top = _bar_run(row_prof, False)
    bottom = _bar_run(row_prof, True)
    left = _bar_run(col_prof, False)
    right = _bar_run(col_prof, True)

    x, y, w, h = 0, 0, src_w, src_h
    kinds: List[str] = []

    if _symmetric_pair(top, bottom, src_h):
        inner_top = max(row_prof[top], row_peak[top])
        inner_bot = max(row_prof[src_h - 1 - bottom], row_peak[src_h - 1 - bottom])
        content_h = src_h - top - bottom
        if (
            max(inner_top, inner_bot) >= BAR_CONTENT_LUMA_MIN
            and min(inner_top, inner_bot) >= BAR_LUMA_MAX
            and content_h >= BAR_MIN_CONTENT_FRACTION * src_h
        ):
            y, h = top, content_h
            kinds.append("letterbox")

    if _symmetric_pair(left, right, src_w):
        inner_l = max(col_prof[left], col_peak[left])
        inner_r = max(col_prof[src_w - 1 - right], col_peak[src_w - 1 - right])
        content_w = src_w - left - right
        if (
            max(inner_l, inner_r) >= BAR_CONTENT_LUMA_MIN
            and min(inner_l, inner_r) >= BAR_LUMA_MAX
            and content_w >= BAR_MIN_CONTENT_FRACTION * src_w
        ):
            x, w = left, content_w
            kinds.append("pillarbox")

    if not kinds:
        return None

    x, y, w, h = _even_box(x, y, w, h, src_w, src_h)
    if w <= 0 or h <= 0 or (w >= src_w and h >= src_h):
        return None
    aspect = w / float(h)
    if aspect < 0.4 or aspect > 3.2:
        return None
    return {
        "x": int(x),
        "y": int(y),
        "w": int(w),
        "h": int(h),
        "kind": "+".join(kinds),
        "source_width": int(src_w),
        "source_height": int(src_h),
        "content_aspect": round(aspect, 3),
        "ffmpeg_crop": f"crop={int(w)}:{int(h)}:{int(x)}:{int(y)}",
    }


def crop_filter_prefix(crop: Optional[Dict[str, Any]]) -> str:
    """Return 'crop=w:h:x:y,' when a detected crop exists, else ''."""
    if not crop:
        return ""
    return f"crop={int(crop['w'])}:{int(crop['h'])}:{int(crop['x'])}:{int(crop['y'])},"


def score_single_clip(media_path: Path) -> Dict[str, Any]:
    """Inspect a single video or image clip for sharpness, peak motion, exposure, and color."""
    if media_path.suffix.lower() in IMAGE_EXTS:
        img = cv2.imread(str(media_path))
        if img is None:
            raise RuntimeError(f"Cannot read image: {media_path}")
        h, w = img.shape[:2]
        small = cv2.resize(img, (320, max(120, int(320 * h / max(1, w)))), interpolation=cv2.INTER_AREA)
        gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)
        hsv = cv2.cvtColor(small, cv2.COLOR_BGR2HSV)
        sharp = float(cv2.Laplacian(gray, cv2.CV_64F).var())
        luma = float(gray.mean())
        sat = float(hsv[:, :, 1].mean())
        warmth = float(small[:, :, 2].mean() - small[:, :, 0].mean())
        exp_score = max(0.0, 1.0 - abs(luma - 122.0) / 115.0)
        sharp_score = min(1.0, sharp / 600.0)
        quality = round(0.55 * sharp_score + 0.45 * exp_score, 4)
        return {
            "path": str(media_path),
            "name": media_path.name,
            "media_type": "image",
            "width": w,
            "height": h,
            "duration_s": 4.0,
            "fps": 24.0,
            "sharpness": round(sharp, 2),
            "exposure_score": round(exp_score, 3),
            "mean_luma": round(luma, 2),
            "mean_saturation": round(sat, 2),
            "warmth_rb": round(warmth, 2),
            "mean_motion": 0.0,
            "peak_motion": 0.0,
            "peak_motion_s": 0.0,
            "best_in_s": 0.0,
            "quality_score": quality,
            "reason": f"Still image (sharpness={sharp:.0f}, exposure={exp_score:.2f})",
            "crop": None,
        }

    cap = cv2.VideoCapture(str(media_path))
    if not cap.isOpened():
        raise RuntimeError(f"Cannot open clip: {media_path}")
    fps = cap.get(cv2.CAP_PROP_FPS) or 24.0
    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    duration_s = total_frames / fps if fps > 0 and total_frames > 0 else 0.0

    # Sample ~4 fps up to first 18 seconds so scanning a full folder stays snappy
    scan_end = min(duration_s, 18.0) if duration_s > 0 else 10.0
    sample_count = max(6, min(72, int(round(scan_end * 4.0))))
    sample_ts = np.linspace(0.05, max(0.05, scan_end - 0.1), num=sample_count)

    times: List[float] = []
    sharpness_vals: List[float] = []
    motion_vals: List[float] = []
    exp_vals: List[float] = []
    lumas: List[float] = []
    sats: List[float] = []
    warmths: List[float] = []

    prev_gray = None
    bar_frames: List[np.ndarray] = []
    for ts in sample_ts:
        cap.set(cv2.CAP_PROP_POS_MSEC, float(ts) * 1000.0)
        ok, frame = cap.read()
        if not ok or frame is None:
            continue
        bar_frames.append(frame)
        sh = max(120, int(320 * h / max(1, w)))
        small = cv2.resize(frame, (320, sh), interpolation=cv2.INTER_AREA)
        gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)
        hsv = cv2.cvtColor(small, cv2.COLOR_BGR2HSV)

        sharp = float(cv2.Laplacian(gray, cv2.CV_64F).var())
        luma = float(gray.mean())
        sat = float(hsv[:, :, 1].mean())
        warmth = float(small[:, :, 2].mean() - small[:, :, 0].mean())

        # Exposure score penalizes blown-out (>230) or pitch-black (<16) frames
        clipped_hi = float((gray > 240).mean())
        clipped_lo = float((gray < 12).mean())
        luma_balance = max(0.0, 1.0 - abs(luma - 115.0) / 115.0)
        exp_sc = max(0.0, luma_balance * (1.0 - 0.8 * clipped_hi) * (1.0 - 0.6 * clipped_lo))

        mot = float(cv2.absdiff(gray, prev_gray).mean()) if prev_gray is not None else 0.0
        prev_gray = gray

        times.append(float(ts))
        sharpness_vals.append(sharp)
        motion_vals.append(mot)
        exp_vals.append(exp_sc)
        lumas.append(luma)
        sats.append(sat)
        warmths.append(warmth)

    cap.release()
    if not times:
        raise RuntimeError(f"Could not decode frames from {media_path}")

    sharp_arr = np.array(sharpness_vals, dtype=np.float64)
    mot_arr = np.array(motion_vals, dtype=np.float64)
    exp_arr = np.array(exp_vals, dtype=np.float64)

    # Combined frame attractiveness: sharp + well-exposed + active motion
    sharp_norm = np.clip(sharp_arr / max(150.0, float(np.percentile(sharp_arr, 90)) + 1e-6), 0.0, 1.0)
    mot_norm = np.clip(mot_arr / max(8.0, float(np.percentile(mot_arr, 95)) + 1e-6), 0.0, 1.0)
    frame_scores = 0.42 * sharp_norm + 0.28 * exp_arr + 0.30 * mot_norm

    best_idx = int(np.argmax(frame_scores))
    peak_motion_idx = int(np.argmax(mot_arr)) if len(mot_arr) > 1 else 0
    peak_motion_s = float(times[peak_motion_idx])
    best_center_s = float(times[best_idx])

    mean_sharp = float(np.mean(sharp_arr))
    mean_exp = float(np.mean(exp_arr))
    mean_mot = float(np.mean(mot_arr))
    peak_mot = float(mot_arr[peak_motion_idx])

    overall_quality = round(
        0.40 * min(1.0, mean_sharp / 450.0)
        + 0.30 * mean_exp
        + 0.30 * min(1.0, peak_mot / 22.0),
        4,
    )

    reason = (
        f"Peak action at {peak_motion_s:.2f}s (motion={peak_mot:.1f}), "
        f"sharpness={mean_sharp:.0f}, exposure={mean_exp:.2f}, luma={float(np.mean(lumas)):.0f}"
    )

    return {
        "path": str(media_path),
        "name": media_path.name,
        "media_type": "video",
        "width": w,
        "height": h,
        "duration_s": round(duration_s, 4),
        "fps": round(fps, 3),
        "sharpness": round(mean_sharp, 2),
        "exposure_score": round(mean_exp, 3),
        "mean_luma": round(float(np.mean(lumas)), 2),
        "mean_saturation": round(float(np.mean(sats)), 2),
        "warmth_rb": round(float(np.mean(warmths)), 2),
        "mean_motion": round(mean_mot, 3),
        "peak_motion": round(peak_mot, 3),
        "peak_motion_s": round(peak_motion_s, 3),
        "best_in_s": round(max(0.0, best_center_s - 0.5), 3),
        "quality_score": overall_quality,
        "reason": reason,
        "crop": detect_baked_bars(bar_frames),
    }


def score_clips(media_paths: Sequence[Path]) -> List[Dict[str, Any]]:
    """Stage 2: Score all user clips and rank them cleanly."""
    scored: List[Dict[str, Any]] = []
    for p in media_paths:
        try:
            scored.append(score_single_clip(p))
        except Exception as exc:
            print(f"[recreate_style] Skipping unreadable clip {p.name}: {exc}", file=sys.stderr)
    if not scored:
        raise RuntimeError("No readable clips could be scored.")
    scored.sort(key=lambda x: x["quality_score"], reverse=True)
    return scored


def analyze_music_beats(music_path: Path, max_dur: float) -> Dict[str, Any]:
    """Detect exact beat timestamps and strong onset peaks of the music track."""
    import librosa

    y, sr = librosa.load(str(music_path), sr=22050, mono=True, duration=max(max_dur + 4.0, 20.0))
    onset_env = librosa.onset.onset_strength(y=y, sr=sr)
    tempo, beat_frames = librosa.beat.beat_track(onset_envelope=onset_env, sr=sr, trim=False)
    bpm = float(tempo[0]) if hasattr(tempo, "__len__") else float(tempo)
    beat_times = [round(float(t), 4) for t in librosa.frames_to_time(beat_frames, sr=sr)]
    # Measure onset strength at each beat to locate the natural drop
    beat_strengths = [
        float(onset_env[min(len(onset_env) - 1, int(bf))]) for bf in beat_frames
    ]
    return {
        "bpm": round(bpm, 2),
        "beat_times_s": beat_times,
        "beat_strengths": beat_strengths,
    }


def discover_sfx_roles(sfx_dir: Optional[Path]) -> Dict[str, List[Path]]:
    """Scan an SFX directory and categorize real foley files by editorial role."""
    roles: Dict[str, List[Path]] = {"whoosh": [], "impact": [], "riser": [], "click": []}
    if not sfx_dir or not sfx_dir.exists():
        return roles
    for p in sorted(sfx_dir.rglob("*")):
        if not p.is_file() or p.suffix.lower() not in AUDIO_EXTS:
            continue
        low = p.name.lower()
        if any(k in low for k in ("riser", "swell", "buildup")):
            roles["riser"].append(p)
        elif any(k in low for k in ("impact", "boom", "sub", "drop", "hit", "punch")):
            roles["impact"].append(p)
        elif any(k in low for k in ("whoosh", "swish", "whip", "air_pass")):
            roles["whoosh"].append(p)
        elif any(k in low for k in ("click", "shutter", "snap", "tick")):
            roles["click"].append(p)
    return roles


def build_quantized_shot_grid(
    ref_shot_durs: Sequence[float],
    beat_times: Sequence[float],
    max_duration: Optional[float],
    fps: float,
) -> Tuple[List[float], List[float]]:
    """
    Preserve the reference's exact shot-duration pacing shape while snapping
    every cut boundary to the target music's beat grid for tight beat sync.
    Returns (cut_timestamps_s, shot_durations_s).
    """
    target_total = sum(ref_shot_durs)
    if max_duration is not None:
        target_total = min(target_total, max_duration)
    target_total = max(1.0 / fps, math.floor(target_total * fps + 1e-6) / fps)

    if not beat_times or len(beat_times) < 4:
        # Fallback: preserve reference shot durations directly
        cuts = [0.0]
        cur = 0.0
        for d in ref_shot_durs:
            nxt = snap_to_frame(cur + max(0.35, d), fps)
            if nxt > target_total - 0.35:
                break
            cuts.append(nxt)
            cur = nxt
        cuts.append(snap_to_frame(target_total, fps))
        durs = [round(cuts[i + 1] - cuts[i], 4) for i in range(len(cuts) - 1)]
        return cuts, durs

    # Snap each cumulative reference boundary to the nearest music beat
    beats_arr = np.array(beat_times, dtype=np.float64)
    cuts = [0.0]
    cum_ref = 0.0
    for d in ref_shot_durs:
        cum_ref += d
        if cum_ref >= target_total - 0.35:
            break
        idx = int(np.argmin(np.abs(beats_arr - cum_ref)))
        snapped = snap_to_frame(float(beats_arr[idx]), fps)
        if snapped - cuts[-1] >= 0.35 and snapped <= target_total - 0.35:
            cuts.append(snapped)

    # Ensure end boundary lands cleanly on a beat if one is close
    end_idx = int(np.argmin(np.abs(beats_arr - target_total)))
    end_t = float(beats_arr[end_idx]) if abs(float(beats_arr[end_idx]) - target_total) < 0.75 else target_total
    end_t = snap_to_frame(min(target_total, max(cuts[-1] + 0.5, end_t)), fps)
    cuts.append(end_t)
    durs = [round(cuts[i + 1] - cuts[i], 4) for i in range(len(cuts) - 1)]
    return cuts, durs


def render_image_to_clip(img_path: Path, out_mp4: Path, duration_s: float, w: int, h: int, fps: float) -> None:
    """Keep reference stills steady. Motion requires a reason."""
    cmd = [
        "ffmpeg", "-hide_banner", "-y",
        "-loop", "1", "-i", str(img_path),
        "-vf", (
            f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},fps={fps},"
            f"format=yuv420p"
        ),
        "-t", f"{duration_s:.4f}",
        "-c:v", "libx264", "-preset", "medium", "-crf", "17",
        "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-an", str(out_mp4),
    ]
    run_cmd(cmd, check=True)


def build_contact_sheet(video_path: Path, cut_times: Sequence[float], out_jpg: Path) -> None:
    """Create a crisp 4x3 studio contact sheet sampling the midpoint of rendered shots."""
    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        return
    fps = cap.get(cv2.CAP_PROP_FPS) or 24.0
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    dur = total_frames / fps if fps > 0 else 1.0

    # Pick up to 12 representative timestamps (midpoints of shots)
    sample_ts: List[Tuple[str, float]] = []
    if len(cut_times) >= 2:
        for i in range(len(cut_times) - 1):
            mid = 0.5 * (cut_times[i] + cut_times[i + 1])
            sample_ts.append((f"S{i+1:02d} {mid:.2f}s", mid))
    if len(sample_ts) > 12:
        idxs = np.linspace(0, len(sample_ts) - 1, 12).astype(int)
        sample_ts = [sample_ts[k] for k in idxs]
    elif len(sample_ts) < 6:
        sample_ts = [(f"{t:.2f}s", float(t)) for t in np.linspace(0.2, max(0.3, dur - 0.2), 8)]

    cols = 4
    rows = math.ceil(len(sample_ts) / cols)
    tile_w, tile_h = 400, 225
    # Adjust tile aspect if vertical video
    vw = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    vh = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    if vh > vw:
        tile_w, tile_h = 225, 400

    pad = 10
    canvas = Image.new("RGB", (cols * tile_w + (cols + 1) * pad, rows * tile_h + (rows + 1) * pad), (14, 14, 16))
    draw = ImageDraw.Draw(canvas)

    for idx, (label, ts) in enumerate(sample_ts):
        cap.set(cv2.CAP_PROP_POS_MSEC, ts * 1000.0)
        ok, frame = cap.read()
        if not ok or frame is None:
            continue
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        pil_img = Image.fromarray(rgb).resize((tile_w, tile_h), Image.Resampling.LANCZOS)
        r, c = divmod(idx, cols)
        x = pad + c * (tile_w + pad)
        y = pad + r * (tile_h + pad)
        canvas.paste(pil_img, (x, y))
        draw.rectangle([x + 6, y + 6, x + 116, y + 26], fill=(10, 10, 12))
        draw.text((x + 12, y + 10), label, fill=(240, 240, 242))

    cap.release()
    canvas.save(str(out_jpg), quality=88, optimize=True)


def master_audio_mix(
    music_path: Optional[Path],
    sfx_events: List[Dict[str, Any]],
    total_duration: float,
    target_lufs: float,
    out_wav: Path,
    drop_time_s: Optional[float] = None,
) -> Dict[str, Any]:
    """Mix music bed + real foley SFX events and apply 2-pass EBU R128 mastering."""
    tmp_dir = out_wav.parent
    raw_mix = tmp_dir / "raw_mix.wav"
    fade_out_start = max(0.0, total_duration - 0.8)

    inputs: List[str] = []
    filters: List[str] = []
    mix_labels: List[str] = []

    if music_path and music_path.exists():
        inputs.extend(["-stream_loop", "-1", "-t", f"{total_duration:.4f}", "-i", str(music_path.resolve())])
        dyn_expr = "0.88"
        if drop_time_s is not None and 0.8 < drop_time_s < total_duration - 0.8:
            notch_start = max(0.2, drop_time_s - 0.24)
            # Subtle build-up (-4.5 dB) -> 200 ms pre-drop breath notch -> full drop energy
            dyn_expr = (
                f"if(lt(t,{notch_start:.4f}),0.42,"
                f"if(lt(t,{drop_time_s:.4f}),0.12,1.00))"
            )
        filters.append(
            f"[0:a]aresample=48000,aformat=channel_layouts=stereo,"
            f"afade=t=in:st=0:d=0.20,afade=t=out:st={fade_out_start:.4f}:d=0.85,"
            f"volume='{dyn_expr}':eval=frame[m0]"
        )
        mix_labels.append("[m0]")
    else:
        inputs.extend(["-f", "lavfi", "-t", f"{total_duration:.4f}", "-i", "anullsrc=r=48000:cl=stereo"])
        filters.append("[0:a]anull[m0]")
        mix_labels.append("[m0]")

    for idx, ev in enumerate(sfx_events, start=1):
        sfx_p = Path(ev["path"])
        if not sfx_p.exists():
            continue
        delay_ms = max(0, int(round(ev["time_s"] * 1000.0)))
        gain = float(ev.get("gain", 0.55))
        max_len = float(ev.get("max_len_s", 1.8))
        inputs.extend(["-i", str(sfx_p.resolve())])
        filters.append(
            f"[{idx}:a]aresample=48000,aformat=channel_layouts=stereo,"
            f"atrim=0:{max_len:.3f},asetpts=PTS-STARTPTS,"
            f"volume={gain:.3f},adelay={delay_ms}|{delay_ms}[s{idx}]"
        )
        mix_labels.append(f"[s{idx}]")

    if len(mix_labels) > 1:
        filters.append(
            f"{''.join(mix_labels)}amix=inputs={len(mix_labels)}:duration=first:dropout_transition=0:normalize=0,"
            f"alimiter=limit=0.95:attack=5:release=50:latency=1[aout]"
        )
    else:
        filters.append("[m0]acopy[aout]")

    run_cmd([
        "ffmpeg", "-hide_banner", "-y",
        *inputs,
        "-filter_complex", ";".join(filters),
        "-map", "[aout]",
        "-t", f"{total_duration:.4f}",
        "-c:a", "pcm_s24le", "-ar", "48000", "-ac", "2",
        str(raw_mix),
    ], check=True)

    # 2-pass EBU R128 broadcast loudnorm (-14 LUFS, -1.5 dBTP, LRA 8)
    _, _, p1_err = run_cmd([
        "ffmpeg", "-hide_banner", "-y", "-i", str(raw_mix),
        "-af", f"loudnorm=I={target_lufs:.1f}:TP=-1.8:LRA=9:print_format=json",
        "-f", "null", "-",
    ])
    ln = parse_loudnorm_json(p1_err)
    if ln and ln.get("input_i") not in ("-inf", None):
        af = (
            f"loudnorm=I={target_lufs:.1f}:TP=-1.8:LRA=9:"
            f"measured_I={ln['input_i']}:measured_TP={ln['input_tp']}:"
            f"measured_LRA={ln['input_lra']}:measured_thresh={ln['input_thresh']}:"
            f"offset={ln['target_offset']}:linear=true"
        )
    else:
        af = f"loudnorm=I={target_lufs:.1f}:TP=-1.8:LRA=9"

    run_cmd([
        "ffmpeg", "-hide_banner", "-y", "-i", str(raw_mix),
        "-af", af,
        "-c:a", "pcm_s24le", "-ar", "48000", "-ac", "2",
        str(out_wav),
    ], check=True)
    return {"measured_pre_norm": ln, "sfx_count": len(sfx_events)}


def match_shots(clips, profile, cuts, durations, mode, prefs):
    """Prefer fresh material near the reference motion level, without inserting effects on a timer."""
    energies = profile.get("shot_motion_energy", [])
    mean = profile.get("mean_motion_energy", 0)
    used = {}
    last_fx_end = -math.inf
    selected = []
    for i, duration in enumerate(durations):
        target = energies[i] if i < len(energies) else mean
        candidates = [c for c in clips if c["media_type"] == "image" or c["duration_s"] + 0.0001 >= duration]
        if not candidates:
            raise ValueError(f"No source covers {duration:.2f}s at {cuts[i]:.2f}s. Supply a longer shot or a still.")
        if selected and len(candidates) > 1:
            candidates = [c for c in candidates if c["path"] != selected[-1]["media_path"]]

        def score(c, target=target):
            difference = abs(c["mean_motion"] - target) / max(5, c["mean_motion"], target)
            return (used.get(c["path"], 0), 0.65 * difference - 0.35 * c["quality_score"], c["path"])

        chosen = min(candidates, key=score)
        count = used.get(chosen["path"], 0)
        used[chosen["path"]] = count + 1
        action = target >= max(7, mean) and chosen["mean_motion"] >= 5
        start = 0.0
        if chosen["media_type"] == "video":
            center = chosen["peak_motion_s"] if action else chosen["best_in_s"] + 0.5
            start = max(0.0, min(chosen["duration_s"] - duration, center - duration/2 + count * duration))
        shot = {
            "slot": i+1, "name": f"Shot_{i+1:02d}_{Path(chosen['name']).stem[:22]}",
            "media_path": chosen["path"], "media_type": chosen["media_type"],
            "source_in_s": round(start, 4), "available_s": round(chosen["duration_s"] - start, 4),
            "duration_s": round(duration, 4), "timeline_in_s": round(cuts[i], 4),
            "quality_score": chosen["quality_score"], "peak_motion_s": chosen["peak_motion_s"],
            "crop": chosen.get("crop"), "role": "action" if action else "shot",
            "protected": not action,
            "selection_reason": (f"Reference motion {target:.1f}, source {chosen['mean_motion']:.1f}. "
                                 f"Used {count} times before this cut."),
        }
        last_fx_end = editorial.direct(shot, mode, prefs, last_fx_end)
        selected.append(shot)
    return selected


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Video Edit Lab: 1-Command Reference Style Recreation & Visual Clip Intelligence."
    )
    parser.add_argument("--reference", required=True, help="Path to reference video file")
    parser.add_argument("--clips", nargs="+", required=True, help="Folder of raw clips/images or explicit file paths")
    parser.add_argument("--output", required=True, help="Output directory for master, timeline, JSON reports, and contact sheet")
    parser.add_argument("--music", help="Optional music audio file (cuts quantize to its beat grid)")
    parser.add_argument("--sfx-dir", help="Optional directory of real foley SFX (whooshes, impacts, risers, clicks)")
    parser.add_argument("--aspect", default="16:9", choices=("16:9", "9:16"), help="Output aspect ratio (default: 16:9)")
    parser.add_argument("--fps", type=float, default=24.0, help="Target CFR frame rate (default: 24)")
    parser.add_argument("--fx", default="auto", choices=("auto", "none"), help="Kinetic FX mode (default: auto)")
    parser.add_argument("--lut", default="auto", choices=VALID_LUTS, help="Color LUT preset or auto-match reference mood (default: auto)")
    parser.add_argument("--max-duration", type=float, help="Optional maximum output duration in seconds")
    parser.add_argument("--target-lufs", type=float, default=-14.0, help="Target integrated loudness in LUFS (default: -14.0)")
    editorial.add_options(parser)
    args = parser.parse_args()
    if not 1 <= args.fps <= 240 or (args.max_duration is not None and not 1 / args.fps <= args.max_duration < math.inf):
        parser.error("Set a valid frame rate and a duration of at least one frame.")
    try:
        prefs = editorial.read_preferences(args.preferences)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))

    if shutil.which("ffmpeg") is None or shutil.which("ffprobe") is None:
        print("ERROR: ffmpeg and ffprobe must be installed on PATH.", file=sys.stderr)
        return 1

    ref_path = Path(args.reference).expanduser().resolve()
    if not ref_path.exists():
        print(f"ERROR: Reference video not found: {ref_path}", file=sys.stderr)
        return 1

    out_dir = Path(args.output).expanduser().resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    width, height = (1920, 1080) if args.aspect == "16:9" else (1080, 1920)
    fps = float(args.fps)

    # -------------------------------------------------------------------------
    # STAGE 1: Reference DNA Extraction
    # -------------------------------------------------------------------------
    print(f"[Stage 1/3] Extracting Reference DNA from {ref_path.name}...")
    ref_dna = extract_reference_dna(ref_path)
    ref_dna_path = out_dir / "reference_dna.json"
    ref_dna_path.write_text(json.dumps(ref_dna, indent=2), encoding="utf-8")
    print(
        f"  Pacing: {ref_dna['pacing']['shot_count']} shots | "
        f"ASL={ref_dna['pacing']['avg_shot_len_s']}s | curve={ref_dna['pacing']['pacing_curve']} | "
        f"BPM={ref_dna['rhythm']['bpm']} | rec_lut={ref_dna['visual_profile']['recommended_lut']}"
    )

    # -------------------------------------------------------------------------
    # STAGE 2: Visual Clip Intelligence
    # -------------------------------------------------------------------------
    print("[Stage 2/3] Scoring user clips for sharpness, peak motion, exposure, and color...")
    media_paths = discover_media(args.clips)
    scored_clips = score_clips(media_paths)

    # The reference supplies a pacing grid. Input media supplies the shots.
    music_path = Path(args.music).expanduser().resolve() if args.music else None
    music_info: Dict[str, Any] = {"bpm": ref_dna["rhythm"].get("bpm") or 120.0, "beat_times_s": [], "beat_strengths": []}
    if music_path and not music_path.is_file():
        parser.error(f"Music file not found: {music_path}")
    if music_path and music_path.exists():
        music_info = analyze_music_beats(
            music_path,
            max_dur=args.max_duration or ref_dna["metadata"]["duration_s"] or 15.0,
        )
        print(f"  Music: {music_path.name} | detected {music_info['bpm']} BPM ({len(music_info['beat_times_s'])} beats)")

    ref_shot_durs = ref_dna["pacing"]["shot_durations_s"] or [1.2] * 8
    cuts, shot_durs = build_quantized_shot_grid(
        ref_shot_durs=ref_shot_durs,
        beat_times=music_info["beat_times_s"],
        max_duration=args.max_duration,
        fps=fps,
    )
    total_duration = round(cuts[-1], 6)

    # Determine the strongest drop cut index (fastest transition or strongest beat onset)
    drop_idx = len(shot_durs) // 2
    if len(shot_durs) >= 4:
        # Find where shot length drops sharply or mid-section acceleration peaks
        best_drop_score = -1.0
        for i in range(1, len(shot_durs) - 1):
            pace_jump = (shot_durs[i - 1] - shot_durs[i]) / max(0.2, shot_durs[i - 1])
            ref_e = ref_dna["visual_profile"]["shot_motion_energy"]
            e_boost = ref_e[i] if i < len(ref_e) else 0.0
            sc = pace_jump * 2.0 + e_boost * 0.05
            if sc > best_drop_score:
                best_drop_score = sc
                drop_idx = i

    selected_plan = match_shots(scored_clips, ref_dna["visual_profile"], cuts, shot_durs, args.fx, prefs)
    editorial.write_decisions(out_dir, selected_plan)

    clip_intel_report = {
        "total_clips_scanned": len(scored_clips),
        "ranked_clips": scored_clips,
        "timeline_assignments": selected_plan,
        "drop_slot": drop_idx + 1,
        "drop_time_s": round(cuts[drop_idx], 4),
    }
    clip_intel_path = out_dir / "clip_intelligence.json"
    clip_intel_path.write_text(json.dumps(clip_intel_report, indent=2), encoding="utf-8")
    cropped = [c for c in scored_clips if c.get("crop")]
    for c in cropped:
        cb = c["crop"]
        print(f"  Auto-crop {c['name']}: baked-in {cb['kind']} bars -> {cb['ffmpeg_crop']}")
    print(f"  Scored {len(scored_clips)} clips -> planned {len(selected_plan)} shots ({total_duration:.2f}s, drop at {cuts[drop_idx]:.2f}s)")

    # -------------------------------------------------------------------------
    if args.plan_only:
        return 0

    # STAGE 3: Render Original Remix + Audio Master + Editable NLE Timeline
    # -------------------------------------------------------------------------
    print("[Stage 3/3] Rendering kinetic segments, grading, audio mastering, and NLE timelines...")
    tmp_dir = Path(tempfile.mkdtemp(prefix="vel_recreate_"))
    try:
        lut_preset = args.lut
        if lut_preset == "auto":
            lut_preset = ref_dna["visual_profile"].get("recommended_lut", "log_to_rec709_clean")

        lut_path: Optional[Path] = None
        if lut_preset != "none":
            lut_path = out_dir / f"grade_{lut_preset}.cube"
            run_cmd([
                sys.executable, str(SCRIPTS_DIR / "build_lut.py"),
                "--preset", lut_preset,
                "--out", str(lut_path),
            ], check=True)

        v_inputs: List[str] = []
        v_filters: List[str] = []
        for idx, seg in enumerate(selected_plan):
            src_media = Path(seg["media_path"])
            if seg["media_type"] == "image":
                img_clip = tmp_dir / f"img_{idx:03d}.mp4"
                render_image_to_clip(src_media, img_clip, seg["duration_s"], width, height, fps)
                src_media = img_clip
                seg_in = 0.0
            else:
                seg_in = seg["source_in_s"]

            if seg["fx"]:
                fx_out = tmp_dir / f"fx_{idx:03d}.mp4"
                fx_mod.render_kinetic_segment(
                    input_path=src_media,
                    crop=seg.get("crop") if seg["media_type"] == "video" else None,
                    output_path=fx_out,
                    effects=seg["fx"],
                    source_in_s=seg_in,
                    output_duration_s=seg["duration_s"],
                    width=width,
                    height=height,
                    fps=fps,
                    **seg["fx_params"],
                )
                v_inputs.extend(["-i", str(fx_out)])
                v_filters.append(f"[{idx}:v]{editorial.frame_filter(seg['duration_s'], fps)}[v{idx}]")
            else:
                v_inputs.extend([
                    "-ss", f"{seg_in:.4f}",
                    "-t", f"{seg['duration_s']:.4f}",
                    "-i", str(src_media),
                ])
                v_filters.append(
                    f"[{idx}:v]{crop_filter_prefix(seg.get('crop'))}"
                    f"scale={width}:{height}:force_original_aspect_ratio=increase,"
                    f"crop={width}:{height},{editorial.frame_filter(seg['duration_s'], fps)}[v{idx}]"
                )

        concat_str = "".join(f"[v{i}]" for i in range(len(selected_plan)))
        v_filters.append(f"{concat_str}concat=n={len(selected_plan)}:v=1:a=0[vbase]")
        curr_v = "vbase"
        if lut_path and lut_path.exists():
            v_filters.append(f"[{curr_v}]lut3d=file='{escape_ffmpeg_filter_path(lut_path)}'[vlut]")
            curr_v = "vlut"

        video_only = tmp_dir / "video_only.mp4"
        run_cmd([
            "ffmpeg", "-hide_banner", "-y",
            *v_inputs,
            "-filter_complex", ";".join(v_filters),
            "-map", f"[{curr_v}]",
            "-t", f"{total_duration:.4f}",
            "-c:v", "libx264", "-preset", "medium", "-crf", "17",
            "-pix_fmt", "yuv420p",
            "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
            "-r", str(fps), "-vsync", "cfr",
            "-an", str(video_only),
        ], check=True)

        # Build real foley SFX cues from --sfx-dir
        sfx_roles = discover_sfx_roles(Path(args.sfx_dir).expanduser().resolve() if args.sfx_dir else None)
        sfx_events: List[Dict[str, Any]] = []
        drop_t = cuts[drop_idx]
        # Only add foley at a real movement, and leave a quiet reference quiet.
        accents = [i for i, shot in enumerate(selected_plan) if "velocity_ramp" in shot["fx"]]
        has_drop = drop_idx in accents
        if has_drop and sfx_roles["riser"] and drop_t >= 0.9:
            sfx_events.append({
                "role": "riser",
                "path": str(sfx_roles["riser"][0]),
                "time_s": round(max(0.0, drop_t - 1.1), 4),
                "gain": 0.42,
                "max_len_s": 1.15,
            })
        if has_drop and sfx_roles["impact"]:
            sfx_events.append({
                "role": "impact",
                "path": str(sfx_roles["impact"][0]),
                "time_s": round(drop_t, 4),
                "gain": 0.68,
                "max_len_s": 1.5,
            })
        if sfx_roles["whoosh"]:
            for w_idx, i in enumerate(i for i in accents if i != drop_idx and i > 0):
                sfx_events.append({
                    "role": "whoosh",
                    "path": str(sfx_roles["whoosh"][w_idx % len(sfx_roles["whoosh"])]),
                    "time_s": round(max(0.0, cuts[i] - 0.08), 4),
                    "gain": 0.36,
                    "max_len_s": 0.75,
                })

        master_wav = tmp_dir / "master_audio.wav"
        master_audio_mix(music_path, sfx_events, total_duration, args.target_lufs, master_wav, drop_time_s=drop_t if has_drop else None)

        master_mp4 = out_dir / "recreated_master.mp4"
        run_cmd([
            "ffmpeg", "-hide_banner", "-y",
            "-i", str(video_only),
            "-i", str(master_wav),
            "-map", "0:v:0", "-map", "1:a:0",
            "-c:v", "copy",
            "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-ac", "2",
            "-movflags", "+faststart",
            str(master_mp4),
        ], check=True)

        editorial.verify_frames(master_mp4, selected_plan, fps)
        review = cut_review.inspect_joins(master_mp4, selected_plan, fps, out_dir)
        print(f"Cut review     : {review['flagged']} of {len(review['joins'])} joins flagged in cut_review.json")

        # Export editable NLE timelines (.otio, .fcpxml, .edl)
        timeline_plan = {
            "timeline_name": "timeline",
            "fps": fps,
            "width": width,
            "height": height,
            "tracks": {
                "V1_A_ROLL": [
                    {
                        "name": s["name"],
                        "media_path": s["media_path"],
                        "source_duration_s": round(s["source_in_s"] + s["available_s"], 4),
                        "source_in_s": s["source_in_s"],
                        "duration_s": s["duration_s"],
                        "timeline_in_s": s["timeline_in_s"],
                    }
                    for s in selected_plan
                ],
                "V2_B_ROLL": [],
                "V3_GRAPHICS": [],
                "A1_DIALOGUE": [],
                "A3_FOLEY_SFX": [
                    {
                        "name": f"SFX_{ev['role']}_{i+1:02d}",
                        "media_path": ev["path"],
                        "source_in_s": 0.0,
                        "duration_s": ev["max_len_s"],
                        "timeline_in_s": ev["time_s"],
                    }
                    for i, ev in enumerate(sfx_events)
                ],
                "A5_AMBIENCE": [],
                "A7_MUSIC": (
                    [{
                        "name": f"Music_{music_path.stem[:24]}",
                        "media_path": str(music_path),
                        "source_in_s": 0.0,
                        "duration_s": total_duration,
                        "timeline_in_s": 0.0,
                    }]
                    if music_path and music_path.exists()
                    else []
                ),
            },
            "markers": [
                {"name": "Start", "time_s": 0.0, "color": "GREEN", "comment": "Opening frame"},
                *[{"name": s["name"], "time_s": s["timeline_in_s"], "color": "BLUE",
                   "comment": s["selection_reason"] + " " + s["effect_reason"]} for s in selected_plan],
            ],
        }
        plan_json = out_dir / "timeline_plan.json"
        plan_json.write_text(json.dumps(timeline_plan, indent=2), encoding="utf-8")
        run_cmd([
            sys.executable, str(SCRIPTS_DIR / "export_otio.py"),
            "--input", str(plan_json),
            "--out-dir", str(out_dir),
            "--formats", "otio,fcpxml,edl",
        ], check=True)

        # Generate visual contact sheet
        contact_jpg = out_dir / "contact_sheet.jpg"
        build_contact_sheet(master_mp4, cuts, contact_jpg)

        print("\n=== RECREATE STYLE COMPLETE ===")
        print(f"Master MP4     : {master_mp4}")
        print(f"NLE Timelines  : {out_dir / 'timeline.otio'} (.fcpxml, .edl)")
        print(f"Reference DNA  : {ref_dna_path}")
        print(f"Clip Intel     : {clip_intel_path}")
        print(f"Contact Sheet  : {contact_jpg}")
        print(f"LUT Applied    : {lut_preset} | SFX Cues: {len(sfx_events)} | Duration: {total_duration:.2f}s")
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)

    return 0


if __name__ == "__main__":
    sys.exit(main())
