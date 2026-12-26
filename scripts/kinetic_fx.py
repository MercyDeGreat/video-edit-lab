#!/usr/bin/env python3
"""
Video Edit Lab: Studio Kinetic FX Engine (kinetic_fx.py)

Renders genuine CapCut/After Effects-grade kinetic effects with zero black
edge leaks, zero generational re-encoding loss, and broadcast Rec.709 output:
  - velocity_ramp   : Smooth C2 S-curve velocity speed ramp with dense optical-flow
                      slow-motion interpolation and shutter-angle motion blur on fast ramps.
  - punch_zoom      : Beat-synced fast-attack / exponential ease-out zoom punch-in.
  - impact_shake    : Damped physical lens-hit camera shake (translation + micro-rotation)
                      with automatic safety overscale (zero black borders).
  - flash_hit       : Warm highlights-only optical halation / exposure bloom hit
                      (never harsh flat white strobe frames).
  - directional_blur: Oriented shutter-smear whip blur on transition edges or beats.

Provides both a clean Python API (imported by run_pipeline.py and recreate_style.py)
and a standalone CLI.

Author: Video Edit Lab (@MercyDeGreat)
"""

from __future__ import annotations

import argparse
import math
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

import cv2
import numpy as np


VALID_EFFECTS = (
    "velocity_ramp",
    "punch_zoom",
    "impact_shake",
    "flash_hit",
    "directional_blur",
)

EFFECT_ALIASES = {
    "velocity-ramp": "velocity_ramp",
    "velocity_ramp": "velocity_ramp",
    "punch-zoom": "punch_zoom",
    "punch_zoom": "punch_zoom",
    "beat_punch_zoom": "punch_zoom",
    "impact-shake": "impact_shake",
    "impact_shake": "impact_shake",
    "flash-hit": "flash_hit",
    "flash_hit": "flash_hit",
    "flash_transition": "flash_hit",
    "halation_hit": "flash_hit",
    "directional-blur": "directional_blur",
    "directional_blur": "directional_blur",
}


def normalize_effect_name(name: str) -> str:
    key = name.strip().lower()
    if key not in EFFECT_ALIASES:
        raise ValueError(f"Unknown kinetic effect '{name}'. Valid: {', '.join(VALID_EFFECTS)}")
    return EFFECT_ALIASES[key]


def _probe_video_basic(path: Path) -> Dict[str, Any]:
    cap = cv2.VideoCapture(str(path))
    if not cap.isOpened():
        raise RuntimeError(f"Cannot open video: {path}")
    fps = cap.get(cv2.CAP_PROP_FPS) or 24.0
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    cap.release()
    duration_s = frame_count / fps if fps > 0 and frame_count > 0 else 0.0
    return {
        "fps": float(fps),
        "width": width,
        "height": height,
        "frame_count": frame_count,
        "duration_s": float(duration_s),
    }


def _fit_cover(frame: np.ndarray, target_w: int, target_h: int) -> np.ndarray:
    h, w = frame.shape[:2]
    if w == target_w and h == target_h:
        return frame
    scale = max(target_w / float(w), target_h / float(h))
    new_w = max(target_w, int(round(w * scale)))
    new_h = max(target_h, int(round(h * scale)))
    interp = cv2.INTER_AREA if scale < 1.0 else cv2.INTER_CUBIC
    resized = cv2.resize(frame, (new_w, new_h), interpolation=interp)
    x0 = (new_w - target_w) // 2
    y0 = (new_h - target_h) // 2
    return resized[y0 : y0 + target_h, x0 : x0 + target_w]


