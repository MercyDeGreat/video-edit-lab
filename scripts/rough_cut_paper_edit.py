#!/usr/bin/env python3
"""
Video Edit Lab: Transcript Rough-Cut & Paper Edit Builder (rough_cut_paper_edit.py)

Ingests either:
  1. A Whisper / WhisperX word-timestamp JSON (--transcript words.json), OR
  2. A raw video/audio file (--input clip.mp4) using FFmpeg silencedetect
     (no transcript is inferred in this mode).

Features:
  - Review repeated lines by default, with optional automatic cleanup and editor overrides
  - Configurable dead-air silence pruning with natural breath/J-cut padding
  - Outputs:
      * Human-reviewable Paper Edit Markdown (Hook / Core Beats / Pruned Retakes / Running Time)
      * Machine-readable cut-list JSON (directly compatible with export_otio.py)
      * Frame-accurate CMX 3600 .edl

Author: Video Edit Lab (@MercyDeGreat)
"""

from __future__ import annotations

import argparse
import difflib
import json
import math
import re
import shutil
import subprocess
import sys
import unicodedata
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

if __package__:
    from .editorial import frame_at, speech_groups
else:
    from editorial import frame_at, speech_groups


# An omitted speaker is unknown. Never assume two unknown speakers are the same.
UNKNOWN_SPEAKER = "unknown"
INTENT_ROLES = {"comparison": "proof", "emphasis": "dialogue", "reaction": "reaction", "punchline": "payoff"}
# These cues can veto a deletion, never trigger one. Use intent for other languages.
DEMONSTRATION = re.compile(
    r"\b(?:(?:how|what)\b.{0,48}\b(?:sounds?|looks?|hears?|sees?)|"
    r"(?:audio|voice|sound|mic(?:rophone)?|camera|recording)\s+(?:sample|comparison|test)|"
    r"listen to|compare|versus|before and after)\b", re.I
)


def speaker_id(value: Any) -> str:
    """Treat unassigned diarization labels as unknown, even when the text repeats."""
    label = "" if value is None else str(value).strip()
    if label.casefold() in {"", "?", "unknown", "unknown speaker", "speaker_unknown", "unassigned", "none", "n/a"}:
        return UNKNOWN_SPEAKER
    return label


def run_cmd(cmd: List[str]) -> Tuple[int, str, str]:
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    return proc.returncode, proc.stdout, proc.stderr


def probe_media(media_path: Path) -> Tuple[float, float, int, int]:
    cmd = [
        "ffprobe", "-v", "error", "-print_format", "json",
        "-show_format", "-show_streams", str(media_path),
    ]
    rc, out, err = run_cmd(cmd)
    if rc != 0:
        raise RuntimeError(f"ffprobe failed: {err.strip()}")
    data = json.loads(out)
    duration = float(data.get("format", {}).get("duration", 0.0) or 0.0)
    fps, width, height = 24.0, 1920, 1080
    for s in data.get("streams", []):
        if s.get("codec_type") == "video":
            if s.get("duration") not in (None, "N/A"):
                duration = float(s["duration"])
            width = int(s.get("width", 1920))
            height = int(s.get("height", 1080))
            rotation = next((item["rotation"] for item in s.get("side_data_list", []) if "rotation" in item),
                            s.get("tags", {}).get("rotate", 0))
            if round(float(rotation)) % 180 == 90:
                width, height = height, width
            frac = s.get("avg_frame_rate", "24/1")
            if "/" in frac:
                n, d = frac.split("/", 1)
                if float(d) > 0 and float(n) > 0:
                    fps = float(n) / float(d)
            break
    return duration, round(fps, 4), width, height


