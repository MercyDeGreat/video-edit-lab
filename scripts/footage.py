"""Local evidence for the rough cut. No network calls or media writes."""

import csv
import math
import re
import subprocess
from collections import Counter

import cv2
import numpy as np

if __package__:
    from . import cut_review, editorial
else:
    import cut_review, editorial


def landmarks(frame, models):
    """Describe visible geometry only. No claims about emotion or identity."""
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    pose, mesh = models
    cues = []
    result = pose.process(rgb)
    if result.pose_landmarks:
        joints = result.pose_landmarks.landmark
        for arm, shoulder in ((15, 11), (16, 12)):
            hand, base = joints[arm], joints[shoulder]
            if min(hand.visibility, base.visibility) > 0.65 and hand.y < base.y - 0.06:
                cues.append("hand above shoulder")
                break
        if min(joints[i].visibility for i in (11, 12, 23, 24)) > 0.6:
            if joints[11].y + joints[12].y > joints[23].y + joints[24].y:
                cues.append("shoulders below hips")
    result = mesh.process(rgb)
    for face in result.multi_face_landmarks or []:
        cues.append("face in frame")
        pts = face.landmark
        if abs(pts[13].y - pts[14].y) > 0.07 * abs(pts[10].y - pts[152].y):
            cues.append("mouth open")
        if (pts[61].y + pts[291].y) / 2 < pts[13].y - 0.02 * abs(pts[10].y - pts[152].y):
            cues.append("raised mouth corners")
    return sorted(set(cues))


def scan(path, start, duration, models=None):
    """Sample across the selected range, capping work on long takes."""
    cap = cv2.VideoCapture(str(path))
    cues, previous, last = [], None, None
    peak, moment = -1, start
    try:
        for offset in np.linspace(0, duration * 0.96, max(2, min(60, math.ceil(duration * 3)))):
            t = start + float(offset)
            cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000)
            ok, image = cap.read()
            if not ok:
                continue
            image = cut_review._thumbnail(image)
            gray = cv2.cvtColor(cv2.resize(image, (128, 72)), cv2.COLOR_BGR2GRAY)
            change = 0 if previous is None else float(cv2.absdiff(previous, gray).mean())
            event = landmarks(image, models) if models else []
            faces = cut_review._faces(image) if models is None else []
            if faces:
                event.append("face in frame")
            if previous is not None and change > 35:
                event.append("large frame change")
            if event and event != last:
                cues.append({"at": round(t, 3), "text": ", ".join(event)})
            last = event
            if previous is None or change > peak:
                peak, moment = change, t
            previous = gray
    finally:
        cap.release()
    if previous is None:
        raise ValueError(f"Could not sample {path} at {start:.3f}s")
    return {"cues": cues, "peak": round(moment, 3), "change": round(peak, 2)}


def words(text):
    stop = set(
        "this that with from when then into about there what your their shot show clip keep some have near only real where were which other after before footage video".split()
    )
    return {
        word
        for word in re.findall(r"[^\W_]+", text.casefold())
        if len(word) > 2 and word not in stop and not word.isnumeric()
    }


def suggest(text, assets, taste):
    """Only suggest an insert for a concrete word overlap. Learning can reorder matches."""
    query = words(text)
    suggestions = []
    for item in assets:
        shared = sorted(query & words(item["tags"]))
        if not shared:
            continue
        score = len(shared) + 0.25 * sum(taste.get(w, 0) for w in shared)
        suggestions.append({"clip": item["clip"], "match": shared, "score": round(score, 3)})
    return sorted(suggestions, key=lambda item: (-item["score"], item["clip"]))[:4]


def read_taste(profile):
    if profile is None:
        return {}, {}
    if (
        not isinstance(profile, dict)
        or profile.get("version") != 1
        or not isinstance(profile.get("approved"), list)
    ):
        raise ValueError("Select a saved Studio preference profile.")
    roles, votes, totals = {}, Counter(), Counter()
    for record in profile["approved"]:
        if not isinstance(record, dict) or not all(
            isinstance(record.get(k), list) for k in ("offered", "chosen")
        ):
            raise ValueError("Expected a Studio approval record.")
        if record["role"] not in editorial.ROLES:
            raise ValueError("Unknown role in Studio preferences")
        roles.setdefault(record["role"], []).append(editorial.number(record["seconds"], 0.01))
        for tag in record["offered"]:
            if not isinstance(tag, str):
                raise ValueError("Invalid preference tag")
            totals[tag] += 1
            votes[tag] += 1 if tag in record["chosen"] else -1
    return (
        {role: float(np.median(values)) for role, values in roles.items()},
        {tag: votes[tag] / (total + 1) for tag, total in totals.items()},
    )


