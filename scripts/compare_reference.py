#!/usr/bin/env python3
"""
Video Edit Lab: Side-by-Side Reference vs Edit Comparison (compare_reference.py)

Compares a reference video against your edit visually and quantitatively:
  - Extracts N evenly spaced relative frames (default 6: 10% to 90%) from both videos
  - Renders a clean, editorial dark-mode side-by-side contact sheet JPEG (Left = REFERENCE, Right = EDIT)
  - Measures duration ratio, resolution/fps parity, cut count & ASL delta, luma/contrast/saturation,
    and EBU R128 loudness (LUFS, True Peak, LRA)
  - Runs an Originality Check (normalized cross-correlation + perceptual dHash) to verify
    techniques were remixed rather than copied frame-for-frame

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

import numpy as np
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


def probe_video(path: Path) -> Dict[str, Any]:
    cmd = [
        "ffprobe", "-v", "error",
        "-show_format", "-show_streams",
        "-of", "json", str(path),
    ]
    rc, out, err = run_cmd(cmd)
    if rc != 0:
        raise RuntimeError(f"ffprobe failed on {path}: {err}")
    data = json.loads(out)
    v_stream = next((s for s in data.get("streams", []) if s.get("codec_type") == "video"), {})
    a_stream = next((s for s in data.get("streams", []) if s.get("codec_type") == "audio"), None)
    fmt = data.get("format", {})
    fps = parse_fraction(v_stream.get("avg_frame_rate") or v_stream.get("r_frame_rate") or "24/1")
    duration_s = float(fmt.get("duration") or v_stream.get("duration") or 0.0)
    return {
        "file": path.name,
        "width": int(v_stream.get("width", 0)),
        "height": int(v_stream.get("height", 0)),
        "fps": round(fps, 3),
        "duration_s": round(duration_s, 3),
        "has_audio": a_stream is not None,
    }


def detect_cut_count(path: Path, duration_s: float, scene_thresh: float = 0.32) -> Dict[str, Any]:
    cmd = [
        "ffmpeg", "-hide_banner", "-i", str(path),
        "-vf", f"select='gt(scene,{scene_thresh})',showinfo",
        "-f", "null", "-",
    ]
    _rc, _out, err = run_cmd(cmd)
    timestamps = [round(float(m), 3) for m in re.findall(r"pts_time:([0-9.]+)", err)]
    cut_count = len(timestamps)
    shot_count = cut_count + 1
    asl = round(duration_s / float(max(1, shot_count)), 3)
    return {
        "cut_count": cut_count,
        "shot_count": shot_count,
        "avg_shot_length_s": asl,
    }


def measure_loudness(path: Path) -> Dict[str, Optional[float]]:
    cmd = [
        "ffmpeg", "-hide_banner", "-nostats",
        "-i", str(path),
        "-af", "ebur128=peak=true",
        "-f", "null", "-",
    ]
    rc, _out, err = run_cmd(cmd)
    if rc != 0:
        return {"integrated_lufs": None, "true_peak_dbtp": None, "lra_lu": None}
    idx = err.rfind("Summary:")
    block = err[idx:] if idx != -1 else err
    m_i = re.search(r"I:\s*(-?\d+(?:\.\d+)?)\s*LUFS", block)
    m_lra = re.search(r"LRA:\s*(-?\d+(?:\.\d+)?)\s*LU", block)
    m_tp = re.search(r"Peak:\s*(-?\d+(?:\.\d+)?)\s*dBFS", block)
    return {
        "integrated_lufs": round(float(m_i.group(1)), 2) if m_i else None,
        "true_peak_dbtp": round(float(m_tp.group(1)), 2) if m_tp else None,
        "lra_lu": round(float(m_lra.group(1)), 2) if m_lra else None,
    }


def extract_frame(path: Path, ts: float, out_png: Path) -> Optional[Image.Image]:
    cmd = [
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-ss", f"{max(0.0, ts):.3f}",
        "-i", str(path),
        "-frames:v", "1",
        str(out_png),
    ]
    rc, _o, _e = run_cmd(cmd)
    if rc != 0 or not out_png.exists():
        return None
    return Image.open(out_png).convert("RGB")


def frame_color_stats(img: Image.Image) -> Dict[str, float]:
    small = img.resize((320, 180), Image.Resampling.BILINEAR)
    arr = np.asarray(small, dtype=np.float32) / 255.0
    luma = 0.2126 * arr[:, :, 0] + 0.7152 * arr[:, :, 1] + 0.0722 * arr[:, :, 2]
    hsv = np.asarray(small.convert("HSV"), dtype=np.float32) / 255.0
    return {
        "brightness": float(np.mean(luma)),
        "contrast": float(np.std(luma)),
        "saturation": float(np.mean(hsv[:, :, 1])),
    }


def dhash_bits(img: Image.Image, hash_size: int = 8) -> np.ndarray:
    gray = img.convert("L").resize((hash_size + 1, hash_size), Image.Resampling.BILINEAR)
    arr = np.asarray(gray, dtype=np.float32)
    return (arr[:, 1:] > arr[:, :-1]).flatten()


def normalized_cross_correlation(img_a: Image.Image, img_b: Image.Image) -> float:
    a = np.asarray(img_a.convert("L").resize((128, 72), Image.Resampling.BILINEAR), dtype=np.float32)
    b = np.asarray(img_b.convert("L").resize((128, 72), Image.Resampling.BILINEAR), dtype=np.float32)
    a = a - np.mean(a)
    b = b - np.mean(b)
    denom = float(np.linalg.norm(a) * np.linalg.norm(b))
    if denom < 1e-8:
        return 0.0
    return float(np.sum(a * b) / denom)


def load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = (
        [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        ]
        if bold
        else [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        ]
    )
    for fp in candidates:
        if Path(fp).exists():
            return ImageFont.truetype(fp, size=size)
    return ImageFont.load_default()


def fit_tile(img: Image.Image, tw: int, th: int) -> Image.Image:
    canvas = Image.new("RGB", (tw, th), (10, 11, 14))
    iw, ih = img.size
    scale = min(tw / float(max(1, iw)), th / float(max(1, ih)))
    nw, nh = max(1, int(round(iw * scale))), max(1, int(round(ih * scale)))
    resized = img.resize((nw, nh), Image.Resampling.LANCZOS)
    ox, oy = (tw - nw) // 2, (th - nh) // 2
    canvas.paste(resized, (ox, oy))
    return canvas


def build_contact_sheet(
    pairs: List[Tuple[float, float, float, Image.Image, Image.Image]],
    ref_meta: Dict[str, Any],
    edit_meta: Dict[str, Any],
    orig_status: str,
    out_path: Path,
) -> None:
    tile_w, tile_h = 640, 360
    pad_x, pad_y = 28, 22
    header_h = 92
    col_header_h = 34
    row_label_h = 26
    total_w = pad_x * 3 + tile_w * 2
    total_h = header_h + col_header_h + len(pairs) * (tile_h + row_label_h + pad_y) + pad_y

    sheet = Image.new("RGB", (total_w, total_h), (12, 13, 16))
    draw = ImageDraw.Draw(sheet)

    f_title = load_font(22, bold=True)
    f_sub = load_font(14, bold=False)
    f_col = load_font(15, bold=True)
    f_ts = load_font(13, bold=False)

    draw.text((pad_x, 20), "VIDEO EDIT LAB: REFERENCE VS EDIT COMPARISON", fill=(245, 242, 235), font=f_title)
    summary = (
        f"REF: {ref_meta['file']} ({ref_meta['duration_s']:.1f}s)   |   "
        f"EDIT: {edit_meta['file']} ({edit_meta['duration_s']:.1f}s)   |   "
        f"Originality: {orig_status}"
    )
    draw.text((pad_x, 54), summary, fill=(176, 182, 192), font=f_sub)
    draw.line([(pad_x, header_h - 8), (total_w - pad_x, header_h - 8)], fill=(42, 46, 54), width=1)

    left_x = pad_x
    right_x = pad_x * 2 + tile_w
    col_y = header_h + 4
    draw.text((left_x, col_y), "REFERENCE (LEFT)", fill=(216, 180, 106), font=f_col)
    draw.text((right_x, col_y), "EDIT (RIGHT)", fill=(245, 242, 235), font=f_col)

    y = header_h + col_header_h
    for pct, t_ref, t_edit, img_ref, img_edit in pairs:
        tile_l = fit_tile(img_ref, tile_w, tile_h)
        tile_r = fit_tile(img_edit, tile_w, tile_h)

        sheet.paste(tile_l, (left_x, y))
        sheet.paste(tile_r, (right_x, y))

        draw.rectangle([left_x, y, left_x + tile_w, y + tile_h], outline=(46, 50, 58), width=1)
        draw.rectangle([right_x, y, right_x + tile_w, y + tile_h], outline=(46, 50, 58), width=1)

        label_y = y + tile_h + 5
        draw.text((left_x, label_y), f"{int(round(pct * 100)):02d}%  |  t = {t_ref:.2f}s", fill=(168, 174, 184), font=f_ts)
        draw.text((right_x, label_y), f"{int(round(pct * 100)):02d}%  |  t = {t_edit:.2f}s", fill=(168, 174, 184), font=f_ts)

        y += tile_h + row_label_h + pad_y

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(str(out_path), format="JPEG", quality=92, optimize=True)


def render_markdown(report: Dict[str, Any]) -> str:
    r = report["reference"]
    e = report["edit"]
    d = report["deltas"]
    o = report["originality"]
    bt = chr(96)
    lines = [
        f"# Reference vs Edit Comparison",
        "",
        f"- **Reference:** {bt}{r['meta']['file']}{bt}",
        f"- **Edit:** {bt}{e['meta']['file']}{bt}",
        f"- **Originality Check:** **{o['status']}** (mean NCC {bt}{o['mean_ncc']}{bt}, max NCC {bt}{o['max_ncc']}{bt}, mean dHash similarity {bt}{o['mean_dhash_similarity'] * 100:.1f}%{bt})",
        "",
        "## Quantitative Comparison",
        "| Metric | Reference | Edit | Delta |",
        "|---|---:|---:|---:|",
        f"| Resolution | {r['meta']['width']}x{r['meta']['height']} | {e['meta']['width']}x{e['meta']['height']} | {'Match' if d['resolution_match'] else 'Different'} |",
        f"| Frame Rate | {r['meta']['fps']:.2f} fps | {e['meta']['fps']:.2f} fps | {d['fps_delta']:+.2f} fps |",
        f"| Duration | {r['meta']['duration_s']:.2f} s | {e['meta']['duration_s']:.2f} s | {d['duration_ratio']:.2f}x |",
        f"| Scene Cuts | {r['pacing']['cut_count']} | {e['pacing']['cut_count']} | {d['cut_count_delta']:+d} |",
        f"| Avg Shot Length | {r['pacing']['avg_shot_length_s']:.2f} s | {e['pacing']['avg_shot_length_s']:.2f} s | {d['asl_delta_s']:+.2f} s |",
        f"| Mean Brightness | {r['visual']['brightness']:.3f} | {e['visual']['brightness']:.3f} | {d['brightness_delta']:+.3f} |",
        f"| Contrast (Luma Std) | {r['visual']['contrast']:.3f} | {e['visual']['contrast']:.3f} | {d['contrast_delta']:+.3f} |",
        f"| Mean Saturation | {r['visual']['saturation']:.3f} | {e['visual']['saturation']:.3f} | {d['saturation_delta']:+.3f} |",
        f"| Integrated LUFS | {r['loudness']['integrated_lufs']} | {e['loudness']['integrated_lufs']} | {d['lufs_delta']} |",
        f"| True Peak (dBTP) | {r['loudness']['true_peak_dbtp']} | {e['loudness']['true_peak_dbtp']} | {d['true_peak_delta']} |",
        f"| Dynamic Range (LRA) | {r['loudness']['lra_lu']} LU | {e['loudness']['lra_lu']} LU | {d['lra_delta']} |",
    ]
    if report.get("contact_sheet"):
        lines.extend(["", f"Contact sheet saved to: {bt}{report['contact_sheet']}{bt}"])
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Side-by-side visual contact sheet, pacing, color, loudness, and originality comparison."
    )
    parser.add_argument("--reference", required=True, help="Path to reference video file")
    parser.add_argument("--edit", required=True, help="Path to your edited video file")
    parser.add_argument("--out-sheet", help="Optional path to output side-by-side contact sheet JPEG")
    parser.add_argument("--json", dest="json_out", help="Optional path to output JSON comparison report")
    parser.add_argument("--md", dest="md_out", help="Optional path to output Markdown comparison report")
    parser.add_argument("--samples", type=int, default=6, help="Number of matched relative frames to sample (default: 6)")
    args = parser.parse_args()

    ref_path = Path(args.reference).resolve()
    edit_path = Path(args.edit).resolve()
    for p in (ref_path, edit_path):
        if not p.exists():
            print(f"ERROR: File not found: {p}", file=sys.stderr)
            return 1

    if shutil.which("ffmpeg") is None or shutil.which("ffprobe") is None:
        print("ERROR: ffmpeg and ffprobe must be installed on PATH.", file=sys.stderr)
        return 1

    ref_meta = probe_video(ref_path)
    edit_meta = probe_video(edit_path)

    ref_pacing = detect_cut_count(ref_path, ref_meta["duration_s"])
    edit_pacing = detect_cut_count(edit_path, edit_meta["duration_s"])

    ref_loud = measure_loudness(ref_path) if ref_meta["has_audio"] else {"integrated_lufs": None, "true_peak_dbtp": None, "lra_lu": None}
    edit_loud = measure_loudness(edit_path) if edit_meta["has_audio"] else {"integrated_lufs": None, "true_peak_dbtp": None, "lra_lu": None}

    n_samples = max(2, args.samples)
    pcts = [0.10 + (0.80 * i) / float(n_samples - 1) for i in range(n_samples)]

    tmp_dir = Path(tempfile.mkdtemp(prefix="vel_compare_"))
    pairs: List[Tuple[float, float, float, Image.Image, Image.Image]] = []
    ref_stats_list: List[Dict[str, float]] = []
    edit_stats_list: List[Dict[str, float]] = []
    ncc_scores: List[float] = []
    dhash_sims: List[float] = []

    try:
        for i, pct in enumerate(pcts):
            t_ref = ref_meta["duration_s"] * pct
            t_edit = edit_meta["duration_s"] * pct
            img_ref = extract_frame(ref_path, t_ref, tmp_dir / f"ref_{i:02d}.png")
            img_edit = extract_frame(edit_path, t_edit, tmp_dir / f"edit_{i:02d}.png")
            if img_ref is None or img_edit is None:
                continue
            pairs.append((pct, t_ref, t_edit, img_ref, img_edit))
            ref_stats_list.append(frame_color_stats(img_ref))
            edit_stats_list.append(frame_color_stats(img_edit))
            ncc_scores.append(normalized_cross_correlation(img_ref, img_edit))
            h1, h2 = dhash_bits(img_ref), dhash_bits(img_edit)
            dhash_sims.append(float(np.mean(h1 == h2)))

        def avg_stat(lst: List[Dict[str, float]], key: str) -> float:
            return round(sum(x[key] for x in lst) / float(max(1, len(lst))), 3)

        ref_vis = {k: avg_stat(ref_stats_list, k) for k in ("brightness", "contrast", "saturation")}
        edit_vis = {k: avg_stat(edit_stats_list, k) for k in ("brightness", "contrast", "saturation")}

        mean_ncc = round(sum(ncc_scores) / float(max(1, len(ncc_scores))), 3)
        max_ncc = round(max(ncc_scores) if ncc_scores else 0.0, 3)
        mean_dhash = round(sum(dhash_sims) / float(max(1, len(dhash_sims))), 3)
        orig_status = "WARNING: POSSIBLE COPY" if (mean_ncc > 0.85 or max_ncc > 0.92) else "ORIGINAL REMIX"

        if args.out_sheet and pairs:
            build_contact_sheet(pairs, ref_meta, edit_meta, orig_status, Path(args.out_sheet))

        def safe_delta(a: Optional[float], b: Optional[float]) -> Optional[float]:
            if a is None or b is None:
                return None
            return round(b - a, 2)

        report = {
            "tool": "video-edit-lab/compare_reference.py",
            "reference": {"meta": ref_meta, "pacing": ref_pacing, "visual": ref_vis, "loudness": ref_loud},
            "edit": {"meta": edit_meta, "pacing": edit_pacing, "visual": edit_vis, "loudness": edit_loud},
            "deltas": {
                "resolution_match": (ref_meta["width"] == edit_meta["width"] and ref_meta["height"] == edit_meta["height"]),
                "fps_delta": round(edit_meta["fps"] - ref_meta["fps"], 3),
                "duration_ratio": round(edit_meta["duration_s"] / max(0.001, ref_meta["duration_s"]), 3),
                "cut_count_delta": edit_pacing["cut_count"] - ref_pacing["cut_count"],
                "asl_delta_s": round(edit_pacing["avg_shot_length_s"] - ref_pacing["avg_shot_length_s"], 3),
                "brightness_delta": round(edit_vis["brightness"] - ref_vis["brightness"], 3),
                "contrast_delta": round(edit_vis["contrast"] - ref_vis["contrast"], 3),
                "saturation_delta": round(edit_vis["saturation"] - ref_vis["saturation"], 3),
                "lufs_delta": safe_delta(ref_loud["integrated_lufs"], edit_loud["integrated_lufs"]),
                "true_peak_delta": safe_delta(ref_loud["true_peak_dbtp"], edit_loud["true_peak_dbtp"]),
                "lra_delta": safe_delta(ref_loud["lra_lu"], edit_loud["lra_lu"]),
            },
            "originality": {
                "status": orig_status,
                "mean_ncc": mean_ncc,
                "max_ncc": max_ncc,
                "mean_dhash_similarity": mean_dhash,
                "samples_compared": len(pairs),
            },
            "contact_sheet": str(Path(args.out_sheet).resolve()) if args.out_sheet else None,
        }

        if args.json_out:
            jp = Path(args.json_out)
            jp.parent.mkdir(parents=True, exist_ok=True)
            jp.write_text(json.dumps(report, indent=2), encoding="utf-8")

        if args.md_out:
            mp = Path(args.md_out)
            mp.parent.mkdir(parents=True, exist_ok=True)
            mp.write_text(render_markdown(report), encoding="utf-8")

        print(
            f"OK: REF({ref_meta['file']}) vs EDIT({edit_meta['file']}) | "
            f"ASL {ref_pacing['avg_shot_length_s']}s -> {edit_pacing['avg_shot_length_s']}s | "
            f"LUFS {ref_loud['integrated_lufs']} -> {edit_loud['integrated_lufs']} | "
            f"Originality: {orig_status} (mean NCC={mean_ncc})"
        )
        return 0
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