def detect_speech_via_silencedetect(
    media_path: Path,
    duration_s: float,
    noise_db: float = -32.0,
    min_silence_s: float = 0.35,
    pad_s: float = 0.08,
) -> List[Dict[str, Any]]:
    cmd = [
        "ffmpeg", "-nostdin", "-hide_banner", "-i", str(media_path), "-map", "0:a:0", "-vn",
        "-af", f"silencedetect=noise={noise_db}dB:d={min(min_silence_s, duration_s)}",
        "-f", "null", "-",
    ]
    rc, _, err = run_cmd(cmd)
    if rc:
        raise ValueError(f"Cannot analyze source audio. Supply an audio track or transcript. {err[-300:]}")
    silences: List[Tuple[float, float]] = []
    cur_start: Optional[float] = None
    for line in err.splitlines():
        m_start = re.search(r"silence_start:\s*([0-9]+(?:\.[0-9]+)?)", line)
        if m_start:
            cur_start = float(m_start.group(1))
        m_end = re.search(r"silence_end:\s*([0-9]+(?:\.[0-9]+)?)", line)
        if m_end:
            end_t = float(m_end.group(1))
            silences.append((cur_start if cur_start is not None else 0.0, end_t))
            cur_start = None
    if cur_start is not None:
        silences.append((cur_start, duration_s))

    # Invert silence intervals into active speech segments
    raw_speech: List[Tuple[float, float]] = []
    cursor = 0.0
    for s_start, s_end in sorted(silences):
        if s_start - cursor >= 0.15:
            raw_speech.append((cursor, s_start))
        cursor = max(cursor, s_end)
    if duration_s - cursor >= 0.15:
        raw_speech.append((cursor, duration_s))

    if not silences and not raw_speech and duration_s > 0:
        raw_speech = [(0.0, duration_s)]

    # Apply breath/J-cut padding and merge overlaps
    padded: List[Tuple[float, float]] = []
    for st, en in raw_speech:
        pst = max(0.0, st - pad_s)
        pen = min(duration_s, en + pad_s)
        if padded and pst <= padded[-1][1] + 0.05:
            padded[-1] = (padded[-1][0], max(padded[-1][1], pen))
        else:
            padded.append((pst, pen))

    segments: List[Dict[str, Any]] = []
    for i, (st, en) in enumerate(padded, start=1):
        segments.append({
            "id": i,
            "start_s": round(st, 3),
            "end_s": round(en, 3),
            "duration_s": round(en - st, 3),
            "speaker": "SPEAKER_00",
            "text": f"[Active speech beat {i:02d}, {st:.2f}s to {en:.2f}s]",
            "status": "KEEP",
            "reason": "speech_activity",
        })
    return segments


def load_transcript_segments(transcript_path: Path, max_gap_s: float = 0.65) -> List[Dict[str, Any]]:
    data = json.loads(transcript_path.read_text(encoding="utf-8"))
    raw_segments: List[Dict[str, Any]] = []

    if isinstance(data, dict) and isinstance(data.get("segments"), list):
        for idx, seg in enumerate(data["segments"], start=1):
            if not isinstance(seg, dict) or not isinstance(seg.get("text"), str):
                raise ValueError(f"Expected segment text at beat {idx}.")
            txt = seg["text"].strip()
            if not txt:
                continue
            intent = seg.get("intent")
            if intent is not None and (not isinstance(intent, str) or intent not in INTENT_ROLES):
                raise ValueError(f"Unknown intent at beat {idx}. Choose from {', '.join(INTENT_ROLES)}.")
            if "retake_of" in seg and (type(seg["retake_of"]) is not int or not raw_segments
                                       or seg["retake_of"] != raw_segments[-1]["id"]):
                raise ValueError(f"retake_of at beat {idx} must reference the preceding source beat.")
            raw_segments.append({
                "id": idx,
                "start_s": round(float(seg.get("start", 0.0)), 3),
                "end_s": round(float(seg.get("end", 0.0)), 3),
                "speaker": speaker_id(seg.get("speaker")),
                "text": txt,
                **({"intent": intent} if intent else {}),
                **({"retake_of": seg["retake_of"]} if "retake_of" in seg else {}),
            })
    elif isinstance(data, list):
        # Word-level list: group into phrase segments by pause gap or sentence punctuation
        buf: List[Dict[str, Any]] = []
        previous_start = -1.0
        for position, w in enumerate(data, 1):
            if not isinstance(w, dict) or not isinstance(w.get("word", w.get("text")), str):
                raise ValueError(f"Expected text at word {position}.")
            word_txt = w.get("word", w.get("text")).strip()
            if not word_txt:
                continue
            w_start = float(w.get("start", math.nan))
            w_end = float(w.get("end", math.nan))
            if not (math.isfinite(w_end) and 0 <= w_start < w_end and previous_start <= w_start):
                raise ValueError(f"Invalid or out-of-order timestamp at word {position}.")
            previous_start = w_start
            if buf and (
                (w_start - buf[-1]["end"]) > max_gap_s
                or buf[-1]["word"].endswith((".", "?", "!"))
                or speaker_id(w.get("speaker")) != buf[-1]["speaker"]
            ):
                raw_segments.append({
                    "id": len(raw_segments) + 1,
                    "start_s": round(buf[0]["start"], 3),
                    "end_s": round(max(item["end"] for item in buf), 3),
                    "speaker": buf[0]["speaker"],
                    "text": " ".join(item["word"] for item in buf),
                })
                buf = []
            buf.append({"word": word_txt, "start": w_start, "end": w_end, "speaker": speaker_id(w.get("speaker"))})
        if buf:
            raw_segments.append({
                "id": len(raw_segments) + 1,
                "start_s": round(buf[0]["start"], 3),
                "end_s": round(max(item["end"] for item in buf), 3),
                "speaker": buf[0]["speaker"],
                "text": " ".join(item["word"] for item in buf),
            })

    previous = -1.0
    for seg in raw_segments:
        start, end = seg["start_s"], seg["end_s"]
        if not (math.isfinite(end) and 0 <= start < end and start >= previous):
            raise ValueError(f"Invalid or out-of-order transcript at beat {seg['id']}")
        previous = start
        seg["duration_s"] = round(seg["end_s"] - seg["start_s"], 3)
        seg["status"] = "KEEP"
        seg["reason"] = "clean_delivery"
    return raw_segments


