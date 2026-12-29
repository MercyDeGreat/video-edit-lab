#!/usr/bin/env python3
"""
Video Edit Lab: Single-Command Master Studio Pipeline (run_pipeline.py)

Orchestrates Video Edit Lab's studio CLI tools end-to-end in one command:
  Stage 1: Ingest raw clips (ffprobe) & analyze optional reference video (analyze_reference.py)
  Stage 2: Load persistent Asset Library, save Style Card, pick unused BPM-matched music (asset_library.py)
  Stage 3: Generate optional 3D .cube LUT (build_lut.py) & export editable NLE timelines (.otio/.fcpxml/.edl via export_otio.py)
  Stage 4: Render optional ProRes 4444 alpha editorial lower-third (render_motion_alpha.py)
  Stage 5: Assemble timeline, apply grade & alpha composite, duck & 2-pass -14 LUFS master (FFmpeg)
  Stage 6: Run automated Multi-Gate QA (audit_master.py, mix_listen_qa.py, compare_reference.py) & write unified report

Author: Video Edit Lab (@MercyDeGreat)
"""

from __future__ import annotations

import argparse
import html
import json
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


if __package__:
    from . import cut_review, editorial, inserts, direction, footage
else:
    import cut_review
    import direction
    import footage
    import editorial
    import inserts

VIDEO_EXTS = {".mp4", ".mov", ".mkv", ".m4v", ".webm", ".avi"}
DEFAULT_LIBRARY_DB = Path.home() / ".video-edit-lab" / "library.json"
VALID_LUTS = ("none", "dark_minimal_ui", "kodak2383_warm", "log_to_rec709_clean", "vox_editorial")


def run_cmd(cmd: List[str], check: bool = False) -> Tuple[int, str, str]:
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if check and proc.returncode != 0:
        raise RuntimeError(
            f"Command failed (rc={proc.returncode}): {' '.join(cmd)}\n"
            f"STDOUT: {proc.stdout[-800:]}\nSTDERR: {proc.stderr[-800:]}"
        )
    return proc.returncode, proc.stdout, proc.stderr


def parse_fps(rate_str: str) -> float:
    if not rate_str or rate_str in ("0/0", "N/A"):
        return 24.0
    if "/" in rate_str:
        num, den = rate_str.split("/", 1)
        d = float(den)
        return round(float(num) / d, 3) if d != 0 else 24.0
    return round(float(rate_str), 3)


def probe_media(path: Path) -> Dict[str, Any]:
    cmd = [
        "ffprobe", "-v", "error", "-print_format", "json",
        "-show_format", "-show_streams", str(path),
    ]
    _, out, _ = run_cmd(cmd, check=True)
    data = json.loads(out)
    fmt = data.get("format", {})
    streams = data.get("streams", [])
    v_stream = next((s for s in streams if s.get("codec_type") == "video"), None)
    if not v_stream:
        raise ValueError(f"No video stream in {path.name}.")
    a_stream = next((s for s in streams if s.get("codec_type") == "audio"), None)
    dur = float(v_stream.get("duration") or fmt.get("duration") or 0.0)
    width, height = int(v_stream["width"]), int(v_stream["height"])
    # FFmpeg applies phone rotation metadata before the framing filters run.
    rotation = next((side["rotation"] for side in v_stream.get("side_data_list", []) if "rotation" in side),
                    v_stream.get("tags", {}).get("rotate", 0))
    if round(float(rotation)) % 180 == 90:
        width, height = height, width
    return {
        "path": str(path.resolve()),
        "name": path.name,
        "duration_s": round(dur, 4),
        "width": width,
        "height": height,
        "fps": parse_fps(v_stream.get("avg_frame_rate", "24/1")) if v_stream else 24.0,
        "has_audio": a_stream is not None,
    }


def discover_clips(clip_args: List[str]) -> List[Path]:
    found: List[Path] = []
    seen = set()
    for raw in clip_args:
        p = Path(raw).expanduser().resolve()
        if p.is_dir():
            candidates = sorted(
                child for child in p.iterdir()
                if child.is_file() and child.suffix.lower() in VIDEO_EXTS
            )
            for c in candidates:
                if str(c) not in seen:
                    seen.add(str(c))
                    found.append(c)
        elif p.is_file():
            if str(p) not in seen:
                seen.add(str(p))
                found.append(p)
        else:
            raise FileNotFoundError(f"Clip path not found: {raw}")
    if not found:
        raise ValueError("No valid video clips discovered from --clips arguments.")
    return found


def snap_to_frame(seconds: float, fps: float) -> float:
    frames = max(1, int(round(seconds * fps)))
    return round(frames / fps, 6)


def compute_target_shot_len(target_asl: float, target_bpm: float, fps: float) -> float:
    clamped = max(1.8, min(4.5, target_asl))
    if target_bpm and target_bpm >= 60.0:
        beat_s = 60.0 / target_bpm
        beats = max(2, int(round(clamped / beat_s)))
        if beats >= 4 and beats % 2 == 1:
            beats += 1
        quantized = beats * beat_s
        clamped = max(1.8, min(4.5, quantized))
    return snap_to_frame(clamped, fps)