def _read_source_frames(
    path: Path,
    start_s: float,
    end_s: float,
    target_w: int,
    target_h: int,
    crop: Optional[Dict[str, Any]] = None,
) -> Tuple[List[np.ndarray], float]:
    """Decode a slice of source frames into memory at target resolution.

    Optional crop ({"x", "y", "w", "h"} in source pixels) removes baked-in
    letterbox/pillarbox bars before the cover-fit to the target canvas.
    """
    cap = cv2.VideoCapture(str(path))
    if not cap.isOpened():
        raise RuntimeError(f"Cannot open video: {path}")
    src_fps = cap.get(cv2.CAP_PROP_FPS) or 24.0
    if start_s > 0.0:
        cap.set(cv2.CAP_PROP_POS_MSEC, start_s * 1000.0)

    frames: List[np.ndarray] = []
    max_frames = max(2, int(math.ceil((end_s - start_s) * src_fps)) + 4)
    for _ in range(max_frames):
        ok, frame = cap.read()
        if not ok or frame is None:
            break
        if crop:
            fh, fw = frame.shape[:2]
            cx = max(0, min(int(crop["x"]), fw - 2))
            cy = max(0, min(int(crop["y"]), fh - 2))
            cw = max(2, min(int(crop["w"]), fw - cx))
            ch = max(2, min(int(crop["h"]), fh - cy))
            frame = frame[cy : cy + ch, cx : cx + cw]
        frames.append(_fit_cover(frame, target_w, target_h))
    cap.release()
    if not frames:
        raise RuntimeError(f"No frames decoded from {path} ({start_s:.2f}s..{end_s:.2f}s)")
    return frames, float(src_fps)