def story_role(text: str) -> str:
    """Conservative English hints for review. Never use them as a deletion rule."""
    t = text.casefold().strip()
    if t.startswith("[active speech beat"):
        return "dialogue"
    if t.endswith("?") or re.match(r"(but|except|the problem|what if)\b", t):
        return "tension"
    if re.match(r"(the result|in the end|it turns out|finally|turns out)\b", t):
        return "payoff"
    if re.search(r"\d|\b(compare|versus|watch|listen|test|proof)\b", t):
        return "proof"
    if re.match(r"(wow|oh|yeah|right|really)\b", t):
        return "reaction"
    return "dialogue"


def collapse_retakes(segments: List[Dict[str, Any]], similarity_threshold: float = 0.62,
                     window_s: float = 20.0, *, mode="review", keep=(), cut=()) -> None:
    """Same words can demonstrate different equipment. Only delete on explicit opt-in."""
    ids = {s["id"] for s in segments}
    keep, cut = set(keep), set(cut)
    if mode not in {"safe", "review", "off"} or keep & cut or (keep | cut) - ids:
        raise ValueError("Check the retake mode and beat IDs. A beat cannot be kept and cut.")
    if not ids - cut:
        raise ValueError("The edit needs at least one retained beat.")

    def normalize(text):
        # Retain digits, signs, punctuation, units, negations, and non-Latin scripts.
        return " ".join(unicodedata.normalize("NFC", text).split())

    for seg in segments:
        seg["role"] = INTENT_ROLES.get(seg.get("intent"), story_role(seg["text"]))
        seg.pop("review", None)
        if seg.get("reason") != "speech_activity":
            seg.update(status="KEEP", reason="clean_delivery")
        if seg["id"] in cut:
            seg.update(status="MANUAL_CUT", reason="removed by editor")
        elif seg["id"] in keep:
            seg.update(status="KEEP", reason="protected by editor")

    # Work backwards so a review marker never points to a discarded take.
    for i in reversed(range(len(segments))):
        seg = segments[i]
        if seg["id"] in keep or seg["id"] in cut:
            continue
        if mode == "off" or seg.get("reason") == "speech_activity":
            continue
        first = normalize(seg["text"])
        for j in range(i + 1, len(segments)):
            other = segments[j]
            gap = other["start_s"] - seg["end_s"]
            if gap > window_s:
                break
            second = normalize(other["text"])
            same = first == second
            speaker = speaker_id(seg.get("speaker"))
            intent = seg.get("intent") or other.get("intent")
            demo = DEMONSTRATION.search(first) or DEMONSTRATION.search(second)
            # An exact repeat alone cannot distinguish a second take from emphasis.
            confirmed = same and other.get("retake_of") == seg["id"]
            # Only trim an unfinished, immediately restarted phrase, never a
            # complete line, number, or changed word. Keep the longer delivery.
            restart = (0 <= gap <= 1 and 4 <= len(first.split()) <= 8
                       and first[-1:].isalpha() and second.startswith(first + " ")
                       and len(second.split()) >= len(first.split()) + 2
                       and not re.search(r"\d|[.!?…。！？]", first)
                       and seg["role"] == "dialogue" and other["role"] == "dialogue")
            if (mode == "safe" and (confirmed or restart) and j == i + 1
                    and not intent and not demo and other["status"] == "KEEP"
                    and speaker != UNKNOWN_SPEAKER and speaker == speaker_id(other.get("speaker"))
                    and 0 <= gap <= 2.0):
                kind = "confirmed repeat" if confirmed else "unfinished restart"
                seg.update(status="RETAKE_CUT", reason=f"{kind} by {speaker} at beat {other['id']}")
                break
            if other["status"] != "KEEP":
                continue
            ratio = difflib.SequenceMatcher(None, first.casefold(), second.casefold()).ratio()
            if ratio >= similarity_threshold or (len(first) >= 8 and second.startswith(first)):
                why = "same words, check both recordings" if same else "wording differs"
                if intent:
                    why = f"preserve {intent}"
                elif demo:
                    why = "possible demonstration, listen to both samples"
                elif same and speaker != speaker_id(other.get("speaker")):
                    why = "different speakers"
                elif not same and len(first.split()) >= 3 and second.startswith(first + " "):
                    why = "possible false start, check the longer delivery"
                seg["review"] = {"with": other["id"], "similarity": round(ratio, 3), "reason": why}
                break