def build_editorial_lower_third_html(
    title: str,
    subtitle: str,
    duration_s: float,
    width: int,
    height: int,
    style: Optional[str] = None,
    layout: Optional[Dict[str, Any]] = None,
) -> str:
    """Build the title using the selected card's typographic treatment."""
    dur_ms = int(round(duration_s * 1000))
    safe_title = html.escape(title.strip())
    safe_sub = html.escape(subtitle.strip())
    is_vertical = height > width
    left_px = 56 if is_vertical else 84
    right_rule = "right: 56px;" if is_vertical else "max-width: 960px;"
    bottom_px = 280 if is_vertical else 88
    title_size = 30 if is_vertical else 34
    sub_size = 15 if is_vertical else 16
    sub_block = f'<div class="subhead" id="subhead">{safe_sub}</div>' if safe_sub else ""

    layout = layout or {"position": "bottom-left"}
    right = layout["position"].endswith("right")
    top = layout["position"].startswith("top")
    ink = "#161616" if layout.get("dark_ink") else "#fffefa"
    backing = "transparent"
    if layout.get("backing"):
        backing = "rgba(253,252,248,.94)" if layout.get("dark_ink") else "rgba(15,15,15,.88)"
    family = {
        "documentary-paper-collage": "Georgia, 'DejaVu Serif',serif",
        "35mm-film-lifestyle-diary": "Georgia, 'DejaVu Serif',serif",
        "dark-cinema-product-launch": "'DejaVu Sans Mono', monospace",
    }.get(style, "Inter, 'Helvetica Neue', 'DejaVu Sans',sans-serif")
    variant = f"""
    .lower-third {{background:{backing};padding:12px 18px;border:0;box-shadow:none;border-radius:0;}}
    .accent-bar {{display:none}}
    .headline {{font-family:{family};font-size:{58 if not is_vertical else 56}px;font-weight:500;color:{ink};}}
    .subhead {{text-transform:none;letter-spacing:0;font-size:36px;color:{ink};}}
    """
    if style == "field-test":
        variant = """
        .lower-third {background:#fff8e9;color:#172a37;border:0;border-radius:0;box-shadow:none;
            border-bottom:5px solid #172a37;padding:16px 30px 17px 0;}
        .accent-bar {width:12px;background:#eb522e;border-radius:0;}
        .headline {color:#172a37;font-family:Arial,sans-serif;letter-spacing:-.035em;}
        .subhead {color:#853319;font-family:monospace;letter-spacing:.06em;}
        """
    elif style == "room-tone":
        variant = """
        .lower-third {background:#17342e;border:0;border-radius:0;box-shadow:none;padding:18px 34px;}
        .accent-bar {display:none;}
        .headline {color:#fff4db;font-size:50px;font-family:Georgia,'DejaVu Serif',serif;font-style:italic;font-weight:400;}
        .subhead {text-transform:none;letter-spacing:.03em;color:#e9bb77;}
        """
    variant += f"""
    .lower-third {{
      left:{'auto' if right else '6%'};right:{'6%' if right else 'auto'};
      top:{'12%' if top else 'auto'};bottom:{'auto' if top else ('17%' if is_vertical else '8%')};
      max-width:{79 if is_vertical else 41}%;text-align:{'right' if right else 'left'};
      overflow-wrap:anywhere;
    }}
    .lower-third,.headline,.subhead {{transform:none;}}
    """
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<title>Video Edit Lab Editorial Lower Third</title>
<style>
  * {{
    box-sizing: border-box;
    margin: 0;
    padding: 0;
  }}
  html, body {{
    width: {width}px;
    height: {height}px;
    overflow: hidden;
    background: transparent;
    font-family: "Inter", "Helvetica Neue", "DejaVu Sans", Arial, sans-serif;
    -webkit-font-smoothing: antialiased;
  }}
  .stage {{
    position: relative;
    width: 100%;
    height: 100%;
  }}
  .lower-third {{
    position: absolute;
    left: {left_px}px;
    {right_rule}
    bottom: {bottom_px}px;
    display: flex;
    align-items: stretch;
    gap: 18px;
    padding: 20px 30px 20px 22px;
    background: rgba(12, 13, 16, 0.86);
    border: 1px solid rgba(245, 242, 235, 0.16);
    border-radius: 6px;
    box-shadow: 0 22px 44px rgba(0, 0, 0, 0.42);
    opacity: 0;
    transform: translateY(26px);
    will-change: transform, opacity;
  }}
  .accent-bar {{
    width: 3px;
    flex-shrink: 0;
    background: #D8B46A;
    border-radius: 2px;
    transform-origin: top center;
    transform: scaleY(0);
  }}
  .copy {{
    display: flex;
    flex-direction: column;
    justify-content: center;
    gap: 5px;
    overflow: hidden;
  }}
  .headline {{
    font-size: {title_size}px;
    font-weight: 700;
    letter-spacing: -0.02em;
    line-height: 1.12;
    color: #F5F2EB;
    opacity: 0;
    transform: translateY(12px);
  }}
  .subhead {{
    font-size: {sub_size}px;
    font-weight: 500;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: #B4BAC4;
    opacity: 0;
    transform: translateY(10px);
  }}
  {variant}
</style>
</head>
<body>
  <div class="stage">
    <div class="lower-third" id="card">
      <div class="accent-bar" id="bar"></div>
      <div class="copy">
        <div class="headline" id="headline">{safe_title}</div>
        {sub_block}
      </div>
    </div>
  </div>
<script>
  const TOTAL_MS = {dur_ms};
  function clamp01(x) {{ return Math.max(0, Math.min(1, x)); }}
  function easeOutCubic(t) {{ return 1 - Math.pow(1 - clamp01(t), 3); }}
  function easeInCubic(t) {{ const c = clamp01(t); return c * c * c; }}

  const card = document.getElementById("card");
  const bar = document.getElementById("bar");
  const headline = document.getElementById("headline");
  const subhead = document.getElementById("subhead");

  function renderAt(tMs) {{
    const exitStart = Math.max(800, TOTAL_MS - 480);
    const outOpacity = 1 - easeInCubic((tMs - exitStart) / 440);
    card.style.opacity = String(easeOutCubic(tMs / 240) * outOpacity);
    bar.style.transform = "scaleY(" + easeOutCubic((tMs - 140) / 360) + ")";
    headline.style.opacity = String(outOpacity);
    if (subhead) subhead.style.opacity = String(outOpacity);
  }}

  function tick() {{
    renderAt(performance.now());
    requestAnimationFrame(tick);
  }}
  renderAt(0);
  requestAnimationFrame(tick);
