"""Shared shot decisions and opt-in local feedback for Video Edit Lab."""

from __future__ import annotations

import argparse
import json
import math
import statistics
import subprocess
import tempfile
from pathlib import Path

ROLES = {"setup", "tension", "proof", "payoff", "reaction", "dialogue", "detail", "action", "shot"}
AUTO_FX = {"punch_zoom", "velocity_ramp"}
PROTECTED = {"dialogue", "proof", "reaction", "setup", "tension", "payoff"}
PACED_ROLES = ROLES - {"dialogue", "shot"}
STYLES = Path(__file__).resolve().parent.parent / "styles"


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def frame_at(seconds, fps):
    """Round an absolute boundary once, ignoring floating-point noise at half frames."""
    return round(round(seconds * fps, 8))


def speech_groups(intervals):
    """Union overlapping ranges of a single recording. Keep the original speaker rows."""
    start = end = None
    rows = []
    for left, right, row in intervals:
        if rows and left >= end:
            yield start, end, rows
            rows = []
        if not rows:
            start, end = left, right
        else:
            end = max(end, right)
        rows.append(row)
    if rows:
        yield start, end, rows


def number(value, low=0, high=math.inf):
    if type(value) not in (int, float) or not math.isfinite(value) or not low <= value <= high:
        raise ValueError(f"Expected a finite number between {low} and {high}, got {value!r}")
    return value


def load_card(name):
    if not name:
        return {}
    available = {p.parent.name: p for p in STYLES.glob("*/style.json")}
    if name not in available:
        raise ValueError(f"Unknown style {name!r}. Choose from {', '.join(sorted(available))}")
    return read_json(available[name])


def add_options(parser):
    parser.add_argument("--preferences", type=Path, help="Local feedback profile created by editorial.py")
    parser.add_argument("--plan-only", action="store_true", help="Write shot decisions without rendering")


def approved_pacing(data):
    """One vote per role per approved edit. Never retain paths, footage or transcript text."""
    if not isinstance(data, dict) or data.get("version") != 1 or not isinstance(data.get("shots"), list):
        raise ValueError("Choose an edit_decisions.json report.")
    values = {}
    for shot in data["shots"]:
        if not isinstance(shot, dict):
            raise ValueError("Invalid shot in approved edit.")
        role = shot.get("role")
        if role in PACED_ROLES and not shot.get("protected") and "slot" not in shot:
            values.setdefault(role, []).append(number(shot["duration_s"], 0.001))
    if not values:
        raise ValueError("Approve a story with at least one labelled, non-dialogue shot.")
    return {"style": data.get("style"), "approved": {r: statistics.median(v) for r, v in values.items()}}


def read_preferences(path):
    settings = {"avoid": set(), "extra": {}, "history": [], "pace": {}}
    if path is None:
        return settings
    data = read_json(path)
    if (
        not isinstance(data, dict)
        or data.get("vel_preferences") != 1
        or not isinstance(data.get("history"), list)
    ):
        raise ValueError("Expected a Video Edit Lab feedback profile.")
    votes = {}
    for change in data["history"]:
        if isinstance(change, dict) and "approved" in change:
            style, values = change.get("style"), change["approved"]
            if style is not None and not isinstance(style, str):
                raise ValueError("Invalid profile style.")
            if not isinstance(values, dict) or not values or set(values) - PACED_ROLES:
                raise ValueError("Invalid approved durations.")
            for role, duration in values.items():
                votes.setdefault((style, role), []).append(number(duration, 0.001))
            continue
        if not isinstance(change, dict) or not isinstance(change.get("role"), str):
            raise ValueError("Invalid preference record.")
        role = change["role"]
        if role not in ROLES | {"*"}:
            raise ValueError(f"Unknown role {role}")
        if change.get("avoid") in AUTO_FX:
            settings["avoid"].add((role, change["avoid"]))
        elif "extra_seconds" in change and role != "*":
            settings["extra"][role] = number(change["extra_seconds"], 0, 5)
        else:
            raise ValueError("Unknown preference. Expected an automatic effect or extra seconds.")
    settings["history"] = data["history"]
    settings["pace"] = {key: statistics.median(samples) for key, samples in votes.items()}
    return settings


