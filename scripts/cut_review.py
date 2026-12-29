"""Local framing decisions and frame-indexed checks of rendered shot boundaries."""

from __future__ import annotations

import json
import math
import subprocess
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np


def _strip(path, images):
    path.parent.mkdir(parents=True, exist_ok=True)
    if not cv2.imwrite(str(path), np.hstack(images)):
        raise OSError(f"Could not write {path}")


def _thumbnail(frame, size=480):
    h, w = frame.shape[:2]
    scale = min(1, size / max(w, h))
    return cv2.resize(
        frame, (max(1, round(w * scale)), max(1, round(h * scale))), interpolation=cv2.INTER_AREA
    )


@lru_cache(maxsize=1)
def _face_detector():
    # OpenCV 5 wheels omit the cascade and its runtime. No network or model download.
    if not hasattr(cv2, "CascadeClassifier") or not hasattr(cv2, "data"):
        return None
    model = Path(cv2.data.haarcascades) / "haarcascade_frontalface_default.xml"
    if not model.is_file():
        return None
    detector = cv2.CascadeClassifier(str(model))
    return None if detector.empty() else detector


def _samples(shot):
    cap = cv2.VideoCapture(shot["media_path"])
    images = []
    try:
        for position in (0.1, 0.5, 0.9):
            seconds = shot["source_in_s"] + position * shot["duration_s"]
            cap.set(cv2.CAP_PROP_POS_MSEC, 1000 * seconds)
            ok, frame = cap.read()
            if ok:
                images.append(_thumbnail(frame))
    finally:
        cap.release()
    return images


def _faces(image):
    model = _face_detector()
    if model is None:
        return []
    boxes = []
    h, w = image.shape[:2]
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    for x, y, bw, bh in model.detectMultiScale(gray, 1.1, 5, minSize=(24, 24)):
        boxes.append((float(x / w), float(y / h), float(bw / w), float(bh / h)))
    return boxes


def focus_box(value):
    if (
        not isinstance(value, list)
        or len(value) != 4
        or any(type(n) not in (int, float) or not math.isfinite(n) or not 0 <= n <= 1 for n in value)
    ):
        raise ValueError("focus needs four finite fractions [left, top, width, height].")
    x, y, w, h = value
    if not w or not h or x + w > 1 or y + h > 1:
        raise ValueError("focus must describe a positive area inside the source.")
    return value


def frame_subjects(source_aspect, target_aspect, boxes):
    """Return one stable crop for the whole shot, or preserve the full image."""
    axis = 0 if source_aspect > target_aspect else 1
    span = min(source_aspect / target_aspect, target_aspect / source_aspect)
    if span >= 0.999 or not boxes:
        return {"mode": "center", "reason": "No framing adjustment required."}
    left = max(0, min(b[axis] for b in boxes) - 0.02)
    right = min(1, max(b[axis] + b[axis + 2] for b in boxes) + 0.02)
    if right - left > span:
        return {"mode": "fit", "reason": "The subject would cross the crop edge."}
    offset = min(1, max(0, ((left + right - span) / 2) / (1 - span)))
    return {
        "mode": "crop",
        "x": round(offset, 6) if axis == 0 else 0.5,
        "y": round(offset, 6) if axis == 1 else 0.5,
        "reason": "Keep the subject inside one stable crop.",
    }


def follow_face(src, target, detections, duration):
    boxes = [box for sample in detections for box in sample]
    layout = frame_subjects(src, target, boxes)
    # Move only when one steady crop cannot cover a short, continuous movement.
    if (
        layout["mode"] == "fit"
        and 0.75 <= duration <= 6
        and len(detections) == 3
        and all(len(sample) == 1 for sample in detections)
    ):
        crops = [frame_subjects(src, target, [box]) for box in boxes]
        axis = "x" if src > target else "y"
        if all(c["mode"] == "crop" for c in crops):
            offsets = [c[axis] for c in crops]
            if max(abs(a - b) for a, b in zip(offsets, offsets[1:])) <= min(0.24, duration * 0.16):
                layout = {
                    "mode": "follow",
                    "axis": axis,
                    "offsets": offsets,
                    "reason": "Follow one moving face across the three source samples.",
                }
    layout["face_detections"] = len(boxes)
    if not boxes:
        layout["reason"] = "No frontal face detected. Check the crop or mark a focus region."
    return layout