</script>
</body>
</html>
"""


def select_music_from_library(
    scripts_dir: Path,
    db_path: Path,
    target_bpm: float,
    project: str,
) -> Optional[Dict[str, Any]]:
    """Query asset_library.py for an unused BPM-matched music bed and mark it used."""
    cmd = [
        sys.executable, str(scripts_dir / "asset_library.py"),
        "--db", str(db_path),
        "search", "--type", "sound", "--family", "music",
        "--exclude-recent", "3", "--limit", "50", "--json",
    ]
    rc, out, _ = run_cmd(cmd)
    if rc != 0 or not out.strip():
        return None
    try:
        candidates = json.loads(out)
    except json.JSONDecodeError:
        return None

    valid = [c for c in candidates if c.get("path") and Path(c["path"]).exists()]
    if not valid:
        cmd_fb = [
            sys.executable, str(scripts_dir / "asset_library.py"),
            "--db", str(db_path),
            "search", "--type", "sound", "--family", "music",
            "--limit", "50", "--json",
        ]
        rc2, out2, _ = run_cmd(cmd_fb)
        if rc2 == 0 and out2.strip():
            valid = [c for c in json.loads(out2) if c.get("path") and Path(c["path"]).exists()]
    if not valid:
        return None

    def bpm_score(item: Dict[str, Any]) -> Tuple[float, str]:
        bpm = item.get("bpm")
        if bpm is None:
            return (999.0, str(item.get("id", "")))
        return (abs(float(bpm) - target_bpm), str(item.get("id", "")))

    valid.sort(key=bpm_score)
    chosen = valid[0]

    run_cmd([
        sys.executable, str(scripts_dir / "asset_library.py"),
        "--db", str(db_path),
        "mark-used", "--id", str(chosen["id"]), "--project", project,
    ], check=True)
    return chosen


def parse_loudnorm_json(stderr_text: str) -> Optional[Dict[str, str]]:
    matches = re.findall(r"\{[\s\S]*?\}", stderr_text)
    for block in reversed(matches):
        try:
            obj = json.loads(block)
            if "input_i" in obj and "input_tp" in obj:
                return obj
        except json.JSONDecodeError:
            continue
    return None


def escape_ffmpeg_filter_path(p: Path) -> str:
    s = str(p.resolve())
    return s.replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'")


def validate_captions(path, duration, parser):
    """Accept plain phrase cues in finished timeline order, without style overrides."""
    try:
        source = path.read_text(encoding="utf-8-sig").strip()
    except (OSError, UnicodeError) as exc:
        parser.error(str(exc))
    previous = 0
    stamp = r"(\d{2}):([0-5]\d):([0-5]\d),(\d{3})"
    for block in re.split(r"\n[ \t]*\n+", source):
        lines = block.splitlines()
        times = re.fullmatch(stamp + " --> " + stamp, lines[1]) if len(lines) >= 3 else None
        if not times or not lines[0].isdigit() or len(lines) > 4 or any(
            ch in "".join(lines[2:]) for ch in ("{", "}", "<", "\\")
        ):
            parser.error("Use numbered plain SRT cues with one or two lines and no styling.")
        values = list(map(int, times.groups()))
        start, end = [h*3600 + m*60 + s + ms/1000 for h, m, s, ms in (values[:4], values[4:])]
        if not previous <= start < end <= duration + .001:
            parser.error("Use ordered, non-overlapping captions within the final timeline.")
        previous = end


def render_master(
    segments: List[Dict[str, Any]],
    total_duration: float,
    width: int,
    height: int,
    fps: float,
    lut_path: Optional[Path],
    lower_third_path: Optional[Path],
    lower_third_start_s: float,
    music_path: Optional[Path],
    target_lufs: float,
    out_master: Path,
    captions: Optional[Path] = None,
    broll=(),
    motion=(),
    sound_cues=(),
    typography="sans",
) -> Dict[str, Any]:
    """Assemble video timeline, grade, alpha composite, mix audio, and 2-pass -14 LUFS master."""
    tmp_dir = Path(tempfile.mkdtemp(prefix="vel_pipe_render_"))
    try:
        # 1. Assemble visual timeline (with optional per-shot kinetic FX via kinetic_fx.py)
        v_inputs: List[str] = []
        v_filters: List[str] = []
        kinetic_mod = None
        if any(seg.get("fx") for seg in segments):
            sys.path.insert(0, str(Path(__file__).resolve().parent))
            import kinetic_fx as kinetic_mod  # type: ignore

        for idx, seg in enumerate(segments):
            seg_fx = seg.get("fx") or []
            if seg_fx and kinetic_mod is not None:
                fx_out = tmp_dir / f"fx_seg_{idx:03d}.mp4"
                fx_params = seg.get("fx_params") or {}
                kinetic_mod.render_kinetic_segment(
                    input_path=Path(seg["media_path"]),
                    output_path=fx_out,
                    effects=seg_fx,
                    source_in_s=float(seg["source_in_s"]),
                    output_duration_s=float(seg["duration_s"]),
                    width=width,
                    height=height,
                    fps=fps,
                    **fx_params,
                )
                v_inputs.extend(["-i", str(fx_out)])
                v_filters.append(
                    f"[{idx}:v]{editorial.frame_filter(seg['duration_s'], fps)}[v{idx}]"
                )
            else:
                v_inputs.extend([
                    "-ss", f"{seg['source_in_s']:.4f}",
                    "-t", f"{seg['duration_s']:.4f}",
                    "-i", seg["media_path"],
                ])
                v_filters.append(
                    f"[{idx}:v]"
                    f"{cut_review.scale_filter(seg, width, height)},"
                    f"{editorial.frame_filter(seg['duration_s'], fps)}[v{idx}]"
                )

        concat_inputs = "".join(f"[v{i}]" for i in range(len(segments)))
        v_filters.append(f"{concat_inputs}concat=n={len(segments)}:v=1:a=0[vbase]")
        curr_v = "vbase"

        next_idx = len(segments)
        for i, item in enumerate(broll):
            v_inputs.extend(["-ss", str(item["source_in_s"]), "-t", str(item["duration_s"]),
                             "-i", item["media_path"]])
            start = item["timeline_in_s"]
            fit = cut_review.scale_filter({"framing": {"mode": "fit"}}, width, height)
            clock = editorial.frame_filter(item["duration_s"], fps)
            # frame_filter sets the time base to one frame. Add integer ticks
            # so a fractional start cannot be truncated to the previous frame.
            tick = editorial.frame_at(start, fps)
            v_filters.append(f"[{next_idx}:v]{fit},{clock},setpts=PTS+{tick}[cutaway{i}]")
            v_filters.append(f"[{curr_v}][cutaway{i}]overlay=eof_action=pass:repeatlast=0[inserted{i}]")
            curr_v = f"inserted{i}"
            next_idx += 1

        # Fade the composite picture, including inserts. Keep the timeline length.
        for i, seg in enumerate(segments):
            if seg.get("transition") == "dip":
                end = seg["timeline_in_s"] + seg["duration_s"]
                span = min(0.2, seg["duration_s"] / 2)
                # Limit each fade to this shot. Later pictures must stay visible.
                v_filters.append(f"[{curr_v}]fade=t=out:st={end-span:.6f}:d={span:.6f}:"
                                 f"enable='gte(t,{end-span:.6f})*lt(t,{end-0.5/fps:.6f})'[dip{i}]")
                curr_v = f"dip{i}"

        if lut_path and lut_path.exists():
            escaped_lut = escape_ffmpeg_filter_path(lut_path)
            v_filters.append(f"[{curr_v}]lut3d=file='{escaped_lut}'[vlut]")
            curr_v = "vlut"

        if lower_third_path and lower_third_path.exists():
            v_inputs.extend(["-i", str(lower_third_path.resolve())])
            v_filters.append(f"[{next_idx}:v]format=rgba,setpts=PTS-STARTPTS+{lower_third_start_s:.4f}/TB[ov]")
            v_filters.append(f"[{curr_v}][ov]overlay=0:0:eof_action=pass:shortest=0,format=yuv420p[vout]")
            curr_v = "vout"
            next_idx += 1

        if motion:
            track = tmp_dir / "motion.ass"
            inserts.write_ass(track, motion, width, height)
            v_filters.append(f"[{curr_v}]ass=filename='{escape_ffmpeg_filter_path(track)}'[marked]")
            curr_v = "marked"

        if captions:
            local = tmp_dir / "captions.srt"
            shutil.copyfile(captions, local)
            margin = 52 if height > width else 24
            size = 11 if height > width else 17
            font = "DejaVu Serif" if typography == "serif" else "DejaVu Sans"
            bold = -1 if typography == "bold" else 0
            css = (f"FontName={font},FontSize={size},Bold={bold},PrimaryColour=&H00FFFFFF,"
                   f"OutlineColour=&H50000000,Outline=0.85,Shadow=0,Alignment=2,MarginV={margin}")
            v_filters.append(
                f"[{curr_v}]subtitles=filename='{escape_ffmpeg_filter_path(local)}':force_style='{css}'[captioned]"
            )
            curr_v = "captioned"

        video_only = tmp_dir / "video_only.mp4"
        cmd_v = [
            "ffmpeg", "-hide_banner", "-y",
            *v_inputs,
            "-filter_complex", ";".join(v_filters),
            "-map", f"[{curr_v}]",
            "-t", f"{total_duration:.4f}",
            "-c:v", "libx264", "-preset", "medium", "-crf", "18",
            "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
            "-r", str(fps), "-vsync", "cfr",
            "-an", str(video_only),
        ]
        run_cmd(cmd_v, check=True)

        # 2. Build clean raw audio mix (48 kHz stereo PCM WAV)
        raw_mix = tmp_dir / "raw_mix.wav"
        any_clip_audio = any(seg.get("has_audio", False) for seg in segments)
        fade_out_start = max(0.0, total_duration - 0.85)
        clip_fade = f"afade=t=in:st=0:d=0.005,afade=t=out:st={max(0, total_duration-0.01):.4f}:d=0.01"

        if any_clip_audio:
            a_inputs: List[str] = []
            a_filters: List[str] = []
            for idx, seg in enumerate(segments):
                if seg.get("has_audio", False):
                    a_inputs.extend([
                        "-ss", f"{seg['source_in_s']:.4f}",
                        "-t", f"{seg['duration_s']:.4f}",
                        "-i", seg["media_path"],
                    ])
                    a_filters.append(
                        f"[{idx}:a]aresample=48000,aformat=channel_layouts=stereo,"
                        f"apad,atrim=0:{seg['duration_s']:.6f},asetpts=PTS-STARTPTS"
                        f"{cut_review.soften_edges(segments, idx)}[a{idx}]"
                    )
                else:
                    a_inputs.extend(["-f", "lavfi", "-t", f"{seg['duration_s']:.4f}", "-i", "anullsrc=r=48000:cl=stereo"])
                    a_filters.append(f"[{idx}:a]asetpts=PTS-STARTPTS[a{idx}]")

        if any_clip_audio and music_path and music_path.exists():
            music_idx = len(segments)
            a_inputs.extend(["-stream_loop", "-1", "-t", f"{total_duration:.4f}", "-i", str(music_path.resolve())])
            a_concat = "".join(f"[a{i}]" for i in range(len(segments)))
            a_filters.append(f"{a_concat}concat=n={len(segments)}:v=0:a=1[clip_a]")
            a_filters.append("[clip_a]asplit=2[clip_main][clip_sc]")
            a_filters.append(
                f"[{music_idx}:a]aresample=48000,aformat=channel_layouts=stereo,"
                f"atrim=0:{total_duration:.4f},asetpts=PTS-STARTPTS,"
                f"volume=-10dB,afade=t=in:st=0:d=0.25,afade=t=out:st={fade_out_start:.3f}:d=0.80[mus_raw]"
            )
            a_filters.append(
                "[mus_raw][clip_sc]sidechaincompress=threshold=0.03:ratio=5:attack=25:release=250[mus_duck]"
            )
            a_filters.append(
                f"[clip_main][mus_duck]amix=inputs=2:duration=first:dropout_transition=2:normalize=0,"
                f"{clip_fade}[aout]"
            )
            run_cmd([
                "ffmpeg", "-hide_banner", "-y",
                *a_inputs,
                "-filter_complex", ";".join(a_filters),
                "-map", "[aout]",
                "-t", f"{total_duration:.4f}",
                "-c:a", "pcm_s24le", "-ar", "48000", "-ac", "2",
                str(raw_mix),
            ], check=True)
            mix_mode = "clip_audio_plus_ducked_music"
        elif music_path and music_path.exists():
            run_cmd([
                "ffmpeg", "-hide_banner", "-y",
                "-stream_loop", "-1", "-t", f"{total_duration:.4f}",
                "-i", str(music_path.resolve()),
                "-af", (
                    f"aresample=48000,aformat=channel_layouts=stereo,"
                    f"atrim=0:{total_duration:.4f},asetpts=PTS-STARTPTS,"
                    f"afade=t=in:st=0:d=0.25,afade=t=out:st={fade_out_start:.3f}:d=0.80"
                ),
                "-c:a", "pcm_s24le", "-ar", "48000", "-ac", "2",
                str(raw_mix),
            ], check=True)
            mix_mode = "music_bed_only"
        elif any_clip_audio:
            a_concat = "".join(f"[a{i}]" for i in range(len(segments)))
            a_filters.append(
                f"{a_concat}concat=n={len(segments)}:v=0:a=1,"
                f"{clip_fade}[aout]"
            )
            run_cmd([
                "ffmpeg", "-hide_banner", "-y",
                *a_inputs,
                "-filter_complex", ";".join(a_filters),
                "-map", "[aout]",
                "-t", f"{total_duration:.4f}",
                "-c:a", "pcm_s24le", "-ar", "48000", "-ac", "2",
                str(raw_mix),
            ], check=True)
            mix_mode = "clip_audio_only"
        else:
            run_cmd([
                "ffmpeg", "-hide_banner", "-y",
                "-f", "lavfi", "-t", f"{total_duration:.4f}",
                "-i", "anullsrc=r=48000:cl=stereo",
                "-c:a", "pcm_s24le", str(raw_mix),
            ], check=True)
            mix_mode = "silent_track"

        if sound_cues:
            enhanced = tmp_dir / "enhanced.wav"
            direction.mix_cues(raw_mix, enhanced, sound_cues)
            raw_mix = enhanced
            mix_mode = "scene_sound" if mix_mode == "silent_track" else mix_mode + "_scene_sound"

        # 3. 2-Pass EBU R128 loudnorm (-14.0 LUFS, TP=-1.8 dBTP headroom for AAC inter-sample peaks, LRA=7.0 LU)
        tp_target = -2.2
        lra_target = 7.0
        _, _, p1_err = run_cmd([
            "ffmpeg", "-hide_banner", "-y",
            "-i", str(raw_mix),
            "-af", f"loudnorm=I={target_lufs:.1f}:TP={tp_target:.1f}:LRA={lra_target:.1f}:print_format=json",
            "-f", "null", "-",
        ], check=True)
        stats = parse_loudnorm_json(p1_err)

        master_audio = tmp_dir / "master_audio.m4a"
        if mix_mode == "silent_track":
            ln_filter = "anull"
        elif stats and stats.get("input_i") not in (None, "-inf"):
            ln_filter = (
                f"loudnorm=I={target_lufs:.1f}:TP={tp_target:.1f}:LRA={lra_target:.1f}:"
                f"measured_I={stats['input_i']}:measured_LRA={stats['input_lra']}:"
                f"measured_TP={stats['input_tp']}:measured_thresh={stats['input_thresh']}:"
                f"offset={stats['target_offset']}:linear=true,"
                f"alimiter=limit=-2.2dB:level=false:attack=5:release=50:latency=1,"
                f"aresample=48000"
            )
        else:
            ln_filter = f"loudnorm=I={target_lufs:.1f}:TP={tp_target:.1f}:LRA={lra_target:.1f},alimiter=limit=-2.2dB:level=false:attack=5:release=50:latency=1,aresample=48000"

        run_cmd([
            "ffmpeg", "-hide_banner", "-y",
            "-i", str(raw_mix),
            "-af", ln_filter,
            "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-ac", "2",
            str(master_audio),
        ], check=True)

        # Both tracks are already trimmed. AAC timestamps can round down by a
        # fraction of a millisecond. Truncating to that track loses final B-frames.
        out_master.parent.mkdir(parents=True, exist_ok=True)
        run_cmd([
            "ffmpeg", "-hide_banner", "-y",
            "-i", str(video_only),
            "-i", str(master_audio),
            "-map", "0:v:0", "-map", "1:a:0",
            "-c:v", "copy", "-c:a", "copy",
            "-movflags", "+faststart",
            str(out_master),
        ], check=True)

        return {
            "mix_mode": mix_mode,
            "loudnorm_pass1": stats,
            "master_path": str(out_master.resolve()),
        }
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


def run_quality_check(cmd, report_path, verdict_key):
    """A failed subprocess must never borrow a passing report from an earlier render."""
    with tempfile.TemporaryDirectory(dir=report_path.parent) as temp:
        fresh = Path(temp) / report_path.name
        rc, _, err = run_cmd([*cmd, "--json", str(fresh)])
        try:
            result = json.loads(fresh.read_text(encoding="utf-8"))
            if not isinstance(result, dict) or result.get(verdict_key) not in ("PASS", "WARN", "FAIL"):
                raise ValueError("Missing verdict")
            if rc and result[verdict_key] != "FAIL":
                raise ValueError("Check exited unsuccessfully")
        except (ValueError, OSError) as exc:
            rc = 1
            result = {verdict_key: "FAIL", "checks": [{"check": "QA execution", "status": "FAIL",
                      "detail": err.strip()[-500:] or str(exc)}]}
            fresh.write_text(json.dumps(result, indent=2), encoding="utf-8")
        fresh.replace(report_path)
    return rc, result


def write_audit_markdown(audit_json: Dict[str, Any], out_md: Path) -> None:
    bt = chr(96)
    m = audit_json.get("metadata", {})
    lines = [
        f"# Master QC Audit: {audit_json.get('file', '')}",
        "",
        f"**Overall Verdict:** **{audit_json.get('overall', 'UNKNOWN')}**",
        "",
        "## Video & Audio Specs",
        f"- **Resolution:** {bt}{m.get('width')}x{m.get('height')}{bt} @ {bt}{m.get('fps')} fps{bt} ({'CFR' if m.get('is_cfr') else 'VFR'})",
        f"- **Duration:** {bt}{m.get('duration_s')} s{bt}",
        f"- **Video Codec / PixFmt:** {bt}{m.get('codec')} / {m.get('pix_fmt')}{bt}",
        f"- **Color Tags:** {bt}{m.get('color_space')} / {m.get('color_primaries')} / {m.get('color_transfer')}{bt}",
        f"- **Audio Present:** {bt}{m.get('has_audio')}{bt}",
        "",
        "## Checks",
        "| Check | Status | Detail |",
        "|---|---|---|",
    ]
    for c in audit_json.get("checks", []):
        lines.append(f"| {c['check']} | **{c['status']}** | {c['detail']} |")
    out_md.write_text("\n".join(lines) + "\n", encoding="utf-8")


def render_pipeline_markdown(report: Dict[str, Any]) -> str:
    bt = chr(96)
    m = report["metrics"]
    lines = [
        f"# Video Edit Lab Pipeline Report: {report['project']}",
        "",
        f"- **Overall Status:** **{report['overall_status']}**",
        f"- **Generated (UTC):** {bt}{report['generated_at_utc']}{bt}",
        f"- **Output Directory:** {bt}{report['out_dir']}{bt}",
        "",
        "## Stage Summary",
        "| Stage | Name | Status | Summary |",
        "|---:|---|---|---|",
    ]
    for s in report["stages"]:
        lines.append(f"| {s['stage']} | {s['name']} | **{s['status']}** | {s['summary']} |")

    lines.extend([
        "",
        "## Key Master Metrics",
        f"- **Resolution & Frame Rate:** {bt}{m.get('resolution')} @ {m.get('fps')} fps (CFR={m.get('is_cfr')}){bt}",
        f"- **Duration & Cuts:** {bt}{m.get('duration_s')} s{bt} across {bt}{m.get('segment_count')}{bt} timeline segments",
        f"- **Integrated Loudness:** {bt}{m.get('integrated_lufs')} LUFS{bt} (target {bt}{report['config']['target_lufs']} LUFS{bt})",
        f"- **True Peak:** {bt}{m.get('true_peak_dbtp')} dBTP{bt} (ceiling {bt}<= -1.5 dBTP{bt})",
        f"- **Loudness Range (LRA):** {bt}{m.get('lra_lu')} LU{bt}",
        f"- **Clipped Samples:** {bt}{m.get('clipped_samples')}{bt}",
        f"- **Music Track Selected:** {bt}{m.get('music_track')}{bt}",
        f"- **Originality Check (vs Reference):** {bt}{m.get('originality_status')}{bt} (mean NCC={bt}{m.get('originality_mean_ncc')}{bt})",
        "",
        "## Deliverables",
    ])
    for label, path_val in report["artifacts"].items():
        if path_val:
            lines.append(f"- **{label}:** {bt}{path_val}{bt}")
    if report.get("joins"):
        lines.extend(["", "## Cut points", ""])
        for row in report["joins"]:
            label = f"Frame {row['frame']} ({row['time_s']:.3f}s)"
            if row.get("preview"):
                label = f"[{label}]({row['preview']})"
            lines.append(f"- {label} · " + (" ".join(row["flags"]) or "No flash or audio spike flagged."))
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Single-command Video Edit Lab master studio pipeline orchestrator."
    )
    parser.add_argument("--clips", nargs="+", required=True, help="One or more video files or a folder of clips")
    parser.add_argument("--out-dir", required=True, help="Output folder for all project deliverables")
    parser.add_argument("--project", help="Project name (default: derived from --out-dir basename)")
    parser.add_argument("--reference", help="Optional reference video for style extraction and final comparison")
    soundtrack = parser.add_mutually_exclusive_group()
    soundtrack.add_argument("--auto-music", action="store_true", help="Select a library track by tempo")
    parser.add_argument("--broll", nargs="+", help="Footage available to story inserts (original sound stays on A1)")
    parser.add_argument("--captions", type=Path, help="Burn plain UTF-8 SRT timed to the finished edit")
    soundtrack.add_argument("--music", help="Optional explicit music audio file")
    soundtrack.add_argument("--no-music", action="store_true", help="Leave source sound alone even if the library has music")
    parser.add_argument("--sound-catalog", help="Optional JSON sound catalog to auto-import into --library-db if empty")
    parser.add_argument("--library-db", default=str(DEFAULT_LIBRARY_DB), help=f"Path to asset library DB (default: {DEFAULT_LIBRARY_DB})")
    parser.add_argument("--lut-preset", default="none", choices=VALID_LUTS, help="Optional 3D .cube LUT preset via build_lut.py (default: none)")
    parser.add_argument("--title", help="Optional editorial lower-third headline (renders ProRes 4444 alpha overlay)")
    parser.add_argument("--subtitle", default="", help="Optional editorial lower-third subtitle")
    parser.add_argument("--aspect", default="16:9", choices=("16:9", "9:16"), help="Output aspect ratio (default: 16:9)")
    parser.add_argument("--fps", type=float, default=24.0, help="Target CFR frame rate (default: 24)")
    parser.add_argument("--max-duration", type=float, help="Optional maximum total edit duration in seconds")
    parser.add_argument("--target-lufs", type=float, default=-14.0, help="Target integrated loudness in LUFS (default: -14.0)")
    parser.add_argument("--fx", default="none", help="Optional kinetic FX via kinetic_fx.py: none, auto, or comma-separated (velocity_ramp,punch_zoom,impact_shake,flash_hit,directional_blur)")
    parser.add_argument("--story-captions", action="store_true", help="Burn corrected speech saved in a Studio story")
    parser.add_argument("--sound-map", type=Path, help="Explicit room and action sounds for visual cues")
    parser.add_argument("--vision", type=Path, help="Local CLIP folder for the sound map")
    parser.add_argument("--no-whisper", action="store_true", help="Pass --no-whisper to mix_listen_qa.py")
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--story", type=Path, help="Ordered shots with roles, reasons and optional source ranges")
    source.add_argument("--cutlist", type=Path, help="Render the V1 order and source ranges of a rough cut")
    parser.add_argument("--style", help="Style card ID. Explicit CLI flags take precedence.")
    parser.add_argument("--framing", choices=("auto", "center", "fit"),
                        help="Protect faces and focus regions, force center crop, or fit the entire picture")
    editorial.add_options(parser)
    preliminary, _ = parser.parse_known_args()
    try:
        card = editorial.load_card(preliminary.style)
    except ValueError as exc:
        parser.error(str(exc))
    defaults = {k.replace("-", "_"): v for k, v in card.get("pipeline_flags", {}).items()
                if k in {"fps", "lut-preset", "target-lufs", "aspect", "fx"}}
    parser.set_defaults(**defaults)
    args = parser.parse_args()
    if args.framing is None:
        # Manual kinetic effects already have a fixed crop in their own renderer.
        args.framing = "auto" if args.fx.strip().lower() in {"", "none", "auto"} else "center"
    if not 1 <= args.fps <= 240 or (args.max_duration is not None and not 0 < args.max_duration < float("inf")):
        parser.error("Choose a positive duration and frame rate between 1 and 240.")

    if shutil.which("ffmpeg") is None or shutil.which("ffprobe") is None:
        print("ERROR: ffmpeg and ffprobe must be installed on PATH.", file=sys.stderr)
        return 1

    scripts_dir = Path(__file__).resolve().parent
    out_dir = Path(args.out_dir).expanduser().resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    project = args.project or re.sub(r"[^A-Za-z0-9_-]+", "_", out_dir.name).strip("_") or "vel_project"
    width, height = (1920, 1080) if args.aspect == "16:9" else (1080, 1920)
    fps = float(args.fps)

    stages: List[Dict[str, Any]] = []
    artifacts: Dict[str, Optional[str]] = {}
    hard_fail = False

    print(f"=== VIDEO EDIT LAB MASTER PIPELINE: {project} ===")
    print(f"Output Dir: {out_dir} | Format: {width}x{height} @ {fps} fps | Target: {args.target_lufs} LUFS")

    # -------------------------------------------------------------------------
    # STAGE 1: Ingest & Reference Analysis
    # -------------------------------------------------------------------------
    print("\n[Stage 1/6] Ingesting clips & analyzing reference...")
    clip_paths = discover_clips(args.clips)
    probed_clips = [probe_media(p) for p in clip_paths]
    print(f"  Discovered {len(probed_clips)} clip(s): " + ", ".join(c["name"] for c in probed_clips))

    ref_report: Optional[Dict[str, Any]] = None
    target_bpm = 120.0
    target_asl = 3.0
    ref_path: Optional[Path] = None

    if args.reference:
        ref_path = Path(args.reference).expanduser().resolve()
        if not ref_path.exists():
            print(f"ERROR: Reference video not found: {ref_path}", file=sys.stderr)
            return 1
        ref_json = out_dir / "01_reference_style.json"
        ref_md = out_dir / "01_reference_style.md"
        run_cmd([
            sys.executable, str(scripts_dir / "analyze_reference.py"),
            "--input", str(ref_path),
            "--out", str(ref_json),
            "--md", str(ref_md),
        ], check=True)
        ref_report = json.loads(ref_json.read_text(encoding="utf-8"))
        beats_info = ref_report.get("beats", {})
        cuts_info = ref_report.get("cuts", {})
        if beats_info.get("available") and beats_info.get("tempo_bpm"):
            target_bpm = float(beats_info["tempo_bpm"])
        if cuts_info.get("avg_shot_length_s"):
            target_asl = max(1.8, min(4.5, float(cuts_info["avg_shot_length_s"])))
        artifacts["reference_style_json"] = str(ref_json)
        artifacts["reference_style_md"] = str(ref_md)
        s1_summary = (
            f"Ingested {len(probed_clips)} clips; analyzed {ref_path.name} "
            f"(BPM={target_bpm:.1f}, target ASL={target_asl:.2f}s)"
        )
    else:
        s1_summary = f"Ingested {len(probed_clips)} clips (default BPM={target_bpm:.1f}, ASL={target_asl:.2f}s)"

    stages.append({"stage": 1, "name": "Ingest & Reference Analysis", "status": "PASS", "summary": s1_summary})
    print(f"  [PASS] {s1_summary}")

    # Decide before touching the persistent sound library. Preview and render use the same plan.
    def frame_shot(shot, clip, index):
        preview = out_dir / "shot_review" / f"shot_{index:04d}.jpg" if args.plan_only else None
        cut_review.plan_framing(shot, clip, width / height, args.framing, preview)

    try:
        segments, total_duration = editorial.plan_shots(
            probed_clips, args, card, compute_target_shot_len(target_asl, target_bpm, fps), frame_shot=frame_shot)
    except (ValueError, KeyError, OSError, TypeError) as exc:
        parser.error(str(exc))
    try:
        assets = [probe_media(p) for p in discover_clips(args.broll)] if args.broll else []
        broll, motion = inserts.plan(segments, assets, fps)
        spec = editorial.read_json(args.story) if args.story else {}
        typography = spec.get("typography", "sans")
        if typography not in ("sans", "serif", "bold"):
            parser.error("Unknown caption type.")
        if args.story_captions:
            if args.captions or not args.story:
                parser.error("Use --story-captions with --story and without --captions.")
            args.captions = out_dir / "story-captions.srt"
            footage.write_srt(args.captions, direction.timeline_cues(spec, segments))
        sound_cues = []
        if bool(args.sound_map) != bool(args.vision):
            parser.error("Use --sound-map and --vision together.")
        if args.sound_map:
            rules = editorial.read_json(args.sound_map)
            if not isinstance(rules, list) or not all(isinstance(r, dict) and isinstance(r.get("scene"), str) for r in rules):
                parser.error("Invalid scene list.")
            vision = direction.Vision(args.vision, [r["scene"] for r in rules])
            sound_cues = direction.sound_plan(segments, args.sound_map, vision)
            (out_dir / "sound-cues.json").write_text(json.dumps(sound_cues, indent=2), encoding="utf-8")
    except (ValueError, KeyError, TypeError, OSError, ImportError) as exc:
        parser.error(str(exc))
    if args.captions:
        validate_captions(args.captions, total_duration, parser)
    lower_third_start_s = lower_third_dur_s = 0.0
    title_layout = None
    if args.title:
        if total_duration < 1.25:
            parser.error("Allow at least 1.25 seconds to show a title.")
        lower_third_start_s = round(min(0.8, max(0.0, total_duration - 1.8)) * fps) / fps
        lower_third_dur_s = round(min(3.2, total_duration - lower_third_start_s) * fps) / fps
        if not args.title.strip():
            parser.error("Supply a readable title or omit --title.")
        try:
            title_layout = cut_review.plan_title(
                segments, lower_third_start_s, lower_third_dur_s, height > width, bool(args.captions)
            )
        except (ValueError, subprocess.CalledProcessError) as exc:
            parser.error(str(exc))
    editorial.write_decisions(out_dir, segments, args.style)
    with (out_dir / "edit_decisions.md").open("a", encoding="utf-8") as notes:
        for cue in sound_cues:
            notes.write(f"\n{cue['kind']} sound {Path(cue['path']).name} at {cue['at']:.2f}s for {cue['scene']}.\n")
        for item in broll:
            notes.write(f"\nInsert {Path(item['media_path']).name} at {item['timeline_in_s']:.2f}s for {item['duration_s']:.2f}s.\n")
        for cue in motion:
            notes.write(f"\nCallout {cue['label']} at {cue['start']:.2f}s.\n")
        if title_layout:
            notes.write(f"\nTitle in {title_layout['position']} based on {title_layout['samples']} samples. "
                        "Check the rendered title against faces, text and action.\n")
            if title_layout["face_risk"]:
                notes.write("A face may be covered. Shorten or omit the title.\n")
        for warning in cut_review.repeated_views(segments, out_dir):
            notes.write(f"\n{warning}\n")
    artifacts["edit_decisions"] = str(out_dir / "edit_decisions.md")
    artifacts["edit_json"] = str(out_dir / "edit_decisions.json")
    print(f"  Review {len(segments)} shots in {artifacts['edit_decisions']}")
    if args.plan_only:
        return 0

    # -------------------------------------------------------------------------
    # STAGE 2: Asset Library & Anti-Reuse Music Selection
    # -------------------------------------------------------------------------
    print("\n[Stage 2/6] Initializing Asset Library & selecting music bed...")
    db_path = Path(args.library_db).expanduser().resolve()
    if not db_path.exists():
        run_cmd([sys.executable, str(scripts_dir / "asset_library.py"), "--db", str(db_path), "init"], check=True)

    db_data = json.loads(db_path.read_text(encoding="utf-8"))
    if args.sound_catalog and len(db_data.get("sounds", [])) == 0:
        cat_path = Path(args.sound_catalog).expanduser().resolve()
        if cat_path.exists():
            run_cmd([
                sys.executable, str(scripts_dir / "asset_library.py"),
                "--db", str(db_path), "import-sounds", "--catalog", str(cat_path),
            ], check=True)
            db_data = json.loads(db_path.read_text(encoding="utf-8"))

    if ref_report and artifacts.get("reference_style_json"):
        run_cmd([
            sys.executable, str(scripts_dir / "asset_library.py"),
            "--db", str(db_path), "add-style",
            "--from-json", str(artifacts["reference_style_json"]),
            "--name", f"{project}_ref_style",
            "--tags", f"pipeline,{args.aspect},{int(round(fps))}fps",
        ], check=True)

    music_path: Optional[Path] = None
    music_label = "None"
    if args.music:
        mp = Path(args.music).expanduser().resolve()
        if not mp.exists():
            print(f"ERROR: Explicit music file not found: {mp}", file=sys.stderr)
            return 1
        music_path = mp
        music_label = f"Explicit: {mp.name}"
    elif args.auto_music and len(db_data.get("sounds", [])) > 0:
        picked = select_music_from_library(scripts_dir, db_path, target_bpm, project)
        if picked:
            music_path = Path(picked["path"]).resolve()
            music_label = f"{picked['id']} - {picked.get('title', music_path.name)} ({picked.get('bpm', 'N/A')} BPM)"

    artifacts["library_db"] = str(db_path)
    s2_summary = f"Library has {len(db_data.get('sounds', []))} sounds; music selected: {music_label}"
    stages.append({"stage": 2, "name": "Asset Library & Music Selection", "status": "PASS", "summary": s2_summary})
    print(f"  [PASS] {s2_summary}")

    # -------------------------------------------------------------------------
    # STAGE 3: 3D LUT + Timeline JSON + Editable NLE Interchange
    # -------------------------------------------------------------------------
    print("\n[Stage 3/6] Building 3D LUT, timeline plan, and NLE exports (.otio/.fcpxml/.edl)...")
    lut_path: Optional[Path] = None
    if args.lut_preset and args.lut_preset != "none":
        lut_path = out_dir / "02_grade.cube"
        run_cmd([
            sys.executable, str(scripts_dir / "build_lut.py"),
            "--preset", args.lut_preset,
            "--out", str(lut_path),
        ], check=True)
        artifacts["lut_cube"] = str(lut_path)

    fields = ("name", "media_path", "source_in_s", "duration_s", "timeline_in_s", "source_duration_s", "has_audio")
    v1_clips = [{k: s[k] for k in fields} for s in segments]
    a1_clips = [dict(s, name="Audio_" + s["name"]) for s, shot in zip(v1_clips, segments) if shot["has_audio"]]
    markers = [
        {"name": "Check repetition" if s["reviews"] else f"{i:02d}_{s['role']}", "time_s": s["timeline_in_s"],
         "color": "YELLOW" if s["reviews"] else ("GREEN" if s["role"] in {"payoff", "proof"} else "BLUE"),
         "comment": s["selection_reason"] + " " + s["effect_reason"]}
        for i, s in enumerate(segments, 1)
    ]

    for cue in motion:
        markers.append({"name": "Callout", "comment": cue["label"], "time_s": cue["start"], "color": "BLUE"})
    lower_third_path: Optional[Path] = None
    v3_clips: List[Dict[str, Any]] = []
    if args.title:
        lower_third_path = out_dir / "04_lower_third_alpha.mov"
        v3_clips.append({
            "name": "Editorial_Lower_Third_Alpha",
            "media_path": str(lower_third_path),
            "source_in_s": 0.0,
            "source_duration_s": lower_third_dur_s,
            "has_audio": False,
            "duration_s": lower_third_dur_s,
            "timeline_in_s": lower_third_start_s,
        })

    a7_clips: List[Dict[str, Any]] = []
    if music_path:
        a7_clips.append({
            "name": f"Music_Bed_{music_path.stem[:24]}",
            "media_path": str(music_path),
            "source_in_s": 0.0,
            "duration_s": total_duration,
            "timeline_in_s": 0.0,
        })

    timeline_plan: Dict[str, Any] = {
        "timeline_name": project,
        "fps": fps,
        "width": width,
        "height": height,
        "tracks": {
            "V1_A_ROLL": v1_clips,
            "V2_B_ROLL": broll,
            "V3_GRAPHICS": v3_clips,
            "A1_DIALOGUE": a1_clips,
            "A3_FOLEY_SFX": [],
            "A5_AMBIENCE": [],
            "A7_MUSIC": a7_clips,
        },
        "markers": markers,
    }

    timeline_json_path = out_dir / "03_timeline.json"
    timeline_json_path.write_text(json.dumps(timeline_plan, indent=2), encoding="utf-8")

    nle_tmp = Path(tempfile.mkdtemp(prefix="vel_nle_"))
    try:
        run_cmd([
            sys.executable, str(scripts_dir / "export_otio.py"),
            "--input", str(timeline_json_path),
            "--out-dir", str(nle_tmp),
            "--formats", "otio,fcpxml,edl",
        ], check=True)
        base_name = re.sub(r"[^A-Za-z0-9_-]+", "_", project)
        for ext in ("otio", "fcpxml", "edl"):
            src = nle_tmp / f"{base_name}.{ext}"
            dst = out_dir / f"03_timeline.{ext}"
            if src.exists():
                shutil.move(str(src), str(dst))
                artifacts[f"timeline_{ext}"] = str(dst)
    finally:
        shutil.rmtree(nle_tmp, ignore_errors=True)

    artifacts["timeline_json"] = str(timeline_json_path)
    s3_summary = (
        f"Built {len(segments)}-shot timeline ({total_duration:.2f}s @ {fps}fps), "
        f"LUT={args.lut_preset}, exported .otio/.fcpxml/.edl"
    )
    stages.append({"stage": 3, "name": "3D LUT & NLE Interchange", "status": "PASS", "summary": s3_summary})
    print(f"  [PASS] {s3_summary}")

    # -------------------------------------------------------------------------
    # STAGE 4: Alpha Motion Graphics Overlay (Optional)
    # -------------------------------------------------------------------------
    print("\n[Stage 4/6] Rendering alpha motion graphics overlay...")
    if args.title and lower_third_path is not None:
        html_path = out_dir / "04_lower_third.html"
        html_content = build_editorial_lower_third_html(
            title=args.title,
            subtitle=args.subtitle,
            duration_s=lower_third_dur_s,
            width=width,
            height=height,
            style=args.style,
            layout=title_layout,
        )
        html_path.write_text(html_content, encoding="utf-8")
        run_cmd([
            sys.executable, str(scripts_dir / "render_motion_alpha.py"),
            "--html", str(html_path),
            "--out", str(lower_third_path),
            "--width", str(width),
            "--height", str(height),
            "--fps", str(fps),
            "--duration", f"{lower_third_dur_s:.6f}",
            "--transparent",
        ], check=True)
        artifacts["lower_third_html"] = str(html_path)
        artifacts["lower_third_alpha_mov"] = str(lower_third_path)
        s4_summary = f"Rendered ProRes 4444 alpha lower-third ({lower_third_dur_s:.2f}s) for '{args.title}'"
        stages.append({"stage": 4, "name": "Alpha Motion Graphics", "status": "PASS", "summary": s4_summary})
        print(f"  [PASS] {s4_summary}")
    else:
        s4_summary = "Skipped (--title not provided)"
        stages.append({"stage": 4, "name": "Alpha Motion Graphics", "status": "SKIP", "summary": s4_summary})
        print(f"  [SKIP] {s4_summary}")

    # -------------------------------------------------------------------------
    # STAGE 5: Master Render & 2-Pass -14 LUFS Mastering
    # -------------------------------------------------------------------------
    print("\n[Stage 5/6] Rendering graded master & 2-pass EBU R128 mastering...")
    master_path = out_dir / "05_master.mp4"
    render_info = render_master(
        segments=segments,
        total_duration=total_duration,
        width=width,
        height=height,
        fps=fps,
        lut_path=lut_path,
        lower_third_path=lower_third_path,
        lower_third_start_s=lower_third_start_s,
        music_path=music_path,
        target_lufs=float(args.target_lufs),
        out_master=master_path,
        captions=args.captions,
        broll=broll,
        motion=motion,
        typography=typography,
        sound_cues=sound_cues,
    )
    editorial.verify_frames(master_path, segments, fps)
    review = cut_review.inspect_joins(master_path, segments, fps, out_dir)
    artifacts["cut_review"] = str(out_dir / "cut_review.json")
    artifacts["master_mp4"] = str(master_path)
    s5_summary = f"Rendered {master_path.name} ({total_duration:.2f}s, mix={render_info['mix_mode']}, 2-pass loudnorm)"
    stages.append({"stage": 5, "name": "Master Render & Mastering", "status": "PASS", "summary": s5_summary})
    print(f"  [PASS] {s5_summary}")

    # -------------------------------------------------------------------------
    # STAGE 6: Automated Multi-Gate QA & Reference Diff
    # -------------------------------------------------------------------------
    print("\n[Stage 6/6] Running automated multi-gate QA & reference diff...")
    audit_json_path = out_dir / "06_audit_master.json"
    audit_md_path = out_dir / "06_audit_master.md"
    audit_sheet_path = out_dir / "06_audit_contact_sheet.jpg"
    silence_options = ["--expect-silence"] if render_info["mix_mode"] == "silent_track" else []
    audit_rc, audit_data = run_quality_check([
        sys.executable, str(scripts_dir / "audit_master.py"),
        "--input", str(master_path),
        "--sheet", str(audit_sheet_path),
        *silence_options,
        "--target-lufs", f"{args.target_lufs:.1f}",
        "--max-tp", "-1.5",
    ], audit_json_path, "overall")
    write_audit_markdown(audit_data, audit_md_path)
    artifacts["audit_master_json"] = str(audit_json_path)
    artifacts["audit_master_md"] = str(audit_md_path)
    artifacts["audit_contact_sheet"] = str(audit_sheet_path)

    mix_json_path = out_dir / "06_mix_listen_qa.json"
    mix_md_path = out_dir / "06_mix_listen_qa.md"
    mix_cmd = [
        sys.executable, str(scripts_dir / "mix_listen_qa.py"),
        str(master_path),
        "--target-lufs", f"{args.target_lufs:.1f}",
        "--max-tp", "-1.5",
        "--md", str(mix_md_path),
    ]
    if args.no_whisper:
        mix_cmd.append("--no-whisper")
    mix_rc, mix_data = run_quality_check(mix_cmd + silence_options, mix_json_path, "verdict")
    if "loudness" not in mix_data:
        mix_md_path.write_text("# Mix check failed\n\nSee 06_mix_listen_qa.json for details.\n", encoding="utf-8")
    artifacts["mix_listen_qa_json"] = str(mix_json_path)
    artifacts["mix_listen_qa_md"] = str(mix_md_path)

    compare_data: Optional[Dict[str, Any]] = None
    if ref_path is not None:
        cmp_sheet = out_dir / "06_compare_sheet.jpg"
        cmp_json = out_dir / "06_compare_reference.json"
        cmp_md = out_dir / "06_compare_reference.md"
        run_cmd([
            sys.executable, str(scripts_dir / "compare_reference.py"),
            "--reference", str(ref_path),
            "--edit", str(master_path),
            "--out-sheet", str(cmp_sheet),
            "--json", str(cmp_json),
            "--md", str(cmp_md),
        ], check=True)
        compare_data = json.loads(cmp_json.read_text(encoding="utf-8"))
        artifacts["compare_sheet_jpg"] = str(cmp_sheet)
        artifacts["compare_reference_json"] = str(cmp_json)
        artifacts["compare_reference_md"] = str(cmp_md)

    audit_verdict = audit_data.get("overall", "FAIL")
    mix_verdict = mix_data.get("verdict", "FAIL")
    qa_status = "WARN" if review["flagged"] or "WARN" in (audit_verdict, mix_verdict) else "PASS"
    if audit_rc != 0 or audit_verdict == "FAIL" or mix_rc != 0 or mix_verdict == "FAIL":
        qa_status = "FAIL"
        hard_fail = True

    orig_status = compare_data["originality"]["status"] if compare_data else "N/A"
    orig_ncc = compare_data["originality"]["mean_ncc"] if compare_data else None
    s6_summary = f"audit_master={audit_verdict}, mix_listen_qa={mix_verdict}, originality={orig_status}"
    s6_summary += f", flagged joins={review['flagged']}/{len(review['joins'])}"
    stages.append({"stage": 6, "name": "Multi-Gate QA & Reference Diff", "status": qa_status, "summary": s6_summary})
    print(f"  [{qa_status}] {s6_summary}")

    # -------------------------------------------------------------------------
    # Unified Report
    # -------------------------------------------------------------------------
    meta_out = audit_data.get("metadata", {})
    loud_out = mix_data.get("loudness", {})
    spec_out = mix_data.get("spectrum", {})
    overall_status = qa_status

    report: Dict[str, Any] = {
        "tool": "video-edit-lab/run_pipeline.py",
        "project": project,
        "joins": review["joins"],
        "overall_status": overall_status,
        "generated_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "out_dir": str(out_dir),
        "config": {
            "clips": [str(p) for p in clip_paths],
            "reference": str(ref_path) if ref_path else None,
            "aspect": args.aspect,
            "framing": args.framing,
            "width": width,
            "height": height,
            "fps": fps,
            "lut_preset": args.lut_preset,
            "fx": args.fx,
            "style": args.style,
            "title": args.title,
            "title_layout": title_layout,
            "captions": str(args.captions) if args.captions else None,
            "subtitle": args.subtitle,
            "max_duration": args.max_duration,
            "target_lufs": args.target_lufs,
        },
        "metrics": {
            "resolution": f"{meta_out.get('width', width)}x{meta_out.get('height', height)}",
            "fps": meta_out.get("fps", fps),
            "is_cfr": meta_out.get("is_cfr", True),
            "duration_s": meta_out.get("duration_s", total_duration),
            "segment_count": len(segments),
            "integrated_lufs": loud_out.get("integrated_lufs"),
            "true_peak_dbtp": loud_out.get("true_peak_dbtp"),
            "lra_lu": loud_out.get("lra_lu"),
            "clipped_samples": spec_out.get("clipped_samples"),
            "music_track": music_label,
            "originality_status": orig_status,
            "originality_mean_ncc": orig_ncc,
        },
        "stages": stages,
        "artifacts": artifacts,
    }

    report_json_path = out_dir / "pipeline_report.json"
    report_md_path = out_dir / "pipeline_report.md"
    artifacts["pipeline_report_json"] = str(report_json_path)
    artifacts["pipeline_report_md"] = str(report_md_path)
    report_json_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    report_md_path.write_text(render_pipeline_markdown(report), encoding="utf-8")

    print("\n=== PIPELINE COMPLETE ===")
    print(f"Overall Status : {overall_status}")
    print(f"Master MP4     : {master_path}")
    print(f"Loudness       : {loud_out.get('integrated_lufs')} LUFS | {loud_out.get('true_peak_dbtp')} dBTP | LRA {loud_out.get('lra_lu')} LU | Clips={spec_out.get('clipped_samples')}")
    print("NLE Exports    : 03_timeline.otio, 03_timeline.fcpxml, 03_timeline.edl")
    print(f"Report         : {report_md_path}")

    return 1 if hard_fail else 0


if __name__ == "__main__":
    sys.exit(main())