def retention(path, shots):
    """Map measured percentage-point changes to their original timeline."""
    if not path:
        return []
    result = []
    prev = None
    end = shots[-1]["timeline_in_s"] + shots[-1]["duration_s"]
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            t = editorial.number(float(row["seconds"]), 0, end + 0.001)
            pct = editorial.number(float(row["retention_percent"]), 0)
            if prev:
                if t <= prev[0]:
                    raise ValueError("Retention samples must be chronological.")
                if abs(pct - prev[1]) >= 5:
                    involved = [
                        i + 1
                        for i, s in enumerate(shots)
                        if s["timeline_in_s"] < t and s["timeline_in_s"] + s["duration_s"] > prev[0]
                    ]
                    result.append(
                        {"start": prev[0], "end": t, "points": round(pct - prev[1], 2), "shots": involved}
                    )
            prev = (t, pct)
    if prev is None:
        raise ValueError("Provide a CSV with seconds,retention_percent and sample rows.")
    return result


def audio(path):
    raw = subprocess.check_output(
        [
            "ffmpeg",
            "-nostdin",
            "-v",
            "error",
            "-i",
            str(path),
            "-vn",
            "-ac",
            "1",
            "-ar",
            "16000",
            "-f",
            "f32le",
            "-",
        ]
    )
    return np.frombuffer(raw, dtype="<f4")


def transcribe(path, model, diarizer=None, split=False):
    """Time speech locally and associate the dominant overlapping anonymous turn."""
    samples = audio(path)
    segments, _ = model.transcribe(samples, word_timestamps=True, vad_filter=True, beam_size=3)
    rows = [
        dict(
            start=round(s.start, 3),
            end=round(s.end, 3),
            text=s.text.strip(),
            words=[
                dict(word=w.word.strip(), start=round(w.start, 3), end=round(w.end, 3)) for w in s.words or []
            ],
        )
        for s in segments
        if s.text.strip()
    ]
    if split:
        turns = split_channel_turns(path)
    elif diarizer is not None:
        import torch

        result = diarizer({"waveform": torch.from_numpy(samples.copy())[None, :], "sample_rate": 16000})
        annotation = getattr(result, "speaker_diarization", result)
        turns = [
            (interval.start, interval.end, str(label))
            for interval, _, label in annotation.itertracks(yield_label=True)
        ]
    if split or diarizer is not None:
        for row in rows:
            row["speaker"] = speaker(row, turns)
            for word in row["words"]:
                word["speaker"] = speaker(word, turns)
    return rows


def speaker(row, turns):
    scores = Counter()
    for start, end, label in turns:
        overlap = min(row["end"], end) - max(row["start"], start)
        if overlap > 0:
            scores[label] += overlap
    if scores:
        label, duration = scores.most_common(1)[0]
        if duration > sum(scores.values()) * 0.6 and duration > (row["end"] - row["start"]) * 0.5:
            return label
    return "UNKNOWN"


def timecode(t):
    ms = round(t * 1000)
    return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"


def write_srt(path, rows):
    cues = []
    for row in rows:
        if row["start"] < (cues[-1]["end"] if cues else 0) or row["end"] <= row["start"]:
            raise ValueError("Check overlapping or empty speech timestamps before generating captions.")
        cues.append(row)
    path.write_text(
        "\n\n".join(
            f"{i}\n{timecode(r['start'])} --> {timecode(r['end'])}\n{r['text']}"
            for i, r in enumerate(cues, 1)
        )
        + "\n",
        encoding="utf-8",
    )


def split_channel_turns(path):
    """Use only for a two-person recording with one isolated microphone per channel."""
    probe = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-select_streams",
            "a:0",
            "-show_entries",
            "stream=channels",
            "-of",
            "csv=p=0",
            str(path),
        ],
        text=True,
    ).strip()
    if probe != "2":
        raise ValueError("--split-speakers requires two isolated audio channels")
    raw = subprocess.check_output(
        [
            "ffmpeg",
            "-nostdin",
            "-v",
            "error",
            "-i",
            str(path),
            "-map",
            "0:a:0",
            "-ar",
            "16000",
            "-f",
            "f32le",
            "-",
        ]
    )
    return channel_turns(np.frombuffer(raw, dtype="<f4").reshape(-1, 2))


def channel_turns(samples):
    turns = []
    for i in range(0, len(samples), 1600):
        left, right = np.sqrt((samples[i : i + 1600] ** 2).mean(axis=0))
        if max(left, right) < 0.003 or max(left, right) < 3 * min(left, right):
            continue
        label = "LEFT" if left > right else "RIGHT"
        end = min(i + 1600, len(samples)) / 16000
        if turns and turns[-1][2] == label and turns[-1][1] == i / 16000:
            turns[-1] = (turns[-1][0], end, label)
        else:
            turns.append((i / 16000, end, label))
    return turns