def plan_framing(shot, clip, target, mode, preview=None):
    """Review the chosen source range, never the unrelated start of its file."""
    explicit = "focus" in shot
    focus = focus_box(shot["focus"]) if explicit else None
    if explicit and mode != "auto":
        raise ValueError("Use --framing auto for a story with focus regions.")
    src = clip["width"] / clip["height"]
    changed = abs(src / target - 1) > 0.001
    need_faces = changed and mode == "auto" and not focus and shot["role"] != "proof"
    images = _samples(shot) if preview or need_faces else []
    if preview and images:
        _strip(preview, images)
        shot["preview"] = str(preview.relative_to(preview.parent.parent))
    if mode != "auto":
        layout = {"mode": mode, "reason": "Framing selected by the editor."}
    elif not changed:
        layout = {"mode": "center", "reason": "Source matches the output aspect."}
    elif focus:
        layout = frame_subjects(src, target, [focus])
    elif shot["role"] == "proof":
        layout = {"mode": "fit", "reason": "Keep the entire comparison or demonstration visible."}
    elif len(images) != 3 or _face_detector() is None:
        layout = {"mode": "fit", "reason": "Face check unavailable or incomplete. Keep the full frame."}
    else:
        layout = follow_face(src, target, [_faces(image) for image in images], shot["duration_s"])
    shot["framing"] = layout


def scale_filter(shot, width, height):
    layout = shot.get("framing", {})
    if layout.get("mode") == "fit":
        return (
            f"scale={width}:{height}:force_original_aspect_ratio=decrease:force_divisible_by=2,"
            f"pad={width}:{height}:(ow-iw)/2:(oh-ih)/2"
        )
    x, y = layout.get("x", 0.5), layout.get("y", 0.5)
    if layout.get("mode") == "follow":
        a, b, c = layout["offsets"]
        duration = shot["duration_s"]
        # The source samples are at 10%, 50% and 90%. Clamp beyond the outer ones.
        path = f"({a}+({b}-{a})*clip((t/{duration}-0.1)/0.4,0,1)+({c}-{b})*clip((t/{duration}-0.5)/0.4,0,1))"
        x, y = (path, y) if layout["axis"] == "x" else (x, path)
    return (
        f"scale={width}:{height}:force_original_aspect_ratio=increase,"
        f"crop={width}:{height}:'(iw-ow)*{x}':'(ih-oh)*{y}'"
    )


def continuous(left, right):
    return (
        left["media_path"] == right["media_path"]
        and abs(left["source_in_s"] + left["duration_s"] - right["source_in_s"]) < 0.00001
    )


def soften_edges(shots, i):
    """Five ms at discontinuous source joins. No overlap, time shift or fade in a continuous take."""
    shot = shots[i]
    length = round(shot["duration_s"] * 48000)
    fade = min(240, length // 4)
    filters = ""
    if fade and i and not continuous(shots[i - 1], shot):
        filters += f",afade=t=in:ss=0:ns={fade}"
    if fade and i + 1 < len(shots) and not continuous(shot, shots[i + 1]):
        filters += f",afade=t=out:ss={length - fade}:ns={fade}"
    return filters


def _audio_peaks(master, joins):
    """Compare the largest stereo sample step at each join to its 30 ms surroundings."""
    cmd = [
        "ffmpeg",
        "-nostdin",
        "-v",
        "error",
        "-i",
        str(master),
        "-map",
        "0:a:0",
        "-ac",
        "2",
        "-ar",
        "48000",
        "-f",
        "f32le",
        "-",
    ]
    # Keep a rolling window, including when two cuts are closer than 60 ms.
    left = 0
    samples = np.empty((0, 2), dtype=np.float32)
    with subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL) as audio:
        try:
            for row in joins:
                center = round(row["time_s"] * 48000)
                while left + len(samples) < center + 1440:
                    buf = audio.stdout.read(65536)
                    if not buf:
                        break
                    samples = np.vstack((samples, np.frombuffer(buf, "<f4").reshape(-1, 2)))
                    if len(samples) > 16384:
                        left += len(samples) - 16384
                        samples = samples[-16384:]
                pos = center - left
                if pos < 3 or pos + 2 >= len(samples):
                    row["flags"].append("Audio unavailable at the join.")
                    continue
                radius = min(1440, pos, len(samples) - pos)
                delta = np.abs(np.diff(samples[pos - radius : pos + radius], axis=0))
                window = min(96, radius - 1)
                peak = float(delta[radius - 1 - window : radius + window].max())
                row["audio_step"] = round(peak, 5)
                if peak > 0.12 and peak > 8 * float(np.percentile(delta, 95)):
                    row["flags"].append("Isolated audio transient. Listen for a click.")
        finally:
            audio.stdout.close()
            if audio.poll() is None:
                audio.terminate()