def retain_pauses(segments, raw_duration, holds):
    """Keep the specified source room tone, capped at the next beat, including deleted takes."""
    requests = {}
    for spec in holds:
        beat, seconds = spec.split("=", 1)
        requests[int(beat)] = float(seconds)
    if requests.keys() - {s["id"] for s in segments if s["status"] == "KEEP"}:
        raise ValueError("A hold must follow a retained beat.")
    for i, seg in enumerate(segments):
        if seg["status"] != "KEEP":
            continue
        available = segments[i + 1]["start_s"] if i+1 < len(segments) else raw_duration
        default = {"tension": 0.35, "reaction": 0.4}.get(seg["role"], 0.0)
        if seg.get("intent") in {"comparison", "emphasis"}:
            default = 0.4
        if (i + 1 < len(segments) and segments[i + 1].get("intent") == "punchline"
                and segments[i + 1]["status"] == "KEEP"):
            default = 0.65
        requested = requests.get(seg["id"], default)
        if not math.isfinite(requested) or requested < 0:
            raise ValueError("Pause duration must be finite and nonnegative.")
        extra = max(0.0, min(requested, available - seg["end_s"], raw_duration - seg["end_s"]))
        seg["hold_s"] = round(extra, 3)
        seg["end_s"] = round(seg["end_s"] + extra, 3)
        seg["duration_s"] = round(seg["end_s"] - seg["start_s"], 3)


