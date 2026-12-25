#!/usr/bin/env python3
"""
Video Edit Lab: Deterministic Virtual-Clock Motion Renderer (render_motion_alpha.py)

Renders HTML/CSS/SVG/JS motion graphics frame-by-frame under a frozen browser clock
(Date.now, performance.now, requestAnimationFrame, setTimeout, Web Animations API)
so zero frames ever drop regardless of CPU speed.

Outputs:
  - .mov -> ProRes 4444 (prores_ks -profile:v 4 -pix_fmt yuva444p10le) with true alpha
  - .mp4 -> H.264 (libx264 -pix_fmt yuv420p)

Author: Video Edit Lab (@MercyDeGreat)
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Optional, Tuple


VIRTUAL_CLOCK_INIT_JS = r"""
(() => {
  const OriginalDate = window.Date;
  let nowMs = 0;
  let nextRafId = 1;
  let nextTimerId = 1;
  const rafQueue = new Map();
  const timers = new Map();

  class VirtualDate extends OriginalDate {
    constructor(...args) {
      if (args.length === 0) {
        super(1700000000000 + nowMs);
      } else {
        super(...args);
      }
    }
    static now() {
      return 1700000000000 + nowMs;
    }
  }
  window.Date = VirtualDate;

  try {
    Object.defineProperty(window.performance, "now", {
      configurable: true,
      value: () => nowMs,
    });
  } catch (_) {
    window.performance.now = () => nowMs;
  }

  window.requestAnimationFrame = (cb) => {
    const id = nextRafId++;
    rafQueue.set(id, cb);
    return id;
  };

  window.cancelAnimationFrame = (id) => {
    rafQueue.delete(id);
  };

  window.setTimeout = (fn, delay = 0, ...args) => {
    const id = nextTimerId++;
    timers.set(id, {
      fn,
      args,
      due: nowMs + Math.max(0, Number(delay) || 0),
      interval: null,
    });
    return id;
  };

  window.clearTimeout = (id) => {
    timers.delete(id);
  };

  window.setInterval = (fn, delay = 16, ...args) => {
    const id = nextTimerId++;
    const step = Math.max(1, Number(delay) || 16);
    timers.set(id, {
      fn,
      args,
      due: nowMs + step,
      interval: step,
    });
    return id;
  };

  window.clearInterval = (id) => {
    timers.delete(id);
  };

  function syncAnimations(tMs) {
    if (!document.getAnimations) return;
    const anims = document.getAnimations({ subtree: true });
    for (const anim of anims) {
      try {
        anim.pause();
        anim.currentTime = tMs;
      } catch (_) {}
    }
  }

  window.__VEL_STEP_FRAME__ = (frameIdx, totalFrames, fps) => {
    const tMs = (frameIdx * 1000.0) / fps;
    nowMs = tMs;

    const dueIds = [];
    for (const [id, t] of timers.entries()) {
      if (t.due <= nowMs) dueIds.push(id);
    }
    dueIds.sort((a, b) => (timers.get(a)?.due || 0) - (timers.get(b)?.due || 0));
    for (const id of dueIds) {
      const t = timers.get(id);
      if (!t) continue;
      if (t.interval !== null) {
        t.due = nowMs + t.interval;
      } else {
        timers.delete(id);
      }
      try {
        if (typeof t.fn === "function") t.fn(...t.args);
      } catch (_) {}
    }

    const pending = Array.from(rafQueue.entries());
    rafQueue.clear();
    for (const [, cb] of pending) {
      try {
        cb(nowMs);
      } catch (_) {}
    }

    syncAnimations(tMs);

    const detail = {
      frame: frameIdx,
      totalFrames,
      fps,
      timeMs: tMs,
      timeSec: tMs / 1000.0,
      progress: totalFrames > 1 ? frameIdx / (totalFrames - 1) : 1.0,
    };
    window.dispatchEvent(new CustomEvent("vel:frame", { detail }));
    return detail;
  };
})();
"""


def build_demo_html(duration_s: float, width: int, height: int) -> str:
    """Editorial dark-glass lower-third title card with zero AI neon slop."""
    dur_ms = int(round(duration_s * 1000))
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
    left: 88px;
    bottom: 92px;
    display: flex;
    align-items: stretch;
    gap: 20px;
    padding: 22px 34px 22px 24px;
    background: rgba(12, 13, 16, 0.88);
    border: 1px solid rgba(245, 242, 235, 0.14);
    border-radius: 6px;
    box-shadow: 0 24px 48px rgba(0, 0, 0, 0.38);
    opacity: 0;
    transform: translateY(28px);
    will-change: transform, opacity;
  }}
  .accent-bar {{
    width: 3px;
    background: #D8B46A;
    border-radius: 2px;
    transform-origin: top center;
    transform: scaleY(0);
  }}
  .copy {{
    display: flex;
    flex-direction: column;
    justify-content: center;
    gap: 6px;
    overflow: hidden;
  }}
  .kicker {{
    font-size: 13px;
    font-weight: 600;
    letter-spacing: 0.18em;
    text-transform: uppercase;
    color: #D8B46A;
    opacity: 0;
    transform: translateY(10px);
  }}
  .headline {{
    font-size: 32px;
    font-weight: 700;
    letter-spacing: -0.02em;
    line-height: 1.12;
    color: #F5F2EB;
    opacity: 0;
    transform: translateY(14px);
  }}
  .subhead {{
    font-size: 16px;
    font-weight: 400;
    letter-spacing: 0.01em;
    color: #B4BAC4;
    opacity: 0;
    transform: translateY(10px);
  }}
</style>
</head>
<body>
  <div class="stage">
    <div class="lower-third" id="card">
      <div class="accent-bar" id="bar"></div>
      <div class="copy">
        <div class="kicker" id="kicker">VIDEO EDIT LAB</div>
        <div class="headline" id="headline">Editorial Motion, Frame Locked</div>
        <div class="subhead" id="subhead">ProRes 4444 Alpha Channel Composite (@MercyDeGreat)</div>
      </div>
    </div>
  </div>
<script>
  const TOTAL_MS = {dur_ms};

  function clamp01(x) {{
    return Math.max(0, Math.min(1, x));
  }}

  function easeOutCubic(t) {{
    return 1 - Math.pow(1 - clamp01(t), 3);
  }}

  function easeInCubic(t) {{
    const c = clamp01(t);
    return c * c * c;
  }}

  const card = document.getElementById("card");
  const bar = document.getElementById("bar");
  const kicker = document.getElementById("kicker");
  const headline = document.getElementById("headline");
  const subhead = document.getElementById("subhead");

  window.addEventListener("vel:frame", (ev) => {{
    const t = ev.detail.timeMs;
    const exitStart = Math.max(TOTAL_MS - 480, TOTAL_MS * 0.78);
    const exitDur = Math.max(240, TOTAL_MS - exitStart);

    const enterCard = easeOutCubic(t / 420);
    const exitCard = t > exitStart ? easeInCubic((t - exitStart) / exitDur) : 0;
    const cardVis = enterCard * (1 - exitCard);

    card.style.opacity = cardVis.toFixed(4);
    card.style.transform = "translateY(" + (((1 - enterCard) * 26 + exitCard * 18).toFixed(2)) + "px)";

    const barScale = easeOutCubic((t - 80) / 360) * (1 - exitCard);
    bar.style.transform = "scaleY(" + barScale.toFixed(4) + ")";

    const kEnter = easeOutCubic((t - 140) / 320);
    kicker.style.opacity = (kEnter * (1 - exitCard)).toFixed(4);
    kicker.style.transform = "translateY(" + (((1 - kEnter) * 10).toFixed(2)) + "px)";

    const hEnter = easeOutCubic((t - 200) / 360);
    headline.style.opacity = (hEnter * (1 - exitCard)).toFixed(4);
    headline.style.transform = "translateY(" + (((1 - hEnter) * 14).toFixed(2)) + "px)";

    const sEnter = easeOutCubic((t - 280) / 360);
    subhead.style.opacity = (sEnter * (1 - exitCard)).toFixed(4);
    subhead.style.transform = "translateY(" + (((1 - sEnter) * 10).toFixed(2)) + "px)";
  }});
</script>
</body>
</html>
"""