def feedback():
    parser = argparse.ArgumentParser(description="Save or undo one local editing preference.")
    parser.add_argument("--preferences", type=Path, required=True)
    parser.add_argument("--role", choices=sorted(ROLES), help="Limit the rule to this story role")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--avoid", choices=sorted(AUTO_FX))
    group.add_argument("--extra-seconds", type=float)
    group.add_argument("--reject-shot", type=int, help="One-based shot number from --decisions")
    group.add_argument("--approve-edit", type=Path, metavar="REPORT", help="Learn role timing from an approved edit_decisions.json")
    group.add_argument("--undo", action="store_true")
    parser.add_argument("--decisions", type=Path)
    args = parser.parse_args()
    path = args.preferences.expanduser()
    history = read_preferences(path if path.exists() else None)["history"]
    if args.undo:
        if not history:
            parser.error("No previous change to undo.")
        history.pop()
    elif args.approve_edit:
        if args.role or args.decisions:
            parser.error("--approve-edit reads the style and roles from its report.")
        try:
            history.append(approved_pacing(read_json(args.approve_edit)))
        except (ValueError, KeyError, TypeError, OSError) as exc:
            parser.error(str(exc))
    elif args.reject_shot is not None:
        if not args.decisions or args.role:
            parser.error("--reject-shot needs --decisions. The role comes from the selected shot.")
        shots = read_json(args.decisions)["shots"]
        if not 1 <= args.reject_shot <= len(shots):
            parser.error("Shot number outside the plan.")
        shot = shots[args.reject_shot - 1]
        if shot.get("mode") != "auto" or len(shot["fx"]) != 1 or shot["fx"][0] not in AUTO_FX:
            parser.error("Choose a shot with one automatic effect.")
        history.append({"role": shot["role"], "avoid": shot["fx"][0]})
    elif args.extra_seconds is not None:
        if not args.role:
            parser.error("--extra-seconds needs --role")
        history.append({"role": args.role, "extra_seconds": number(args.extra_seconds, 0, 5)})
    else:
        history.append({"role": args.role or "*", "avoid": args.avoid})
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False, mode="w", encoding="utf-8") as out:
        json.dump({"vel_preferences": 1, "history": history}, out, indent=2)
        out.write("\n")
    tmp = Path(out.name)
    try:
        read_preferences(tmp)
        tmp.replace(path)
    finally:
        tmp.unlink(missing_ok=True)
    print(f"Saved {len(history)} preference(s) to {path}")


def frame_filter(duration, fps):
    """Reset each decode window to zero. Bound rounding at a cut to a frame, not a running error."""
    frames = max(1, round(duration * fps))
    return (
        f"setsar=1,setpts=PTS-STARTPTS,fps={fps}:start_time=0,format=yuv420p,"
        f"tpad=stop_mode=clone:stop=2,trim=end_frame={frames},setpts=PTS-STARTPTS"
    )


def verify_frames(path, shots, fps):
    expected = sum(round(s["duration_s"] * fps) for s in shots)
    actual = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-select_streams",
            "v:0",
            "-show_entries",
            "stream=nb_frames",
            "-of",
            "csv=p=0",
            str(path),
        ],
        text=True,
    ).strip()
    if actual != str(expected):
        raise RuntimeError(f"Timeline has {expected} frames but the rendered video has {actual}.")


