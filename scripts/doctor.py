#!/usr/bin/env python3
"""
Video Edit Lab: Preflight Setup Checker (doctor.py)

Checks in about one second that everything the Video Edit Lab tools need is
installed: Python version, ffmpeg, ffprobe, the core Python packages, and
optional extras (OpenTimelineIO, Whisper, Node.js, Chrome for HTML/3D motion).

  python3 scripts/doctor.py          # readable status table
  python3 scripts/doctor.py --json   # machine-readable report

Exit code 0 when every required item is present, 1 when a required item is missing.
Uses only the Python standard library, so it runs even on a fresh machine.

Author: Video Edit Lab (@MercyDeGreat)
"""

from __future__ import annotations

import argparse
import importlib
import importlib.util
import json
import platform
import shutil
import subprocess
import sys
from typing import Any, Dict, List, Optional

MIN_PYTHON = (3, 10)


def _binary_version(path: str, flag: str = "-version") -> str:
    try:
        out = subprocess.run([path, flag], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=10)
        first = (out.stdout or "").strip().splitlines()
        return first[0][:70] if first else ""
    except Exception:
        return ""


def check_python() -> Dict[str, Any]:
    v = sys.version_info
    ok = (v.major, v.minor) >= MIN_PYTHON
    return {
        "name": "Python >= 3.10",
        "kind": "required",
        "ok": ok,
        "detail": f"{platform.python_version()} ({sys.executable})",
        "hint": "" if ok else "Install Python 3.10 or newer from https://www.python.org/downloads/",
    }


def check_binary(name: str, required: bool, hint: str, candidates: Optional[List[str]] = None, flag: str = "-version") -> Dict[str, Any]:
    found = None
    for cand in candidates or [name]:
        found = shutil.which(cand)
        if found:
            break
    return {
        "name": name,
        "kind": "required" if required else "optional",
        "ok": bool(found),
        "detail": f"{found} | {_binary_version(found, flag)}".strip(" |") if found else "not found on PATH",
        "hint": "" if found else hint,
    }


def check_module(label: str, modules: List[str], required: bool, hint: str) -> Dict[str, Any]:
    """OK if any of the listed import names can be imported."""
    found_name = None
    version = ""
    for mod in modules:
        try:
            if importlib.util.find_spec(mod) is None:
                continue
            m = importlib.import_module(mod)
            found_name = mod
            version = str(getattr(m, "__version__", "") or "")
            break
        except Exception:
            continue
    return {
        "name": label,
        "kind": "required" if required else "optional",
        "ok": bool(found_name),
        "detail": (f"import {found_name}" + (f" {version}" if version else "")) if found_name else "not installed",
        "hint": "" if found_name else hint,
    }


def check_framing() -> Dict[str, Any]:
    try:
        if __package__:
            from .cut_review import _face_detector
        else:
            from cut_review import _face_detector
        available = _face_detector() is not None
    except (ImportError, OSError, AttributeError):
        available = False
    return {
        "name": "frontal face detection", "kind": "optional", "ok": available,
        "detail": "Local classifier loaded" if available else "Face-aware crops will fall back to fit.",
        "hint": "" if available else 'pip install "opencv-python-headless>=4.8,<5"',
    }


def run_checks() -> List[Dict[str, Any]]:
    pip_all = "pip install -r scripts/requirements.txt"
    return [
        check_python(),
        check_binary("ffmpeg", True, "Install ffmpeg: macOS 'brew install ffmpeg', Ubuntu 'sudo apt install ffmpeg', Windows 'winget install ffmpeg'"),
        check_binary("ffprobe", True, "ffprobe ships with ffmpeg: install ffmpeg (macOS 'brew install ffmpeg', Ubuntu 'sudo apt install ffmpeg')"),
        check_module("numpy", ["numpy"], True, f"pip install numpy  (or: {pip_all})"),
        check_module("opencv (cv2)", ["cv2"], True, pip_all),
        check_framing(),
        check_module("scipy", ["scipy"], True, f"pip install scipy  (or: {pip_all})"),
        check_module("Pillow (PIL)", ["PIL"], True, f"pip install Pillow  (or: {pip_all})"),
        check_module("librosa", ["librosa"], False, "pip install librosa  (beat and onset detection in analyze_reference.py)"),
        check_module("scenedetect", ["scenedetect"], False, "pip install scenedetect  (shot detection in analyze_reference.py)"),
        check_module("opentimelineio", ["opentimelineio"], False, "pip install opentimelineio  (optional: export_otio.py writes .otio natively without it)"),
        check_module("whisper", ["faster_whisper", "whisper"], False, "pip install faster-whisper  (speech listen-back QA in mix_listen_qa.py)"),
        check_module("playwright", ["playwright"], False, "pip install playwright && playwright install chromium  (HTML motion rendering)"),
        check_binary("node", False, "Optional: install Node.js from https://nodejs.org for HTML/JS motion tooling", flag="--version"),
        check_binary(
            "google-chrome",
            False,
            "Optional: install Google Chrome or Chromium for HTML/3D motion rendering (render_motion_alpha.py)",
            candidates=["google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome"],
            flag="--version",
        ),
    ]


def status_label(c: Dict[str, Any]) -> str:
    if c["ok"]:
        return "OK"
    return "MISSING (required)" if c["kind"] == "required" else "OPTIONAL (missing)"


def main() -> int:
    parser = argparse.ArgumentParser(description="Video Edit Lab preflight setup checker")
    parser.add_argument("--json", action="store_true", help="Print a machine-readable JSON report")
    args = parser.parse_args()

    checks = run_checks()
    missing_required = [c for c in checks if c["kind"] == "required" and not c["ok"]]
    missing_optional = [c for c in checks if c["kind"] == "optional" and not c["ok"]]
    ready = not missing_required

    if args.json:
        print(json.dumps({
            "ready": ready,
            "missing_required": [c["name"] for c in missing_required],
            "missing_optional": [c["name"] for c in missing_optional],
            "checks": [dict(c, status=status_label(c)) for c in checks],
        }, indent=2))
        return 0 if ready else 1

    name_w = max(len(c["name"]) for c in checks)
    stat_w = max(len(status_label(c)) for c in checks)
    print("Video Edit Lab doctor: preflight setup check")
    print("-" * (name_w + stat_w + 40))
    for c in checks:
        line = f"{c['name']:<{name_w}}  {status_label(c):<{stat_w}}  {c['detail']}"
        print(line.rstrip())
        if c["hint"]:
            print(f"{'':<{name_w}}  {'':<{stat_w}}  fix: {c['hint']}")
    print("-" * (name_w + stat_w + 40))
    if ready:
        extra = f" ({len(missing_optional)} optional item(s) missing, core tools still work)" if missing_optional else ""
        print(f"READY: all required components are installed{extra}.")
    else:
        print(f"NOT READY: {len(missing_required)} required item(s) missing: " + ", ".join(c["name"] for c in missing_required))
    return 0 if ready else 1


if __name__ == "__main__":
    sys.exit(main())