def _optical_flow_blend(
    f0: np.ndarray,
    f1: np.ndarray,
    alpha: float,
    flow_cache: Dict[Tuple[int, int], Tuple[np.ndarray, np.ndarray]],
    idx0: int,
    idx1: int,
) -> np.ndarray:
    """Silky optical-flow frame interpolation for slow-motion portions of a velocity ramp."""
    if alpha <= 0.02:
        return f0
    if alpha >= 0.98:
        return f1
    if idx0 == idx1:
        return f0

    h, w = f0.shape[:2]
    key = (idx0, idx1)
    if key not in flow_cache:
        # Compute dense Farneback optical flow at 1/2 resolution for speed and smooth vectors
        scale = 0.5 if max(w, h) >= 720 else 1.0
        sw, sh = max(64, int(w * scale)), max(64, int(h * scale))
        g0 = cv2.cvtColor(cv2.resize(f0, (sw, sh), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
        g1 = cv2.cvtColor(cv2.resize(f1, (sw, sh), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
        flow_fwd = cv2.calcOpticalFlowFarneback(
            g0, g1, None,
            pyr_scale=0.5, levels=3, winsize=15, iterations=3, poly_n=5, poly_sigma=1.2, flags=0,
        )
        flow_bwd = cv2.calcOpticalFlowFarneback(
            g1, g0, None,
            pyr_scale=0.5, levels=3, winsize=15, iterations=3, poly_n=5, poly_sigma=1.2, flags=0,
        )
        if scale != 1.0:
            flow_fwd = cv2.resize(flow_fwd, (w, h), interpolation=cv2.INTER_LINEAR) * (1.0 / scale)
            flow_bwd = cv2.resize(flow_bwd, (w, h), interpolation=cv2.INTER_LINEAR) * (1.0 / scale)
        # Keep cache bounded so memory stays lean on long clips
        if len(flow_cache) > 48:
            flow_cache.clear()
        flow_cache[key] = (flow_fwd.astype(np.float32), flow_bwd.astype(np.float32))

    flow_fwd, flow_bwd = flow_cache[key]
    grid_x, grid_y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))

    # Bidirectional warp toward intermediate time alpha
    map0_x = grid_x - alpha * flow_fwd[:, :, 0]
    map0_y = grid_y - alpha * flow_fwd[:, :, 1]
    map1_x = grid_x - (1.0 - alpha) * flow_bwd[:, :, 0]
    map1_y = grid_y - (1.0 - alpha) * flow_bwd[:, :, 1]

    w0 = cv2.remap(f0, map0_x, map0_y, interpolation=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
    w1 = cv2.remap(f1, map1_x, map1_y, interpolation=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
    return cv2.addWeighted(w0, 1.0 - alpha, w1, alpha, 0.0)


def compute_velocity_curve(
    num_out_frames: int,
    out_fps: float,
    src_frame_count: int,
    src_fps: float,
    peak_ratio: float = 0.5,
    fast_speed: float = 2.8,
    slow_speed: float = 0.42,
    sigma: float = 0.19,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Build a smooth C2 S-curve velocity profile:
      fast ramp-in -> silky slow-mo dip at peak_ratio -> fast ramp-out.
    Returns (src_frame_indices, instantaneous_speeds) for every output frame.
    """
    u = np.linspace(0.0, 1.0, max(2, num_out_frames), dtype=np.float64)
    dip = np.exp(-0.5 * ((u - peak_ratio) / max(0.06, sigma)) ** 2)
    speeds = fast_speed - (fast_speed - slow_speed) * dip

    # Integrate speed curve to source time
    dt_out = 1.0 / max(1.0, out_fps)
    src_times = np.cumsum(speeds * dt_out)
    src_times -= src_times[0]

    max_src_t = max(0.0, (src_frame_count - 1.001) / max(1.0, src_fps))
    if src_times[-1] > max_src_t and src_times[-1] > 1e-6:
        # Fit gracefully into available source footage without clipping the end
        scale = max_src_t / src_times[-1]
        src_times *= scale
        speeds *= scale

    src_indices = np.clip(src_times * src_fps, 0.0, max(0.0, src_frame_count - 1.001))
    return src_indices, speeds


def apply_punch_zoom_frame(
    frame: np.ndarray,
    t_s: float,
    hit_times: Sequence[float],
    max_zoom: float = 1.14,
    attack_s: float = 0.055,
    decay_s: float = 0.28,
    center: Tuple[float, float] = (0.5, 0.5),
) -> np.ndarray:
    """Fast-attack, smooth ease-out beat punch-zoom. Strictly zoom >= 1.0 (zero black edges)."""
    zoom = 1.0
    for tb in hit_times:
        dt = t_s - tb
        if 0.0 <= dt <= attack_s + decay_s * 3.0:
            if dt < attack_s and attack_s > 1e-4:
                p = dt / attack_s
                env = 1.0 - (1.0 - p) ** 2
            else:
                env = math.exp(-(dt - attack_s) / max(0.03, decay_s))
            zoom = max(zoom, 1.0 + (max_zoom - 1.0) * env)

    if zoom <= 1.0005:
        return frame

    h, w = frame.shape[:2]
    cx = w * center[0]
    cy = h * center[1]
    mat = cv2.getRotationMatrix2D((cx, cy), 0.0, zoom)
    return cv2.warpAffine(
        frame, mat, (w, h),
        flags=cv2.INTER_CUBIC,
        borderMode=cv2.BORDER_REFLECT_101,
    )


def apply_impact_shake_frame(
    frame: np.ndarray,
    t_s: float,
    hit_times: Sequence[float],
    amplitude_px: float = 14.0,
    rot_deg: float = 0.85,
    decay_s: float = 0.20,
    freq_hz: float = 21.0,
) -> np.ndarray:
    """Damped physical lens-hit shake with automatic safety overscale (zero black borders)."""
    dx = 0.0
    dy = 0.0
    angle = 0.0
    active_env = 0.0

    for idx, tb in enumerate(hit_times):
        dt = t_s - tb
        if 0.0 <= dt <= decay_s * 3.5:
            env = math.exp(-dt / max(0.03, decay_s))
            phase = idx * 1.37
            dx += amplitude_px * env * math.sin(2.0 * math.pi * freq_hz * dt + phase)
            dy += 0.72 * amplitude_px * env * math.cos(2.0 * math.pi * (freq_hz * 1.19) * dt + phase)
            angle += rot_deg * env * math.sin(2.0 * math.pi * (freq_hz * 0.83) * dt + phase)
            active_env = max(active_env, env)

    if active_env < 0.01:
        return frame

    h, w = frame.shape[:2]
    # Compute exact overscale margin so rotated + shifted edges never expose border pixels
    rad = math.radians(abs(angle))
    rot_pad = (w * math.sin(rad) + h * (1.0 - math.cos(rad))) / float(min(w, h))
    trans_pad = 2.0 * (abs(dx) / float(w) + abs(dy) / float(h))
    safety_scale = 1.0 + max(0.025, rot_pad + trans_pad + 0.015) * min(1.0, active_env * 1.8)

    mat = cv2.getRotationMatrix2D((w * 0.5, h * 0.5), angle, safety_scale)
    mat[0, 2] += dx
    mat[1, 2] += dy
    return cv2.warpAffine(
        frame, mat, (w, h),
        flags=cv2.INTER_CUBIC,
        borderMode=cv2.BORDER_REFLECT_101,
    )


def apply_flash_hit_frame(
    frame: np.ndarray,
    t_s: float,
    hit_times: Sequence[float],
    intensity: float = 0.62,
    decay_s: float = 0.14,
    warmth_bgr: Tuple[float, float, float] = (0.76, 0.96, 1.18),
) -> np.ndarray:
    """Warm highlights-only optical halation / exposure bloom hit (never flat white strobe)."""
    env = 0.0
    for tb in hit_times:
        dt = t_s - tb
        if 0.0 <= dt <= decay_s * 3.5:
            env = max(env, math.exp(-dt / max(0.025, decay_s)))

    if env < 0.015:
        return frame

    h, w = frame.shape[:2]
    img = frame.astype(np.float32) / 255.0

    # Extract bright highlights only so shadows stay rich and cinematic
    luma = 0.114 * img[:, :, 0] + 0.587 * img[:, :, 1] + 0.299 * img[:, :, 2]
    mask = np.clip((luma - 0.42) / 0.58, 0.0, 1.0)[:, :, None]
    highlights = img * mask

    ksize = max(15, int(round(min(w, h) * 0.045)) | 1)
    bloom = cv2.GaussianBlur(highlights, (ksize, ksize), 0)

    # Apply warm Kodak-style film burn tint to the optical bloom
    tint = np.array(warmth_bgr, dtype=np.float32)[None, None, :]
    bloom_warm = np.clip(bloom * tint * (intensity * env * 1.45), 0.0, 1.0)

    # Gentle exposure lift + screen blend for organic optical rolloff
    lift = 1.0 + 0.28 * intensity * env
    base = np.clip(img * lift, 0.0, 1.0)
    out = 1.0 - (1.0 - base) * (1.0 - bloom_warm)
    return np.clip(out * 255.0, 0, 255).astype(np.uint8)


def _motion_blur_kernel(length: int, angle_deg: float) -> np.ndarray:
    k = max(3, int(length) | 1)
    kernel = np.zeros((k, k), dtype=np.float32)
    kernel[k // 2, :] = 1.0 / float(k)
    mat = cv2.getRotationMatrix2D((k * 0.5, k * 0.5), angle_deg, 1.0)
    rotated = cv2.warpAffine(kernel, mat, (k, k))
    s = float(rotated.sum())
    if s > 1e-6:
        rotated /= s
    return rotated


def apply_directional_blur_frame(
    frame: np.ndarray,
    t_s: float,
    total_dur_s: float,
    hit_times: Sequence[float],
    angle_deg: float = 0.0,
    strength_px: int = 24,
    window_s: float = 0.12,
) -> np.ndarray:
    """Oriented shutter-smear whip blur on transition edges or hit timestamps."""
    env = 0.0
    for tb in hit_times:
        dt = abs(t_s - tb)
        if dt < window_s:
            env = max(env, 0.5 * (1.0 + math.cos(math.pi * dt / max(0.02, window_s))))
    if total_dur_s > 0.35 and (total_dur_s - t_s) < window_s * 0.75:
        d_end = total_dur_s - t_s
        env = max(env, 0.5 * (1.0 + math.cos(math.pi * d_end / max(0.02, window_s * 0.75))))

    klen = int(round(strength_px * env))
    if klen < 3:
        return frame
    kernel = _motion_blur_kernel(klen, angle_deg)
    return cv2.filter2D(frame, -1, kernel)


def render_kinetic_segment(
    input_path: Path,
    output_path: Path,
    effects: Sequence[str],
    *,
    source_in_s: float = 0.0,
    output_duration_s: Optional[float] = None,
    width: Optional[int] = None,
    height: Optional[int] = None,
    fps: float = 24.0,
    hit_times: Optional[Sequence[float]] = None,
    peak_ratio: float = 0.5,
    fast_speed: float = 2.8,
    slow_speed: float = 0.42,
    max_zoom: float = 1.14,
    shake_px: float = 14.0,
    flash_intensity: float = 0.62,
    blur_angle_deg: float = 0.0,
    blur_strength_px: int = 24,
    keep_audio: bool = False,
    crop: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """
    Single-pass decode -> kinetic FX chain -> H.264 Rec.709 encode.
    Zero intermediate generational loss and zero black border artifacts.
    """
    fx_list = [normalize_effect_name(e) for e in effects]
    info = _probe_video_basic(input_path)
    out_w = int(width or info["width"])
    out_h = int(height or info["height"])
    # Ensure even dimensions for yuv420p
    out_w = out_w - (out_w % 2)
    out_h = out_h - (out_h % 2)

    avail_src = max(0.25, info["duration_s"] - source_in_s)
    target_dur = float(output_duration_s) if output_duration_s else min(avail_src, 3.0)
    num_out_frames = max(2, int(round(target_dur * fps)))

    has_vel = "velocity_ramp" in fx_list
    # Velocity ramp consumes more source duration during fast ramp segments
    src_span = min(avail_src, target_dur * (2.2 if has_vel else 1.08) + 0.25)
    src_frames, src_fps = _read_source_frames(
        input_path, source_in_s, source_in_s + src_span, out_w, out_h, crop=crop
    )

    if has_vel:
        src_indices, inst_speeds = compute_velocity_curve(
            num_out_frames=num_out_frames,
            out_fps=fps,
            src_frame_count=len(src_frames),
            src_fps=src_fps,
            peak_ratio=peak_ratio,
            fast_speed=fast_speed,
            slow_speed=slow_speed,
        )
    else:
        max_idx = max(0.0, len(src_frames) - 1.001)
        t_out = np.arange(num_out_frames, dtype=np.float64) / float(fps)
        src_indices = np.clip(t_out * src_fps, 0.0, max_idx)
        inst_speeds = np.ones(num_out_frames, dtype=np.float64)

    hits = list(hit_times) if hit_times is not None else [0.0]

    output_path.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "ffmpeg", "-hide_banner", "-y",
        "-f", "rawvideo",
        "-vcodec", "rawvideo",
        "-pix_fmt", "bgr24",
        "-s", f"{out_w}x{out_h}",
        "-r", f"{fps:.6f}",
        "-i", "-",
    ]
    if keep_audio and not has_vel:
        cmd.extend(["-ss", f"{source_in_s:.4f}", "-t", f"{target_dur:.4f}", "-i", str(input_path)])
        cmd.extend(["-map", "0:v:0", "-map", "1:a:0?", "-c:a", "aac", "-b:a", "192k", "-shortest"])
    else:
        cmd.extend(["-an"])

    cmd.extend([
        "-c:v", "libx264", "-preset", "medium", "-crf", "17",
        "-pix_fmt", "yuv420p",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-movflags", "+faststart",
        str(output_path),
    ])

    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    flow_cache: Dict[Tuple[int, int], Tuple[np.ndarray, np.ndarray]] = {}

    try:
        for i in range(num_out_frames):
            t_s = i / float(fps)
            s_idx = float(src_indices[i])
            spd = float(inst_speeds[i])
            i0 = int(math.floor(s_idx))
            i1 = min(len(src_frames) - 1, i0 + 1)
            alpha = s_idx - i0

            if has_vel and spd < 0.85 and i0 != i1:
                # Slow-motion zone: dense optical-flow interpolation
                frame = _optical_flow_blend(src_frames[i0], src_frames[i1], alpha, flow_cache, i0, i1)
            elif has_vel and spd > 1.35:
                # Fast ramp zone: 180-degree shutter-angle temporal motion blur
                shutter_half = min(2.5, 0.45 * spd)
                sub_offsets = (-shutter_half, -0.5 * shutter_half, 0.0, 0.5 * shutter_half, shutter_half)
                weights = (0.12, 0.23, 0.30, 0.23, 0.12)
                acc = np.zeros((out_h, out_w, 3), dtype=np.float32)
                for off, wt in zip(sub_offsets, weights):
                    k = int(round(np.clip(s_idx + off, 0, len(src_frames) - 1)))
                    acc += src_frames[k].astype(np.float32) * wt
                frame = np.clip(acc, 0, 255).astype(np.uint8)
            else:
                if alpha < 0.05 or i0 == i1:
                    frame = src_frames[i0].copy()
                else:
                    frame = cv2.addWeighted(src_frames[i0], 1.0 - alpha, src_frames[i1], alpha, 0.0)

            for fx in fx_list:
                if fx == "punch_zoom":
                    frame = apply_punch_zoom_frame(frame, t_s, hits, max_zoom=max_zoom)
                elif fx == "impact_shake":
                    frame = apply_impact_shake_frame(frame, t_s, hits, amplitude_px=shake_px)
                elif fx == "flash_hit":
                    frame = apply_flash_hit_frame(frame, t_s, hits, intensity=flash_intensity)
                elif fx == "directional_blur":
                    frame = apply_directional_blur_frame(
                        frame, t_s, target_dur, hits,
                        angle_deg=blur_angle_deg, strength_px=blur_strength_px,
                    )

            assert proc.stdin is not None
            proc.stdin.write(frame.tobytes())
    finally:
        if proc.stdin:
            proc.stdin.close()
        stderr_bytes = proc.stderr.read() if proc.stderr else b""
        ret = proc.wait()
        if ret != 0:
            raise RuntimeError(f"FFmpeg encode failed ({ret}): {stderr_bytes.decode('utf-8', 'replace')[-600:]}")

    return {
        "output": str(output_path),
        "effects": fx_list,
        "width": out_w,
        "height": out_h,
        "fps": fps,
        "frames": num_out_frames,
        "duration_s": round(num_out_frames / float(fps), 4),
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Video Edit Lab: Studio Kinetic FX Engine (velocity ramps, beat punch-zooms, impact shake, optical flash, whip blur)."
    )
    parser.add_argument("--input", required=True, help="Input video file path")
    parser.add_argument(
        "--effect",
        required=True,
        help="Effect name or comma-separated chain: velocity-ramp, punch-zoom, impact-shake, flash-hit, directional-blur",
    )
    parser.add_argument("--output", required=True, help="Output MP4 file path")
    parser.add_argument("--start", type=float, default=0.0, help="Source start time in seconds (default: 0.0)")
    parser.add_argument("--duration", type=float, help="Target output duration in seconds")
    parser.add_argument("--fps", type=float, default=24.0, help="Output CFR frame rate (default: 24)")
    parser.add_argument("--width", type=int, help="Optional output width")
    parser.add_argument("--height", type=int, help="Optional output height")
    parser.add_argument("--hits", default="0.0", help="Comma-separated hit/beat timestamps in seconds (default: 0.0)")
    parser.add_argument("--peak-ratio", type=float, default=0.5, help="Normalized position (0..1) of slow-mo peak for velocity-ramp (default: 0.5)")
    parser.add_argument("--fast-speed", type=float, default=2.8, help="Fast ramp speed multiplier (default: 2.8)")
    parser.add_argument("--slow-speed", type=float, default=0.42, help="Slow-mo dip speed multiplier (default: 0.42)")
    parser.add_argument("--max-zoom", type=float, default=1.14, help="Max zoom factor for punch-zoom (default: 1.14)")
    parser.add_argument("--shake-px", type=float, default=14.0, help="Peak pixel amplitude for impact-shake (default: 14.0)")
    parser.add_argument("--flash-intensity", type=float, default=0.62, help="Bloom intensity for flash-hit (default: 0.62)")
    parser.add_argument("--blur-angle", type=float, default=0.0, help="Angle in degrees for directional-blur (default: 0.0)")
    parser.add_argument("--blur-strength", type=int, default=24, help="Kernel length in px for directional-blur (default: 24)")
    parser.add_argument("--keep-audio", action="store_true", help="Keep original audio when velocity-ramp is not active")
    args = parser.parse_args()

    effects = [e.strip() for e in args.effect.split(",") if e.strip()]
    hits = [float(x.strip()) for x in args.hits.split(",") if x.strip()]

    res = render_kinetic_segment(
        input_path=Path(args.input),
        output_path=Path(args.output),
        effects=effects,
        source_in_s=args.start,
        output_duration_s=args.duration,
        width=args.width,
        height=args.height,
        fps=args.fps,
        hit_times=hits,
        peak_ratio=args.peak_ratio,
        fast_speed=args.fast_speed,
        slow_speed=args.slow_speed,
        max_zoom=args.max_zoom,
        shake_px=args.shake_px,
        flash_intensity=args.flash_intensity,
        blur_angle_deg=args.blur_angle,
        blur_strength_px=args.blur_strength,
        keep_audio=args.keep_audio,
    )
    print(f"[kinetic_fx] Rendered {res['output']} | fx={','.join(res['effects'])} | {res['width']}x{res['height']} @ {res['fps']}fps ({res['duration_s']}s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