def motion_sample(path, start, duration):
    """Sample the selected range. A single large difference is more likely a cut than action."""
    import numpy as np

    command = [
        "ffmpeg",
        "-nostdin",
        "-v",
        "error",
        "-ss",
        str(start),
        "-t",
        str(min(duration, 6)),
        "-i",
        str(path),
        "-an",
        "-vf",
        "fps=8,scale=96:54:flags=area,format=gray",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "gray",
        "-",
    ]
    result = subprocess.run(command, capture_output=True, check=False)
    if result.returncode or len(result.stdout) < 96 * 54 * 3:
        return {}
    frames = np.frombuffer(result.stdout, dtype=np.uint8).reshape(-1, 96 * 54).astype(np.float32)
    delta = np.abs(np.diff(frames, axis=0)).mean(axis=1)
    return {
        "median": round(float(np.median(delta)), 2),
        "peak": round(float(delta.max()), 2),
        "peak_s": round((int(delta.argmax()) + 1) / 8, 3),
        "samples": len(frames),
    }


def direct(shot, mode, prefs, previous_fx_end, policy=None):
    """Choose at most one automatic effect. No shot index enters the decision."""
    policy = policy or {}
    mode = (mode or "none").strip().lower() or "none"
    role = shot["role"]
    start, duration = shot["timeline_in_s"], shot["duration_s"]
    shot.update(fx=[], fx_params={}, mode=mode, motion={})
    if mode == "none":
        reason = "Effects switched off."
    elif shot.get("focus") or shot.get("framing", {}).get("mode") in {"fit", "crop", "follow"}:
        if mode != "auto":
            raise ValueError("A kinetic effect would override the chosen framing. Use --fx auto or none, or --framing center without focus.")
        reason = "Protect the visible subject and keep the selected framing."
    elif mode != "auto":
        if __package__:
            from .kinetic_fx import normalize_effect_name
        else:
            from kinetic_fx import normalize_effect_name
        shot["fx"] = [normalize_effect_name(x) for x in mode.split(",")]
        reason = "Manual effect selection."
    elif role in PROTECTED or shot.get("protected"):
        reason = (
            f"Leave the {role} intact."
            if role != "shot"
            else "Use the native speed for the calmer reference interval."
        )
    elif shot.get("media_type") == "image":
        reason = "Hold the still at its original scale."
    elif shot.get("has_audio") and role == "shot":
        reason = "Unlabelled source audio may contain speech."
    elif duration < 0.75 or duration > 5:
        reason = "Keep the cut clean at this duration."
    elif start - previous_fx_end < policy.get("spacing_s", 2):
        reason = "Leave space after the last accent."
    elif not policy.get("effects", True):
        reason = "This style uses straight cuts."
    else:
        m = motion_sample(shot["media_path"], shot["source_in_s"], duration)
        shot["motion"] = m
        chosen, params = None, {}
        if not m:
            reason = "Too few reliable frames to justify motion."
        elif m["peak"] > max(32, 5 * m["median"]):
            reason = "A discontinuity may already be a cut or flash."
        elif role == "detail" and m["median"] <= 4 and 1.2 <= duration <= 4:
            chosen = "punch_zoom"
            params = {"max_zoom": 1.055, "hit_times": [round(duration * 0.33, 3)]}
            reason = "A small push isolates the marked, steady detail."
        elif (
            m["median"] >= 7
            and 0.85 <= duration <= 2.5
            and not shot.get("has_audio")
            and role in {"action", "shot"}
            and shot.get("available_s", 0) >= 1.65 * duration
        ):
            chosen = "velocity_ramp"
            params = {
                "fast_speed": 1.8,
                "slow_speed": 0.65,
                "peak_ratio": round(max(0.3, min(0.7, m["peak_s"] / duration)), 3),
            }
            reason = "Sustained motion and spare source frames allow a short ramp."
        else:
            reason = "Keep native motion. No clear reason to add an effect."
        if chosen:
            if (role, chosen) in prefs["avoid"] or ("*", chosen) in prefs["avoid"]:
                reason = f"Skipped {chosen} using a saved preference."
            else:
                shot.update(fx=[chosen], fx_params=params)
    shot["effect_reason"] = reason
    return start + duration if shot["fx"] else previous_fx_end