def find_chromium_executable(explicit_path: Optional[str]) -> Optional[str]:
    if explicit_path:
        if Path(explicit_path).exists():
            return explicit_path
        raise FileNotFoundError(f"Browser executable not found: {explicit_path}")
    for candidate in (
        "/usr/bin/google-chrome",
        "/usr/bin/google-chrome-stable",
        "/usr/bin/chromium",
        "/usr/bin/chromium-browser",
    ):
        if Path(candidate).exists():
            return candidate
    return None


def launch_browser(playwright_obj, chrome_path: Optional[str]):
    launch_args = [
        "--disable-gpu-sandbox",
        "--no-sandbox",
        "--disable-dev-shm-usage",
        "--font-render-hinting=none",
    ]
    if chrome_path:
        return playwright_obj.chromium.launch(
            headless=True,
            executable_path=chrome_path,
            args=launch_args,
        )
    try:
        return playwright_obj.chromium.launch(headless=True, args=launch_args)
    except Exception:
        fallback = find_chromium_executable(None)
        if not fallback:
            raise
        return playwright_obj.chromium.launch(
            headless=True,
            executable_path=fallback,
            args=launch_args,
        )


def encode_frames(
    frames_dir: Path,
    out_path: Path,
    fps: float,
    transparent: bool,
) -> Tuple[int, str, str]:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    suffix = out_path.suffix.lower()
    pattern = str(frames_dir / "frame_%06d.png")

    if suffix == ".mov":
        if transparent:
            cmd = [
                "ffmpeg", "-y",
                "-framerate", f"{fps:g}",
                "-i", pattern,
                "-c:v", "prores_ks",
                "-profile:v", "4",
                "-pix_fmt", "yuva444p10le",
                "-alpha_bits", "16",
                "-vendor", "apl0",
                str(out_path),
            ]
        else:
            cmd = [
                "ffmpeg", "-y",
                "-framerate", f"{fps:g}",
                "-i", pattern,
                "-c:v", "prores_ks",
                "-profile:v", "3",
                "-pix_fmt", "yuv422p10le",
                "-vendor", "apl0",
                str(out_path),
            ]
    else:
        cmd = [
            "ffmpeg", "-y",
            "-framerate", f"{fps:g}",
            "-i", pattern,
            "-c:v", "libx264",
            "-preset", "medium",
            "-crf", "16",
            "-pix_fmt", "yuv420p",
            "-movflags", "+faststart",
            str(out_path),
        ]

    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    return proc.returncode, proc.stdout, proc.stderr


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Deterministic virtual-clock HTML/CSS/SVG/JS motion graphics renderer with ProRes 4444 alpha support."
    )
    src_group = parser.add_mutually_exclusive_group(required=True)
    src_group.add_argument("--html", help="Path to local HTML file to render")
    src_group.add_argument(
        "--demo",
        action="store_true",
        help="Render built-in editorial dark-glass lower-third demo card",
    )
    parser.add_argument("--out", required=True, help="Output path (.mov for ProRes 4444 alpha, .mp4 for H.264)")
    parser.add_argument("--width", type=int, default=1920, help="Frame width in pixels (default: 1920)")
    parser.add_argument("--height", type=int, default=1080, help="Frame height in pixels (default: 1080)")
    parser.add_argument("--fps", type=float, default=24.0, help="Frames per second (default: 24)")
    parser.add_argument("--duration", type=float, default=3.0, help="Duration in seconds (default: 3.0)")
    trans_group = parser.add_mutually_exclusive_group()
    trans_group.add_argument("--transparent", dest="transparent", action="store_true", default=None, help="Force transparent background capture (default: auto-true for .mov)")
    trans_group.add_argument("--opaque", dest="transparent", action="store_false", help="Force opaque background capture")
    parser.add_argument("--keep-frames", help="Optional directory path to save rendered PNG frames")
    parser.add_argument("--chrome-path", help="Optional explicit path to Chromium or Google Chrome binary")
    args = parser.parse_args()

    if shutil.which("ffmpeg") is None:
        print("ERROR: ffmpeg must be installed on PATH.", file=sys.stderr)
        return 1

    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("ERROR: playwright Python package is required. Install with: pip install playwright", file=sys.stderr)
        return 1

    out_path = Path(args.out).resolve()
    transparent = args.transparent if args.transparent is not None else (out_path.suffix.lower() == ".mov")
    total_frames = max(1, int(round(args.duration * args.fps)))

    tmp_root = Path(tempfile.mkdtemp(prefix="vel_motion_"))
    frames_dir = Path(args.keep_frames).resolve() if args.keep_frames else (tmp_root / "frames")
    frames_dir.mkdir(parents=True, exist_ok=True)

    try:
        if args.demo:
            html_path = tmp_root / "demo_lower_third.html"
            html_path.write_text(build_demo_html(args.duration, args.width, args.height), encoding="utf-8")
        else:
            html_path = Path(args.html).resolve()
            if not html_path.exists():
                print(f"ERROR: HTML file not found: {html_path}", file=sys.stderr)
                return 1

        file_url = html_path.as_uri()
        with sync_playwright() as p:
            browser = launch_browser(p, args.chrome_path)
            try:
                context = browser.new_context(
                    viewport={"width": args.width, "height": args.height},
                    device_scale_factor=1,
                )
                context.add_init_script(VIRTUAL_CLOCK_INIT_JS)
                page = context.new_page()
                page.goto(file_url, wait_until="load")
                page.evaluate("() => document.fonts ? document.fonts.ready : Promise.resolve()")

                for idx in range(total_frames):
                    page.evaluate(
                        "([f, total, fps]) => window.__VEL_STEP_FRAME__(f, total, fps)",
                        [idx, total_frames, float(args.fps)],
                    )
                    frame_file = frames_dir / f"frame_{idx:06d}.png"
                    page.screenshot(path=str(frame_file), omit_background=transparent)
            finally:
                browser.close()

        rc, _out, err = encode_frames(frames_dir, out_path, args.fps, transparent)
        if rc != 0:
            print(f"ERROR: ffmpeg encoding failed:\n{err}", file=sys.stderr)
            return 1

        codec_label = "ProRes 4444 (yuva444p10le)" if (out_path.suffix.lower() == ".mov" and transparent) else (
            "ProRes 422 HQ" if out_path.suffix.lower() == ".mov" else "H.264 (yuv420p)"
        )
        print(
            f"OK: {out_path.name} | {args.width}x{args.height} @ {args.fps:g} fps | "
            f"{total_frames} frames ({args.duration:.2f}s) | {codec_label}"
        )
        if args.keep_frames:
            print(f"Frames kept in: {frames_dir}")
        return 0
    finally:
        shutil.rmtree(tmp_root, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
