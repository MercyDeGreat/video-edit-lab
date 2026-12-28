#!/usr/bin/env python3
"""
Video Edit Lab: Post-Render Master QC Gate (audit_master.py)

Automated final delivery inspection for rendered MP4/MOV masters:
  - Resolution, pixel format (yuv420p), color tags (bt709), CFR vs VFR check
  - Unintended black-frame (blackdetect) and freeze-frame (freezedetect) checks
  - EBU R128 Loudness audit (Integrated LUFS, True Peak dBTP, LRA)
  - Labeled 12-frame QA contact sheet with timestamps & subtle 16:9 / 9:16 safe-zone ticks
  - Crisp PASS / WARN / FAIL scorecard (exit 0 on PASS/WARN, exit 1 on FAIL)

Author: Video Edit Lab (@MercyDeGreat)
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from PIL import Image, ImageDraw, ImageFont


def run_cmd(cmd: List[str]) -> Tuple[int, str, str]:
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    return proc.returncode, proc.stdout, proc.stderr


def parse_fraction(frac: str) -> float:
    if not frac or frac in ("0/0", "N/A"):
        return 0.0
    if "/" in frac:
        n, d = frac.split("/", 1)
        return float(n) / float(d) if float(d) != 0 else 0.0
    return float(frac)


def probe_master(input_path: Path) -> Dict[str, Any]:
    cmd = [
        "ffprobe", "-v", "error", "-print_format", "json",
        "-show_format", "-show_streams", str(input_path),
    ]
    rc, out, err = run_cmd(cmd)
    if rc != 0:
        raise RuntimeError(f"ffprobe failed: {err.strip()}")
    data = json.loads(out)
    streams = data.get("streams", [])
    v = next((s for s in streams if s.get("codec_type") == "video"), None)
    a = next((s for s in streams if s.get("codec_type") == "audio"), None)
    if v is None:
        raise RuntimeError("No video stream found.")
    r_fps = parse_fraction(v.get("r_frame_rate", "0/1"))
    avg_fps = parse_fraction(v.get("avg_frame_rate", "0/1"))
    is_cfr = abs(r_fps - avg_fps) <= 0.15 if (r_fps > 0 and avg_fps > 0) else True
    return {
        "duration_s": round(float(v.get("duration") if v.get("duration") not in (None, "N/A", "")
                                  else data.get("format", {}).get("duration") or 0.0), 6),
        "width": int(v.get("width", 0)),
        "height": int(v.get("height", 0)),
        "codec": v.get("codec_name"),
        "pix_fmt": v.get("pix_fmt"),
        "fps": round(avg_fps if avg_fps > 0 else r_fps, 4),
        "is_cfr": is_cfr,
        "color_space": v.get("color_space"),
        "color_primaries": v.get("color_primaries"),
        "color_transfer": v.get("color_transfer"),
        "has_audio": a is not None,
    }


def detect_black_and_freeze(input_path: Path) -> Tuple[List[Dict[str, float]], List[Dict[str, float]]]:
    cmd = [
        "ffmpeg", "-hide_banner", "-i", str(input_path),
        "-an", "-vf", "blackdetect=d=0.12:pix_th=0.05,freezedetect=n=-60dB:d=1.5",
        "-f", "null", "-",
    ]
    rc, _, err = run_cmd(cmd)
    if rc:
        raise RuntimeError(f"Cannot inspect video frames: {err[-400:]}")
    blacks: List[Dict[str, float]] = []
    for m in re.finditer(r"black_start:([0-9.]+)\s+black_end:([0-9.]+)\s+black_duration:([0-9.]+)", err):
        blacks.append({"start_s": float(m.group(1)), "end_s": float(m.group(2)), "duration_s": float(m.group(3))})

    freezes: List[Dict[str, float]] = []
    cur_start: Optional[float] = None
    for line in err.splitlines():
        ms = re.search(r"freeze_start:\s*([0-9.]+)", line)
        if ms:
            cur_start = float(ms.group(1))
        me = re.search(r"freeze_end:\s*([0-9.]+)", line)
        if me and cur_start is not None:
            end = float(me.group(1))
            freezes.append({"start_s": cur_start, "end_s": end, "duration_s": round(end-cur_start, 6)})
            cur_start = None
    # FFmpeg emits no freeze_end when the final image lasts to EOF.
    if cur_start is not None:
        end = probe_master(input_path)["duration_s"]
        freezes.append({"start_s": cur_start, "end_s": end, "duration_s": round(end-cur_start, 6)})
    return blacks, freezes


def measure_ebur128(input_path: Path) -> Dict[str, Optional[float]]:
    cmd = [
        "ffmpeg", "-hide_banner", "-nostats", "-i", str(input_path),
        "-vn", "-af", "ebur128=peak=true", "-f", "null", "-",
    ]
    rc, _, err = run_cmd(cmd)
    if rc:
        raise RuntimeError(f"Cannot measure audio: {err[-400:]}")
    idx = err.rfind("Summary:")
    summary = err[idx:] if idx != -1 else err

    def grab(pat: str) -> Optional[float]:
        m = re.search(pat, summary)
        return float(m.group(1)) if m else None

    return {
        "integrated_lufs": grab(r"I:\s*(-?[0-9]+(?:\.[0-9]+)?)\s*LUFS"),
        "true_peak_dbtp": grab(r"Peak:\s*(-?[0-9]+(?:\.[0-9]+)?)\s*dBFS"),
        "lra_lu": grab(r"LRA:\s*([0-9]+(?:\.[0-9]+)?)\s*LU"),
    }


def generate_contact_sheet(input_path: Path, duration_s: float, width: int, height: int, sheet_path: Path) -> None:
    n_frames = 12
    cols, rows = (4, 3) if width >= height else (6, 2)
    thumb_w = 480 if width >= height else 270
    thumb_h = max(120, int(round(thumb_w * (height / max(1, width)))))
    pad = 12
    header_h = 44

    sheet_w = cols * thumb_w + (cols + 1) * pad
    sheet_h = header_h + rows * thumb_h + (rows + 1) * pad
    canvas = Image.new("RGB", (sheet_w, sheet_h), (16, 17, 20))
    draw = ImageDraw.Draw(canvas)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        f"VIDEO EDIT LAB QA SHEET | {input_path.name} | {width}x{height} | {duration_s:.2f}s",
        fill=(235, 236, 240),
        font=font,
    )

    with tempfile.TemporaryDirectory() as tmpdir:
        for i in range(n_frames):
            ts = (duration_s * (i + 0.5)) / n_frames if duration_s > 0 else 0.0
            frame_file = Path(tmpdir) / f"f_{i:02d}.png"
            run_cmd([
                "ffmpeg", "-hide_banner", "-y", "-ss", f"{ts:.3f}",
                "-i", str(input_path), "-frames:v", "1",
                "-vf", f"scale={thumb_w}:{thumb_h}", str(frame_file),
            ])
            r = i // cols
            c = i % cols
            x0 = pad + c * (thumb_w + pad)
            y0 = header_h + pad + r * (thumb_h + pad)
            if frame_file.exists():
                tile = Image.open(frame_file).convert("RGB")
                canvas.paste(tile, (x0, y0))

            # Subtle safe-zone corner ticks (title-safe 10% inset for 16:9, social safe inset for 9:16)
            mx = int(thumb_w * 0.08)
            my_top = int(thumb_h * (0.12 if height > width else 0.08))
            my_bot = int(thumb_h * (0.20 if height > width else 0.08))
            tick = 10
            tc = (210, 214, 220)
            # Top-left
            draw.line([(x0 + mx, y0 + my_top), (x0 + mx + tick, y0 + my_top)], fill=tc, width=1)
            draw.line([(x0 + mx, y0 + my_top), (x0 + mx, y0 + my_top + tick)], fill=tc, width=1)
            # Top-right
            draw.line([(x0 + thumb_w - mx, y0 + my_top), (x0 + thumb_w - mx - tick, y0 + my_top)], fill=tc, width=1)
            draw.line([(x0 + thumb_w - mx, y0 + my_top), (x0 + thumb_w - mx, y0 + my_top + tick)], fill=tc, width=1)
            # Bottom-left
            draw.line([(x0 + mx, y0 + thumb_h - my_bot), (x0 + mx + tick, y0 + thumb_h - my_bot)], fill=tc, width=1)
            draw.line([(x0 + mx, y0 + thumb_h - my_bot), (x0 + mx, y0 + thumb_h - my_bot - tick)], fill=tc, width=1)
            # Bottom-right
            draw.line([(x0 + thumb_w - mx, y0 + thumb_h - my_bot), (x0 + thumb_w - mx - tick, y0 + thumb_h - my_bot)], fill=tc, width=1)
            draw.line([(x0 + thumb_w - mx, y0 + thumb_h - my_bot), (x0 + thumb_w - mx, y0 + thumb_h - my_bot - tick)], fill=tc, width=1)

            # Clean minimal timestamp label at bottom-left of tile
            label = f"#{i+1:02d}  {ts:05.2f}s"
            draw.rectangle([(x0 + 4, y0 + thumb_h - 18), (x0 + 92, y0 + thumb_h - 4)], fill=(12, 12, 14))
            draw.text((x0 + 8, y0 + thumb_h - 16), label, fill=(240, 240, 242), font=font)

    sheet_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(str(sheet_path), quality=92)


def evaluate_checks(
    meta: Dict[str, Any],
    blacks: List[Dict[str, float]],
    freezes: List[Dict[str, float]],
    loud: Dict[str, Optional[float]],
    target_lufs: float,
    lufs_tol: float,
    max_tp: float,
    expect_silence: bool = False,
) -> Tuple[str, List[Dict[str, str]]]:
    checks: List[Dict[str, str]] = []

    def add(name: str, status: str, detail: str) -> None:
        checks.append({"check": name, "status": status, "detail": detail})

    add(
        "Pixel Format",
        "PASS" if meta["pix_fmt"] == "yuv420p" else "WARN",
        f"pix_fmt={meta['pix_fmt']} (recommended yuv420p for universal playback)",
    )
    add(
        "Constant Frame Rate (CFR)",
        "PASS" if meta["is_cfr"] else "FAIL",
        f"fps={meta['fps']} ({'CFR' if meta['is_cfr'] else 'VFR detected'})",
    )
    bt709_ok = meta.get("color_space") in ("bt709", None) and meta.get("color_primaries") in ("bt709", None)
    color_status = "PASS" if (meta.get("color_space") == "bt709") else ("WARN" if bt709_ok else "WARN")
    add(
        "Color Tags (Rec.709)",
        color_status,
        f"space={meta.get('color_space')}, primaries={meta.get('color_primaries')}, transfer={meta.get('color_transfer')}",
    )
    add(
        "Black Frames",
        "PASS" if len(blacks) == 0 else "WARN",
        f"{len(blacks)} black segment(s) detected (>=0.12s)",
    )
    add(
        "Freeze Frames",
        "PASS" if len(freezes) == 0 else "WARN",
        f"{len(freezes)} freeze segment(s) detected (>=1.5s)",
    )

    if expect_silence:
        if meta["has_audio"] and loud.get("integrated_lufs") == -70 and loud.get("true_peak_dbtp") is None:
            add("Audio Stream", "WARN", "No audio sources supplied. Confirm this silent export is intentional.")
        else:
            add("Audio Stream", "FAIL", "Expected a silent track but could not verify silence.")
    elif meta["has_audio"]:
        lufs = loud.get("integrated_lufs")
        tp = loud.get("true_peak_dbtp")
        lra = loud.get("lra_lu")
        if lufs is None:
            add("Integrated Loudness", "FAIL", "Could not measure LUFS")
        elif abs(lufs - target_lufs) <= lufs_tol:
            add("Integrated Loudness", "PASS", f"{lufs:.2f} LUFS (target {target_lufs:.1f} +/- {lufs_tol:.1f} LU)")
        else:
            add("Integrated Loudness", "FAIL", f"{lufs:.2f} LUFS out of range (target {target_lufs:.1f} +/- {lufs_tol:.1f} LU)")

        if tp is None:
            add("True Peak Ceiling", "FAIL", "Could not measure True Peak")
        elif tp <= max_tp:
            add("True Peak Ceiling", "PASS", f"{tp:.2f} dBTP (ceiling <= {max_tp:.1f} dBTP)")
        else:
            add("True Peak Ceiling", "FAIL", f"{tp:.2f} dBTP exceeds ceiling {max_tp:.1f} dBTP")

        if lra is not None:
            if 0 < meta.get("duration_s", 0) < 6:
                add("Dynamic Range (LRA)", "WARN", f"LRA={lra:.2f} LU. Too short for two independent 3 s windows.")
            else:
                lra_status = "PASS" if 4.0 <= lra <= 12.0 else "WARN"
                add("Dynamic Range (LRA)", lra_status, f"LRA={lra:.2f} LU")
    else:
        add("Audio Stream", "WARN", "No audio stream present")

    statuses = {c["status"] for c in checks}
    overall = "FAIL" if "FAIL" in statuses else ("WARN" if "WARN" in statuses else "PASS")
    return overall, checks


def main() -> int:
    parser = argparse.ArgumentParser(description="Automated Post-Render QC Gate for rendered video masters.")
    parser.add_argument("--input", required=True, help="Path to rendered master MP4/MOV")
    parser.add_argument("--expect-silence", action="store_true", help="Verify an intentionally silent track")
    parser.add_argument("--sheet", help="Optional path to output 12-frame QA contact sheet JPG")
    parser.add_argument("--json", dest="out_json", help="Optional path to output audit JSON")
    parser.add_argument("--target-lufs", type=float, default=-14.0, help="Target Integrated LUFS (default: -14.0)")
    parser.add_argument("--lufs-tol", type=float, default=1.0, help="Allowed +/- LU tolerance (default: 1.0)")
    parser.add_argument("--max-tp", type=float, default=-1.5, help="Max True Peak dBTP ceiling (default: -1.5)")
    args = parser.parse_args()

    input_path = Path(args.input).resolve()
    if not input_path.exists():
        print(f"ERROR: Master file not found: {input_path}", file=sys.stderr)
        return 1

    if shutil.which("ffprobe") is None or shutil.which("ffmpeg") is None:
        print("ERROR: ffmpeg and ffprobe must be installed on PATH.", file=sys.stderr)
        return 1

    meta = probe_master(input_path)
    blacks, freezes = detect_black_and_freeze(input_path)
    loud = measure_ebur128(input_path) if meta["has_audio"] else {"integrated_lufs": None, "true_peak_dbtp": None, "lra_lu": None}
    overall, checks = evaluate_checks(meta, blacks, freezes, loud, args.target_lufs, args.lufs_tol, args.max_tp,
                                      expect_silence=args.expect_silence)

    if args.sheet:
        generate_contact_sheet(input_path, meta["duration_s"], meta["width"], meta["height"], Path(args.sheet))

    audit = {
        "tool": "video-edit-lab/audit_master.py",
        "file": str(input_path),
        "overall": overall,
        "metadata": meta,
        "loudness": loud,
        "black_segments": blacks,
        "freeze_segments": freezes,
        "checks": checks,
        "qa_sheet": str(args.sheet) if args.sheet else None,
    }

    if args.out_json:
        out_p = Path(args.out_json)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(json.dumps(audit, indent=2), encoding="utf-8")

    print(f"=== VIDEO EDIT LAB MASTER QC SCORECARD: {overall} ===")
    print(f"File: {input_path.name} ({meta['width']}x{meta['height']} @ {meta['fps']} fps, {meta['duration_s']}s)")
    for c in checks:
        print(f"  [{c['status']:<4}] {c['check']:<26} {c['detail']}")
    if args.sheet:
        print(f"  QA Contact Sheet: {args.sheet}")
    if args.out_json:
        print(f"  Audit JSON      : {args.out_json}")

    return 1 if overall == "FAIL" else 0


if __name__ == "__main__":
    sys.exit(main())