def write_decisions(out_dir, shots, style=None):
    data = {"version": 1, "style": style, "shots": shots}
    (out_dir / "edit_decisions.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    lines = [
        "# Cut review",
        "",
        "| Shot | Output | Source | Role | Why this cut | Effect | Reason |",
        "|---|---|---|---|---|---|---|",
    ]
    for i, s in enumerate(shots, 1):
        fields = [
            str(i),
            f"{s['timeline_in_s']:.2f}s for {s['duration_s']:.2f}s",
            f"{Path(s['media_path']).name} at {s['source_in_s']:.2f}s",
            s["role"],
            s["selection_reason"],
            ", ".join(s["fx"]) or "None",
            s["effect_reason"],
        ]
        lines.append("| " + " | ".join(v.replace("|", " / ").replace("\n", " ") for v in fields) + " |")
    for i, s in enumerate(shots, 1):
        if "framing" in s:
            layout = s["framing"]
            lines.extend(["", f"**Shot {i} · {layout['mode']}** {layout['reason']}"])
            if s.get("preview"):
                lines.extend(["", f"![Source samples for shot {i}]({s['preview']})"])
    (out_dir / "edit_decisions.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def shot_requests(clips, story=None, cutlist=None):
    """Accept only clips the caller supplied. Preserve the editor's order and repeated ranges."""
    if not story and not cutlist:
        return [(clip, {"role": "shot", "why": "Follow the supplied clip order."}) for clip in clips]
    if story:
        spec = read_json(story)
        if not isinstance(spec, dict):
            raise ValueError("A story must be an object with a shots array.")
        rows = spec.get("shots")
    else:
        source = read_json(cutlist)
        items = source["tracks"]["V1_A_ROLL"]
        # Older paper edits emitted one media range per speaker. Coalesce those
        # only for chronological, single-source paper edits. Preserve custom replays.
        legacy = (
            "decisions" in source
            and all("beat" in x and "beats" not in x for x in items)
            and len({x["media_path"] for x in items}) == 1
            and all(a["source_in_s"] <= b["source_in_s"] for a, b in zip(items, items[1:]))
        )
        rows = []
        if legacy:
            groups = speech_groups(
                (
                    number(x["source_in_s"]),
                    round(x["source_in_s"] + number(x["duration_s"]), 9),
                    x,
                )
                for x in items
            )
            items = [
                dict(
                    group[0],
                    duration_s=round(end - start, 9),
                    beats=[x["beat"] for x in group],
                )
                for start, end, group in groups
            ]
        for i, item in enumerate(items, 1):
            beats = item.get("beats", [item.get("beat", i)])
            reason = (
                f"Beat {beats[0]} from the reviewed rough cut."
                if len(beats) == 1
                else f"Overlapping beats {', '.join(map(str, beats))} share one source range."
            )
            reviews = item.get("reviews", [])
            for note in reviews:
                reason += f" Compare beats {note['beat']} and {note['with']} ({note['reason']})."
            rows.append(
                {
                    "clip": item["media_path"],
                    "role": item.get("role", "dialogue"),
                    "in": item["source_in_s"],
                    "seconds": item["duration_s"],
                    "why": reason,
                    "reviews": reviews,
                }
            )
    if not isinstance(rows, list) or not rows:
        raise ValueError("Supply a nonempty list of shots.")
    allowed = {"clip", "in", "seconds", "role", "why", "focus" if story else "reviews"}
    if story:
        allowed.update({"insert", "callout", "transition"})
    result = []
    for i, row in enumerate(rows, 1):
        if not isinstance(row, dict) or set(row) - allowed:
            raise ValueError(f"Unexpected shot fields at row {i}.")
        name = row.get("clip")
        candidates = [c for c in clips if name in (c["name"], c["path"])]
        if len(candidates) != 1:
            raise ValueError(f"Shot {i}: {name!r} must match exactly one --clips input.")
        if row.get("role") not in ROLES or not isinstance(row.get("why"), str) or not row["why"].strip():
            raise ValueError(f"Shot {i} needs a supported role and a reason in 'why'.")
        if row.get("transition", "cut") not in ("cut", "dip"):
            raise ValueError("Choose cut or dip.")
        result.append((candidates[0], row))
    return result


def plan_shots(clips, args, card, default_seconds, *, frame_shot=None):
    """Calculate source windows in whole frames. Never repeat material to fill a time cap."""
    fps = args.fps
    prefs = read_preferences(args.preferences)
    policy = card.get("editorial", {})
    requests = shot_requests(clips, args.story, args.cutlist)
    end_of_last_effect = -math.inf
    cap = math.floor(args.max_duration * fps + 1e-6) if args.max_duration is not None else None
    segments, cursor = [], 0
    elapsed = 0.0
    for clip, row in requests:
        role = row["role"]
        source = number(row.get("in", 0))
        available = clip["duration_s"] - source
        fixed = "seconds" in row
        reason = row["why"]
        if fixed:
            seconds = number(row["seconds"], 1 / fps - 1e-5)
            if seconds > available + 1 / fps:
                raise ValueError(f"{clip['name']}: requested range exceeds the source.")
        elif (len(requests) == 1 and not args.story and not args.cutlist and not card
              and not getattr(args, "reference", None)):
            seconds = available
            reason = "Keep the full single take unless a range or duration cap is supplied."
        elif role == "dialogue" or (
            not args.story and card.get("id") in {"editorial-talking-head", "podcast-vertical-clip"}
        ):
            seconds = available
        else:
            seconds = policy.get("durations", {}).get(role, default_seconds)
            learned = prefs["pace"].get((card.get("id"), role))
            if role in prefs["extra"]:
                seconds += prefs["extra"][role]
            elif learned is not None:
                seconds = max(1 / fps, learned)
                reason += f" Approved {role} pacing targets {seconds:.2f}s before source limits."
        # Quantize the running endpoint. Rounding every short shot separately
        # adds a systematic timing error that can grow to seconds over a long cut.
        elapsed = round(elapsed + min(seconds, available), 9)
        frames = frame_at(elapsed, fps) - cursor
        if frames < 1:
            raise ValueError(f"{clip['name']}: no complete frames in the selected range.")
        if cap is not None and cursor + frames > cap:
            if args.story or args.cutlist:
                raise ValueError("The selected shots exceed --max-duration. Adjust the reviewed edit.")
            frames = cap - cursor
            if frames < max(1, round(0.25 * fps)):
                break

        shot = {
            "name": f"Shot_{len(segments) + 1:02d}_{Path(clip['name']).stem[:24]}",
            "media_path": clip["path"],
            "role": role,
            "selection_reason": reason,
            "reviews": row.get("reviews", []),
            **({"focus": row["focus"]} if "focus" in row else {}),
            **{key: row[key] for key in ("insert", "callout", "transition") if key in row},
            "source_in_s": source,
            "source_duration_s": clip["duration_s"],
            "available_s": round(available, 6),
            "duration_s": round(frames / fps, 6),
            "timeline_in_s": round(cursor / fps, 6),
            "has_audio": clip["has_audio"],
            "protected": bool(args.cutlist),
        }
        if frame_shot:
            frame_shot(shot, clip, len(segments) + 1)
        end_of_last_effect = direct(shot, args.fx, prefs, end_of_last_effect, policy)
        segments.append(shot)
        cursor += frames
    if not segments:
        raise ValueError("The edit is too short. Check the source clips and duration cap.")
    return segments, round(cursor / fps, 6)


if __name__ == "__main__":
    feedback()
