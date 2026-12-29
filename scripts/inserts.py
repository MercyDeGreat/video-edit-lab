"""Explicit, shot-relative footage and motion cues for the master renderer."""

import re

if __package__:
    from .editorial import number, frame_at
else:
    from editorial import number, frame_at


def plan(shots, assets, fps):
    inserts, graphics = [], []
    for i, shot in enumerate(shots, 1):
        for key, output in (("insert", inserts), ("callout", graphics)):
            if key not in shot:
                continue
            spec = shot[key]
            if not isinstance(spec, dict):
                raise ValueError(f"Expected a {key} object on shot {i}")
            first = frame_at(number(spec.get("at", 0)), fps)
            count = frame_at(number(spec["seconds"], 1 / fps - 1e-6), fps)
            if first + count > frame_at(shot["duration_s"], fps):
                raise ValueError(f"{key} runs past the end of shot {i}")
            start = (frame_at(shot["timeline_in_s"], fps) + first) / fps
            if key == "insert":
                choices = [a for a in assets if a["name"] == spec["clip"]]
                if len(choices) != 1:
                    raise ValueError("Each insert must match one file supplied with --broll")
                asset = choices[0]
                source = number(spec.get("in", 0))
                if source + count / fps > asset["duration_s"] + 0.5 / fps:
                    raise ValueError("Insert longer than available B-roll")
                output.append(
                    dict(
                        name=f"Insert_{i}",
                        media_path=asset["path"],
                        source_in_s=source,
                        duration_s=count / fps,
                        timeline_in_s=start,
                        source_duration_s=asset["duration_s"],
                        has_audio=asset["has_audio"],
                    )
                )
            else:
                label = spec["label"]
                if (
                    not isinstance(label, str)
                    or not re.fullmatch(r"[^{}\\\x00-\x1f]{1,24}", label)
                    or not label.strip()
                ):
                    raise ValueError("Use a plain callout of up to 24 characters")
                points = []
                for point in (spec["from"], spec.get("to", spec["from"])):
                    if not isinstance(point, list) or len(point) != 2:
                        raise ValueError("Use [x, y] callout positions")
                    points.append([number(v, 0, 1) for v in point])
                output.append(dict(start=start, end=start + count / fps, label=label, points=points))
    return inserts, graphics


def stamp(seconds):
    t = round(seconds * 100)
    return f"{t // 360000}:{t // 6000 % 60:02}:{t // 100 % 60:02}.{t % 100:02}"


def write_ass(path, graphics, width, height):
    """Render a two-keyframe ring and a readable label, independent of the A-roll cut."""
    size = round(min(width, height) * 0.043)
    lines = [
        "[Script Info]",
        "ScriptType: v4.00+",
        f"PlayResX: {width}",
        f"PlayResY: {height}",
        "[V4+ Styles]",
        "Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding",
        f"Style: Note,DejaVu Sans,{size},&H00FFFFFF,&H00FFFFFF,&H00101010,&H80000000,0,0,0,0,100,100,0,0,1,3,1,5,0,0,0,1",
        "[Events]",
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
    ]
    for cue in graphics:
        prefix = f"Dialogue: 0,{stamp(cue['start'])},{stamp(cue['end'])},Note,,0,0,0,,"
        xy = [(round(x * width), round(y * height)) for x, y in cue["points"]]
        fade = min(130, round((cue["end"] - cue["start"]) * 250))

        def move(a, b, fade=fade):
            return rf"\move({a[0]},{a[1]},{b[0]},{b[1]})\fad({fade},{fade})"

        lines.append(prefix + "{" + move(*xy) + r"\fs124\bord2\fscx65\fscy65\t(0,220,\fscx100\fscy100)}○")
        dy = 74 if min(y for x, y in xy) < 110 else -74
        margin = min(width // 2, round(size * (len(cue["label"]) + 2) / 2))
        coords = [(min(width - margin, max(margin, x)), min(height - 40, max(40, y + dy))) for x, y in xy]
        lines.append(prefix + "{" + move(*coords) + "}" + cue["label"])
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
