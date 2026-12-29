"""Build a local, editable timeline from footage or a reviewed story."""

import argparse
import base64
import contextlib
import json
import subprocess
import tempfile
import uuid
from pathlib import Path

if __package__:
    from . import direction, editorial, footage, inserts, run_pipeline as pipeline
else:
    import direction, editorial, footage, inserts, run_pipeline as pipeline


def proxy(src, dest, embed):
    subprocess.run(
        [
            "ffmpeg",
            "-nostdin",
            "-v",
            "error",
            "-i",
            str(src),
            "-map",
            "0:v:0",
            "-map",
            "0:a:0?",
            "-map_metadata",
            "-1",
            "-vf",
            "scale=960:540:force_original_aspect_ratio=decrease:force_divisible_by=2,setsar=1",
            "-c:v",
            "libx264",
            "-crf",
            "23",
            "-preset",
            "veryfast",
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "aac",
            "-movflags",
            "+faststart",
            str(dest),
        ],
        check=True,
    )
    if not embed:
        return dest.name
    result = "data:video/mp4;base64," + base64.b64encode(dest.read_bytes()).decode("ascii")
    dest.unlink()
    return result


def unique(inputs):
    files = [pipeline.probe_media(p) for p in pipeline.discover_clips(inputs)]
    if len({c["name"] for c in files}) != len(files):
        raise ValueError("Use unique clip names within each track.")
    return files