def inspect_joins(master, shots, fps, out):
    """Decode the final master, comparing the actual frames and audio around every cut."""
    out = Path(out)
    joins = []
    frame = 0
    for i, shot in enumerate(shots[:-1], 1):
        frame += round(shot["duration_s"] * fps)
        joins.append({"shots": [i, i + 1], "frame": frame, "time_s": round(frame / fps, 6), "flags": []})
    if joins:
        _audio_peaks(master, joins)
        total = frame + round(shots[-1]["duration_s"] * fps)
        cap = cv2.VideoCapture(str(master))
        recent = {}
        cursor = -1
        try:
            for row in joins:
                pivot = row["frame"]
                wanted = range(max(0, pivot - 2), min(total, pivot + 2))
                recent = {n: image for n, image in recent.items() if n in wanted}
                while cursor < wanted.stop - 1:
                    cursor += 1
                    if not cap.grab():
                        break
                    if cursor in wanted:
                        ok, image = cap.retrieve()
                        if ok:
                            recent[cursor] = _thumbnail(image, 360)
                if len(recent) != len(wanted):
                    row["flags"].append("Missing pictures at the join. Review the master manually.")
                    continue
                images = [recent[n] for n in wanted]
                path = out / "cut_review" / f"join_{pivot:08d}.jpg"
                _strip(path, images)
                row["preview"] = str(path.relative_to(out))
                row["frames"] = list(wanted)
                luma = [float(cv2.cvtColor(image, cv2.COLOR_BGR2GRAY).mean()) for image in images]
                row["luma"] = [round(v, 1) for v in luma]
                for n in range(1, len(luma) - 1):
                    a, b, c = luma[n - 1 : n + 2]
                    if (b < 9 and min(a, c) > 42) or (b > 246 and max(a, c) < 210):
                        row["flags"].append(f"Possible single-frame flash at frame {wanted[n]}.")
        finally:
            cap.release()
    report = {"fps": fps, "joins": joins, "flagged": sum(bool(row["flags"]) for row in joins)}
    (out / "cut_review.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return report


def title_space(samples, vertical=False, captions=False):
    """Use one stable position for the complete title, including shots across a cut."""
    if not samples:
        raise ValueError("Cannot sample the title interval.")
    candidates = []
    for top in (False, True):
        if captions and not top:
            continue
        for right in (False, True):
            if vertical and right:
                continue
            x = 0.53 if right else 0.06
            y = 0.12 if top else (0.68 if vertical else 0.75)
            w, h = (0.79, 0.15) if vertical else (0.41, 0.17)
            levels, costs = [], []
            previous = None
            for image, faces in samples:
                rows, cols = image.shape[:2]
                region = image[int(y * rows) : int((y + h) * rows), int(x * cols) : int((x + w) * cols)]
                gray = cv2.cvtColor(region, cv2.COLOR_BGR2GRAY)
                levels.append(float(gray.mean()))
                face = any(a < x + w and a + c > x and b < y + h and b + d > y for a, b, c, d in faces)
                motion = 0 if previous is None else cv2.absdiff(gray, previous).mean()
                costs.append(
                    500 * face
                    + float(gray.std())
                    + float(motion) * 0.6
                    + cv2.Canny(gray, 60, 140).mean() * 0.4
                )
                previous = gray
            score = max(costs) * 0.6 + np.mean(costs) * 0.4 + np.std(levels) * 0.4
            candidates.append(
                (
                    score,
                    dict(
                        position=("top" if top else "bottom") + ("-right" if right else "-left"),
                        dark_ink=bool(np.median(levels) > 150),
                        backing=bool((min(levels) < 155 and max(levels) > 100) or max(costs) > 60),
                        samples=len(samples),
                        face_risk=bool(max(costs) >= 500),
                    ),
                )
            )
    return min(candidates, key=lambda item: item[0])[1]


def plan_title(shots, start, duration, vertical, captions):
    size = (216, 384) if vertical else (384, 216)
    samples = []
    for shot in shots:
        left = max(0, start - shot["timeline_in_s"])
        right = min(shot["duration_s"], start + duration - shot["timeline_in_s"])
        if right <= left:
            continue
        cmd = [
            "ffmpeg",
            "-v",
            "error",
            "-ss",
            str(shot["source_in_s"]),
            "-i",
            str(shot["media_path"]),
            "-an",
            "-vf",
            scale_filter(shot, *size) + f",trim=start={left}:end={right},setpts=PTS-STARTPTS,fps=4:round=up",
            "-frames:v",
            str(math.ceil(4 * (right - left))),
            "-pix_fmt",
            "bgr24",
            "-f",
            "rawvideo",
            "-",
        ]
        raw = subprocess.check_output(cmd)
        for frame in np.frombuffer(raw, np.uint8).reshape((-1, size[1], size[0], 3)):
            samples.append((frame, _faces(frame)))
    return title_space(samples, vertical, captions)


def repeated_views(shots, folder):
    """Compare start, middle and end previews even when the file names differ."""
    seen = []
    warnings = []
    for index, shot in enumerate(shots, 1):
        if not shot.get("preview"):
            continue
        strip = cv2.imread(str(folder / shot["preview"]), cv2.IMREAD_GRAYSCALE)
        if strip is None:
            continue
        thumb = cv2.resize(strip, (72, 16), interpolation=cv2.INTER_AREA)
        for other, earlier in seen:
            delta = cv2.absdiff(thumb, earlier).reshape(16, 3, 24).mean(axis=(0, 2))
            if np.count_nonzero(delta < 8) >= 2:
                warnings.append(
                    f"Shots {other} and {index} look alike. Keep both for a comparison or callback, otherwise check for reused footage."
                )
                break
        seen.append((index, thumb))
    return warnings