def frames_to_smpte(frames: int, fps: float, start_hour: int = 0) -> str:
    rate = max(1, int(round(fps)))
    total = max(0, int(frames)) + start_hour * 3600 * rate
    ff = total % rate
    secs = total // rate
    ss = secs % 60
    mins = secs // 60
    mm = mins % 60
    hh = (mins // 60) % 24
    return f"{hh:02d}:{mm:02d}:{ss:02d}:{ff:02d}"


def build_outputs(
    segments: List[Dict[str, Any]],
    source_path: str,
    fps: float,
    width: int,
    height: int,
    raw_duration_s: float,
) -> Tuple[str, Dict[str, Any], str]:
    kept = [s for s in segments if s["status"] == "KEEP"]
    pruned = [s for s in segments if s["status"] != "KEEP"]

    retakes = sum(s["status"] == "RETAKE_CUT" for s in pruned)
    manual = sum(s["status"] == "MANUAL_CUT" for s in pruned)
    timeline_cursor = 0.0
    v1_clips: List[Dict[str, Any]] = []
    a1_clips: List[Dict[str, Any]] = []
    markers: List[Dict[str, Any]] = [{"time_s": 0.0, "color": "GREEN", "name": "Hook Start", "comment": "Opening soundbite"}]
    edl_lines = [
        f"TITLE: {Path(source_path).stem}_RoughCut",
        "FCM: NON-DROP FRAME",
        "",
    ]

    hook_beats: List[Dict[str, Any]] = []
    core_beats: List[Dict[str, Any]] = []

    overlaps = []
    grouped = speech_groups((s["start_s"], s["end_s"], s) for s in kept)
    for idx, (start, end, group) in enumerate(grouped, start=1):
        # The transcript may have two speakers talking at once. A single camera
        # already recorded both of them, so play the shared samples just once.
        dur = round(end - start, 9)
        tl_in = timeline_cursor
        timeline_cursor = round(timeline_cursor + dur, 9)
        ids = [s["id"] for s in group]
        for seg in group:
            seg["timeline_in_s"] = round(tl_in + seg["start_s"] - start, 9)
            seg["timeline_out_s"] = round(tl_in + seg["end_s"] - start, 9)
            (hook_beats if seg["timeline_in_s"] < 3 else core_beats).append(seg)
            if seg.get("review"):
                markers.append({"name": "Check repetition", "time_s": seg["timeline_in_s"], "color": "YELLOW",
                                "comment": f"Compare beats {seg['id']} and {seg['review']['with']}. {seg['review']['reason']}."})
        first = group[0]
        why = first["reason"]
        if len(group) > 1:
            why = f"Overlapping beats {', '.join(map(str, ids))} share one source range."
            overlaps.append({"beats": ids, "start_s": start, "end_s": end})
            markers.append({"name": "Overlapping speech", "time_s": group[1]["timeline_in_s"],
                            "color": "YELLOW", "comment": why})
        clip_name = f"Beat_{idx:02d}_{first['speaker']}"
        media = {
            "media_path": source_path,
            "source_in_s": start,
            "source_duration_s": raw_duration_s,
            "duration_s": dur,
            "timeline_in_s": tl_in,
        }
        v1_clips.append({
            **media,
            "name": clip_name,
            "beat": ids[0],
            "beats": ids,
            "role": first.get("role", "dialogue") if len(group) == 1 else "dialogue",
            "hold_s": max(s.get("hold_s", 0) for s in group if s["end_s"] == end),
            "why": why,
            "reviews": [{"beat": s["id"], **s["review"]} for s in group if s.get("review")],
        })
        a1_clips.append({**media, "name": f"VO_{clip_name}"})

        src_in_f = frame_at(start, fps)
        rec_in_f = frame_at(tl_in, fps)
        rec_out_f = frame_at(timeline_cursor, fps)
        dur_f = rec_out_f - rec_in_f
        if dur_f < 1:
            raise ValueError(f"Beat {ids[0]} is shorter than one output frame. Review its timestamps.")
        edl_lines.append(
            f"{idx:03d}  AROLL01  V     C        "
            f"{frames_to_smpte(src_in_f, fps, 0)} {frames_to_smpte(src_in_f + dur_f, fps, 0)} "
            f"{frames_to_smpte(rec_in_f, fps, 1)} {frames_to_smpte(rec_out_f, fps, 1)}"
        )
        edl_lines.append(f"* FROM CLIP NAME: {clip_name}")
        for seg in group:
            edl_lines.append(f"* COMMENT: {seg['text'][:90]}")
        edl_lines.append("")

    kept_duration_s = round(timeline_cursor, 3)
    saved_s = round(max(0.0, raw_duration_s - kept_duration_s), 3) if raw_duration_s > 0 else 0.0

    if kept_duration_s > 3.0:
        markers.append({"time_s": 3.0, "color": "GREEN", "name": "Core Beats Start", "comment": "End of 0-3s hook window"})

    plan_json = {
        "timeline_name": f"{Path(source_path).stem}_RoughCut",
        "decisions": segments,
        "overlap_groups": overlaps,
        "review_ids": [s["id"] for s in kept if s.get("review")],
        "fps": fps,
        "width": width,
        "height": height,
        "summary": {
            "raw_duration_s": round(raw_duration_s, 3),
            "kept_duration_s": kept_duration_s,
            "kept_frames": frame_at(timeline_cursor, fps),
            "trimmed_s": saved_s,
            "kept_beats": len(kept),
            "pruned_retakes": retakes,
            "manual_cuts": manual,
        },
        "tracks": {
            "V1_A_ROLL": v1_clips,
            "V2_B_ROLL": [],
            "V3_GRAPHICS": [],
            "A1_DIALOGUE": a1_clips,
            "A3_FOLEY_SFX": [],
            "A5_AMBIENCE": [],
            "A7_MUSIC": [],
        },
        "markers": markers,
    }

    md_lines = [
        f"# Paper Edit Rough Cut: {Path(source_path).name}",
        "",
        "## Summary",
        f"- **Raw Runtime:** {raw_duration_s:.2f} s",
        f"- **Rough-Cut Runtime:** {kept_duration_s:.2f} s (trimmed {saved_s:.2f} s)",
        f"- **Kept Beats:** {len(kept)} | **Pruned Retakes:** {retakes} | **Manual Cuts:** {manual}",
        f"- **Timebase:** {fps:.2f} fps ({width}x{height}), {frame_at(timeline_cursor, fps)} frames",
        "",
        "## Hook (0.00 s to 3.00 s)",
    ]
    if hook_beats:
        for b in hook_beats:
            md_lines.append(f"- `[{b['start_s']:.2f}s -> {b['end_s']:.2f}s]` ({b['speaker']}): {b['text']}")
    else:
        md_lines.append("- None")

    md_lines.extend(["", "## Core Beats"])
    if core_beats:
        for b in core_beats:
            md_lines.append(f"- `[{b['start_s']:.2f}s -> {b['end_s']:.2f}s]` (TL `{b['timeline_in_s']:.2f}s`, {b['speaker']}): {b['text']}")
    else:
        md_lines.append("- All beats fit within the opening hook window.")

    md_lines.extend(["", "## Check these lines before cutting"])
    by_id = {s["id"]: s for s in segments}
    for b in kept:
        note = b.get("review")
        if note:
            other = by_id[note["with"]]
            md_lines.extend([
                f"- Kept #{b['id']} and #{other['id']} ({note['reason']}).",
                f"  - {b['start_s']:.2f}s · {b['speaker']} — {b['text']}",
                f"  - {other['start_s']:.2f}s · {other['speaker']} — {other['text']}",
            ])
    if not plan_json["review_ids"]:
        md_lines.append("- No similar lines flagged.")
    if overlaps:
        md_lines.extend(["", "## Overlapping speech", ""])
        for span in overlaps:
            ids_text = ", ".join(map(str, span["beats"]))
            md_lines.append(f"- Beats {ids_text} share {span['start_s']:.3f}s to {span['end_s']:.3f}s. "
                            "Play the combined recording once. Check both voices at the join.")
    md_lines.extend(["", "## Source decisions", "", "| Beat | Role | Decision | Hold |", "|---|---|---|---|"])
    for b in segments:
        md_lines.append(f"| {b['id']} | {b.get('role','dialogue')} | {b['status']} | {b.get('hold_s',0):.2f}s |")
    md_lines.extend(["", "## Removed lines"])
    if pruned:
        for p in pruned:
            md_lines.append(f"- ~~`[{p['start_s']:.2f}s -> {p['end_s']:.2f}s]` {p['text']}~~ (`[{p['status']}]` {p['reason']})")
    else:
        md_lines.append("- None detected.")

    return "\n".join(md_lines) + "\n", plan_json, "\n".join(edl_lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Build a Paper Edit Markdown, OTIO-ready cut-list JSON, and CMX 3600 EDL.")
    parser.add_argument("--input", help="Path to raw video/audio file")
    parser.add_argument("--transcript", help="Path to Whisper/WhisperX JSON transcript")
    parser.add_argument("--out-dir", default="./rough_cut", help="Output directory (default: ./rough_cut)")
    parser.add_argument("--fps", type=float, default=24.0, help="Fallback FPS if no video input (default: 24.0)")
    parser.add_argument("--silence-db", type=float, default=-32.0, help="FFmpeg silencedetect noise floor in dB (default: -32.0)")
    parser.add_argument("--min-silence", type=float, default=0.35, help="Minimum silence duration to cut in seconds (default: 0.35)")
    parser.add_argument("--pad-ms", type=float, default=80.0, help="Breath / J-cut pad in ms around speech (default: 80)")
    parser.add_argument("--retakes", choices=["safe", "review", "off"], default="review",
                        help="Flag repeats (default), trim restarts and confirmed retakes (safe), or skip checks (off)")
    parser.add_argument("--keep-beat", type=int, action="append", default=[], help="Protect one source beat ID")
    parser.add_argument("--cut-beat", type=int, action="append", default=[], help="Remove one source beat ID")
    parser.add_argument("--hold-after", action="append", default=[], metavar="ID=SECONDS",
                        help="Keep a pause up to the next source line, e.g. 3=0.8")
    args = parser.parse_args()

    if not args.input and not args.transcript:
        print("ERROR: Provide --input <video/audio> and/or --transcript <words.json>.", file=sys.stderr)
        return 1
    if not (math.isfinite(args.silence_db) and 0 < args.min_silence < math.inf and 0 <= args.pad_ms < math.inf):
        parser.error("Use a finite silence threshold, a positive minimum silence and nonnegative padding.")

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    fps, width, height, raw_dur = args.fps, 1920, 1080, 0.0
    source_path = str(Path(args.input).resolve()) if args.input else str(Path(args.transcript).resolve())

    if args.input:
        in_path = Path(args.input).resolve()
        if not in_path.exists():
            print(f"ERROR: Input file not found: {in_path}", file=sys.stderr)
            return 1
        if shutil.which("ffprobe") is None or shutil.which("ffmpeg") is None:
            print("ERROR: ffmpeg and ffprobe must be installed on PATH.", file=sys.stderr)
            return 1
        try:
            raw_dur, fps, width, height = probe_media(in_path)
        except (RuntimeError, ValueError, TypeError) as exc:
            parser.error(str(exc))

    if args.transcript:
        tr_path = Path(args.transcript).resolve()
        if not tr_path.exists():
            print(f"ERROR: Transcript file not found: {tr_path}", file=sys.stderr)
            return 1
        try:
            segments = load_transcript_segments(tr_path)
        except (ValueError, TypeError) as exc:
            parser.error(str(exc))
        if raw_dur <= 0 and segments:
            raw_dur = max(s["end_s"] for s in segments)
    else:
        try:
            segments = detect_speech_via_silencedetect(
                Path(args.input).resolve(), duration_s=raw_dur, noise_db=args.silence_db,
                min_silence_s=args.min_silence, pad_s=args.pad_ms / 1000.0,
            )
        except ValueError as exc:
            parser.error(str(exc))

    if not segments:
        parser.error("No usable transcript segments." if args.transcript else "No active audio found at this threshold.")
    if not math.isfinite(fps) or fps <= 0:
        parser.error("Choose a positive frame rate.")
    if args.input and any(s["end_s"] > raw_dur + 1 / fps for s in segments):
        parser.error("Transcript extends past the source media.")
    try:
        collapse_retakes(segments, mode=args.retakes, keep=args.keep_beat, cut=args.cut_beat)
        retain_pauses(segments, raw_dur, args.hold_after)
        md_text, plan_json, edl_text = build_outputs(segments, source_path, fps, width, height, raw_dur)
    except ValueError as exc:
        parser.error(str(exc))

    stem = Path(source_path).stem
    md_path = out_dir / f"{stem}_paper_edit.md"
    json_path = out_dir / f"{stem}_cutlist.json"
    edl_path = out_dir / f"{stem}_rough_cut.edl"

    md_path.write_text(md_text, encoding="utf-8")
    json_path.write_text(json.dumps(plan_json, indent=2), encoding="utf-8")
    edl_path.write_text(edl_text, encoding="utf-8")

    s = plan_json["summary"]
    print(f"[rough_cut_paper_edit] Source: {Path(source_path).name}")
    print(f"  Raw -> Rough Cut : {s['raw_duration_s']}s -> {s['kept_duration_s']}s (trimmed {s['trimmed_s']}s)")
    print(f"  Beats / Retakes  : {s['kept_beats']} kept beats, {s['pruned_retakes']} pruned retakes, {s['manual_cuts']} manual cuts")
    print(f"  Paper Edit MD    : {md_path}")
    print(f"  OTIO Cutlist JSON: {json_path}")
    print(f"  CMX 3600 EDL     : {edl_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