def build(args, folder, stack):
    clips = unique(args.clips)
    assets = unique(args.broll) if args.broll else []
    spec = editorial.read_json(args.story) if args.story else {}
    if not isinstance(spec, dict):
        raise ValueError("Expected a story object.")
    saved = direction.speech_data(spec)
    vision = (
        direction.Vision(args.vision, args.concepts.read_text(encoding="utf-8").splitlines())
        if args.vision
        else None
    )
    story_is_new = not args.story
    if not args.story:
        # Keep whole takes until the editor marks a split or chooses a range.
        story = folder / "original.json"
        story.write_text(
            json.dumps(
                {
                    "shots": [
                        dict(
                            clip=c["name"],
                            role="shot",
                            seconds=c["duration_s"],
                            why="Review the full source.",
                        )
                        for c in clips
                    ]
                }
            ),
            encoding="utf-8",
        )
        args.story = story
    shots, _ = editorial.plan_shots(clips, args, {}, 3)
    inserts.plan(shots, assets, args.fps)
    retention = footage.retention(args.retention, shots)
    tags = editorial.read_json(args.tags) if args.tags else {}
    profile = editorial.read_json(args.taste) if args.taste else {"version": 1, "approved": []}
    pacing, votes = footage.read_taste(profile)
    if not isinstance(tags, dict) or any(not isinstance(v, str) for v in tags.values()):
        raise ValueError("Tags must map filenames to descriptive strings.")
    models = None
    if args.landmarks:
        import mediapipe as mp

        if not hasattr(mp, "solutions"):
            raise ValueError("Install mediapipe==0.10.21 for --landmarks.")
        models = (
            stack.enter_context(mp.solutions.pose.Pose(static_image_mode=True, model_complexity=1)),
            stack.enter_context(mp.solutions.face_mesh.FaceMesh(static_image_mode=True, max_num_faces=3)),
        )
    whisper = diarizer = None
    if args.transcribe:
        from faster_whisper import WhisperModel

        whisper = WhisperModel(str(args.transcribe), device="cpu", compute_type="int8", local_files_only=True)
        if args.diarize:
            from pyannote.audio import Pipeline

            diarizer = Pipeline.from_pretrained(str(args.diarize))
    media = []
    for index, clip in enumerate(clips + assets):
        name = clip["name"]
        source = proxy(clip["path"], folder / f"media-{index}.mp4", args.embed)
        broll = index >= len(clips)
        rows = [] if broll else saved.get(name, [])
        if not broll and not rows and whisper and clip["has_audio"]:
            rows = footage.transcribe(clip["path"], whisper, diarizer, args.split_speakers)
            stem = folder / f"speech-{index}"
            stem.with_suffix(".json").write_text(
                json.dumps({"source": name, "segments": rows}, ensure_ascii=False, indent=2), encoding="utf-8"
            )
            if rows:
                footage.write_srt(stem.with_suffix(".srt"), rows)
        media.append(
            dict(
                clip=name,
                src=source,
                duration=clip["duration_s"],
                broll=broll,
                tags=tags.get(name, Path(name).stem),
                speech=rows,
                audio=clip["has_audio"],
                pictures=direction.pictures(clip["path"], 0, clip["duration_s"], vision),
            )
        )
    views = []
    for i, shot in enumerate(shots, 1):
        index = next(k for k, c in enumerate(clips) if c["path"] == shot["media_path"])
        item = media[index]
        start = shot["source_in_s"]
        end = start + shot["duration_s"]
        events = footage.scan(shot["media_path"], start, shot["duration_s"], models)
        if "insert" in shot:
            shot["insert"].setdefault("at", 0)
            shot["insert"].setdefault("in", 0)
        if "callout" in shot:
            shot["callout"].setdefault("at", 0)
            shot["callout"].setdefault("to", shot["callout"]["from"])
        pics = [p for p in item["pictures"] if start <= p["at"] < end]
        if not pics or not story_is_new:
            pics = direction.pictures(shot["media_path"], start, shot["duration_s"], vision)
        views.append(
            dict(
                source=index,
                original=i,
                role=shot["role"],
                why=shot["selection_reason"],
                start=start,
                seconds=shot["duration_s"],
                events=events,
                transition=shot.get("transition", "cut"),
                pictures=pics,
                matches=[],
                **{k: shot[k] for k in ("focus", "insert", "callout") if k in shot},
            )
        )
    typography = spec.get("typography", "sans")
    if typography not in ("sans", "serif", "bold"):
        raise ValueError("Unknown caption type.")
    if args.beats:
        proposed, missing = direction.beat_sheet(
            editorial.read_json(args.beats), views, media, vision.labels
        )
        (folder / "coverage.json").write_text(
            json.dumps(dict(proposed=proposed, missing=missing), indent=2), encoding="utf-8"
        )
        if not missing:
            (folder / "sequence.json").write_text(
                json.dumps(dict(shots=proposed, typography=typography), indent=2), encoding="utf-8"
            )
        else:
            print(f"Missing {len(missing)} visual beats. Review coverage.json before rendering.")
    if args.alternatives:
        for name, proposal in direction.drafts(views, media, args.fps, pacing).items():
            (folder / f"{name}.json").write_text(
                json.dumps(
                    dict(
                        shots=proposal,
                        typography=typography,
                        speech={m["clip"]: m["speech"] for m in media if m["speech"]},
                    ),
                    indent=2,
                ),
                encoding="utf-8",
            )
    data = dict(
        projectID=uuid.uuid4().hex,
        typography=typography,
        votes=votes,
        shots=views,
        media=media,
        roles=sorted(editorial.ROLES),
        fps=args.fps,
        profile=profile,
        pacing=pacing,
        retention=retention,
    )
    template = Path(__file__).with_name("studio.html").read_text(encoding="utf-8")
    template = template.replace(
        "__REVIEW_JS__", Path(__file__).with_name("studio_review.js").read_text(encoding="utf-8")
    )
    payload = json.dumps(data, allow_nan=False).replace("<", "\\u003c")
    (folder / "index.html").write_text(template.replace("__STUDIO_DATA__", payload), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--clips", nargs="+", required=True)
    parser.add_argument("--broll", nargs="+")
    parser.add_argument("--vision", type=Path)
    parser.add_argument("--concepts", type=Path)
    parser.add_argument("--beats", type=Path)
    parser.add_argument("--alternatives", action="store_true")
    parser.add_argument(
        "--montage", action="store_true", help="Allow visual trims of shots without marked speech."
    )
    parser.add_argument("--out-dir", required=True, type=Path)
    parser.add_argument("--fps", type=float, default=24)
    parser.add_argument(
        "--split-speakers", action="store_true", help="One microphone each on left and right channels"
    )
    parser.add_argument(
        "--landmarks", action="store_true", help="Sample pose and facial geometry with MediaPipe"
    )
    parser.add_argument(
        "--embed", action="store_true", help="Embed proxies for small projects in one portable HTML page"
    )
    for name in ("story", "tags", "retention", "taste", "transcribe", "diarize"):
        parser.add_argument("--" + name, type=Path)
    parser.set_defaults(preferences=None, cutlist=None, max_duration=None, fx="none")
    args = parser.parse_args()
    if args.beats and (not args.vision or not args.montage):
        parser.error("Use --beats with --vision, --concepts and --montage for a separate visual sequence.")
    if args.alternatives and not args.montage:
        parser.error("Confirm visual-only material with --montage before proposing automatic trims.")
    if bool(args.vision) != bool(args.concepts):
        parser.error("Use --vision with --concepts.")
    if args.split_speakers and (not args.transcribe or args.diarize):
        parser.error("Use --split-speakers with --transcribe and without --diarize.")
    if args.diarize and not args.transcribe:
        parser.error("Use --diarize with --transcribe and local model paths.")
    if not 1 <= args.fps <= 240:
        parser.error("Invalid frame rate.")
    dest = args.out_dir.resolve()
    if dest.exists():
        parser.error("Pick a new output directory so earlier decisions and previews stay intact.")
    try:
        dest.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=dest.parent) as temp, contextlib.ExitStack() as stack:
            project = Path(temp) / "project"
            project.mkdir()
            build(args, project, stack)
            project.rename(dest)
    except (OSError, ValueError, TypeError, KeyError, ImportError, subprocess.CalledProcessError) as exc:
        parser.error(str(exc))
    print(f"Open {dest / 'index.html'} locally. This project includes copies of full sources.")


if __name__ == "__main__":
    main()
