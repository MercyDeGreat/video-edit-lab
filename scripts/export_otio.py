#!/usr/bin/env python3
"""
Video Edit Lab: Multi-Format NLE Timeline Exporter (export_otio.py)

Compiles a Video Edit Lab JSON edit plan into frame-accurate, editable timelines:
  - OpenTimelineIO (.otio)  [native Timeline.1 schema or opentimelineio library]
  - Final Cut Pro / DaVinci Resolve FCPXML v1.10 (.fcpxml)
  - CMX 3600 EDL (.edl) with SMPTE timecodes and editorial marker comments

Enforces studio 7-track discipline:
  Video: V1_A_ROLL, V2_B_ROLL, V3_GRAPHICS
  Audio: A1_DIALOGUE, A3_FOLEY_SFX, A5_AMBIENCE, A7_MUSIC

Color-coded markers:
  BLUE   = Musical beat / downbeat
  RED    = Drop / climax / pre-drop silence notch
  GREEN  = Hook boundary / act transition
  YELLOW = Human review / alternate take flag

Author: Video Edit Lab (@MercyDeGreat)
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import xml.etree.ElementTree as ET
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, List, Tuple
from urllib.parse import quote


STANDARD_TRACKS = [
    ("V1_A_ROLL", "Video"),
    ("V2_B_ROLL", "Video"),
    ("V3_GRAPHICS", "Video"),
    ("A1_DIALOGUE", "Audio"),
    ("A3_FOLEY_SFX", "Audio"),
    ("A5_AMBIENCE", "Audio"),
    ("A7_MUSIC", "Audio"),
]

VALID_MARKER_COLORS = {"BLUE", "RED", "GREEN", "YELLOW"}


def seconds_to_frames(seconds: float, fps: float) -> int:
    return int(round(seconds * fps))


def frames_to_smpte(frames: int, fps: float, start_hour: int = 1) -> str:
    rate = max(1, int(round(fps)))
    total_frames = max(0, int(frames)) + start_hour * 3600 * rate
    ff = total_frames % rate
    total_secs = total_frames // rate
    ss = total_secs % 60
    total_mins = total_secs // 60
    mm = total_mins % 60
    hh = (total_mins // 60) % 24
    return f"{hh:02d}:{mm:02d}:{ss:02d}:{ff:02d}"


def frames_to_fcpxml_time(frames: int, fps: float) -> str:
    if frames == 0:
        return "0s"
    if abs(fps - 23.976) < 0.01:
        num = frames * 1001
        den = 24000
    elif abs(fps - 29.97) < 0.01:
        num = frames * 1001
        den = 30000
    else:
        rate = int(round(fps))
        num = frames
        den = rate
    frac = Fraction(num, den)
    return f"{frac.numerator}/{frac.denominator}s"


def to_file_uri(media_path: str) -> str:
    if media_path.startswith("file://"):
        return media_path
    p = Path(media_path)
    if p.is_absolute():
        return "file://" + quote(str(p))
    return "file://" + quote(str(p.resolve()))


def sanitize_reel(name: str) -> str:
    clean = re.sub(r"[^A-Za-z0-9_]", "", name.upper())
    return (clean[:8] or "AX").ljust(8)


def build_demo_plan() -> Dict[str, Any]:
    return {
        "timeline_name": "VEL_Demo_Launch_Cut_24fps",
        "fps": 24.0,
        "width": 1920,
        "height": 1080,
        "tracks": {
            "V1_A_ROLL": [
                {
                    "name": "Hook_Talking_Head_A01",
                    "media_path": "/workspace/major_skills_v3_ba/08_talking-head-jcut-clean-captions.mp4",
                    "source_in_s": 0.0,
                    "duration_s": 3.0,
                    "timeline_in_s": 0.0,
                },
                {
                    "name": "Core_Demo_A02",
                    "media_path": "/workspace/major_skills_v3_ba/01_3d-ui-camera-choreography-promo.mp4",
                    "source_in_s": 2.0,
                    "duration_s": 4.5,
                    "timeline_in_s": 3.0,
                },
                {
                    "name": "Velocity_Payoff_A03",
                    "media_path": "/workspace/major_skills_v3_ba/03_beat-sync-velocity-hit-frames.mp4",
                    "source_in_s": 1.0,
                    "duration_s": 5.0,
                    "timeline_in_s": 7.5,
                },
            ],
            "V2_B_ROLL": [
                {
                    "name": "UI_Zoom_Insert_B01",
                    "media_path": "/workspace/major_skills_v3_ba/01_3d-ui-camera-choreography-promo.mp4",
                    "source_in_s": 6.5,
                    "duration_s": 2.5,
                    "timeline_in_s": 4.0,
                }
            ],
            "V3_GRAPHICS": [
                {
                    "name": "Kinetic_Title_Card_G01",
                    "media_path": "/workspace/major_skills_v3_ba/05_kinetic-type-depth-masking.mp4",
                    "source_in_s": 6.0,
                    "duration_s": 2.0,
                    "timeline_in_s": 7.5,
                }
            ],
            "A1_DIALOGUE": [
                {
                    "name": "VO_Hook_Clean",
                    "media_path": "/workspace/major_skills_v3_ba/08_talking-head-jcut-clean-captions.mp4",
                    "source_in_s": 0.0,
                    "duration_s": 3.0,
                    "timeline_in_s": 0.0,
                }
            ],
            "A3_FOLEY_SFX": [
                {
                    "name": "UI_Click_Select",
                    "media_path": "/workspace/sound_library_100/02_ui_mechanical_clicks/ui_mouse_click.wav",
                    "source_in_s": 0.0,
                    "duration_s": 0.5,
                    "timeline_in_s": 3.0,
                },
                {
                    "name": "Sub_Drop_Impact",
                    "media_path": "/workspace/sound_library_100/05_impacts_subdrops_risers/cinema_boom.wav",
                    "source_in_s": 0.0,
                    "duration_s": 1.5,
                    "timeline_in_s": 7.5,
                },
            ],
            "A5_AMBIENCE": [
                {
                    "name": "Studio_Room_Tone_Bed",
                    "media_path": "/workspace/sound_library_100/07_location_ambiences/office_room_tone.wav",
                    "source_in_s": 0.0,
                    "duration_s": 12.5,
                    "timeline_in_s": 0.0,
                }
            ],
            "A7_MUSIC": [
                {
                    "name": "Music_Bed_PreDrop",
                    "media_path": "/workspace/sound_library_100/01_music_beds/deep_urban.mp3",
                    "source_in_s": 0.0,
                    "duration_s": 7.25,
                    "timeline_in_s": 0.0,
                },
                {
                    "name": "Music_Bed_Drop_Payoff",
                    "media_path": "/workspace/sound_library_100/01_music_beds/deep_urban.mp3",
                    "source_in_s": 7.5,
                    "duration_s": 5.0,
                    "timeline_in_s": 7.5,
                },
            ],
        },
        "markers": [
            {"time_s": 0.0, "color": "GREEN", "name": "Hook Start", "comment": "0-3s visual proof"},
            {"time_s": 3.0, "color": "GREEN", "name": "Act 2 UI Reveal", "comment": "Transition to 3D UI"},
            {"time_s": 5.0, "color": "BLUE", "name": "Beat Downbeat", "comment": "8th-note beat lock"},
            {"time_s": 7.25, "color": "RED", "name": "Pre-Drop Silence Notch", "comment": "250 ms silence notch before drop"},
            {"time_s": 7.5, "color": "RED", "name": "Main Beat Drop", "comment": "Sub-drop + kinetic title"},
            {"time_s": 11.0, "color": "YELLOW", "name": "Client Review Check", "comment": "Verify end-card safe zone"},
        ],
    }


def rational_time_obj(frames: int, fps: float) -> Dict[str, Any]:
    return {"OTIO_SCHEMA": "RationalTime.1", "rate": float(fps), "value": float(frames)}


def time_range_obj(start_frames: int, duration_frames: int, fps: float) -> Dict[str, Any]:
    return {
        "OTIO_SCHEMA": "TimeRange.1",
        "start_time": rational_time_obj(start_frames, fps),
        "duration": rational_time_obj(duration_frames, fps),
    }


def build_otio_dict(plan: Dict[str, Any]) -> Dict[str, Any]:
    fps = float(plan.get("fps", 24.0))
    timeline_name = plan.get("timeline_name", "VideoEditLab_Timeline")
    tracks_in = plan.get("tracks", {})
    markers_in = plan.get("markers", [])

    otio_tracks: List[Dict[str, Any]] = []
    for track_name, kind in STANDARD_TRACKS:
        clips = sorted(tracks_in.get(track_name, []), key=lambda c: float(c.get("timeline_in_s", 0.0)))
        children: List[Dict[str, Any]] = []
        cursor_frames = 0
        for clip in clips:
            tl_in = seconds_to_frames(float(clip.get("timeline_in_s", cursor_frames / fps)), fps)
            dur = max(1, seconds_to_frames(float(clip.get("duration_s", 1.0)), fps))
            src_in = max(0, seconds_to_frames(float(clip.get("source_in_s", 0.0)), fps))

            if tl_in > cursor_frames:
                gap_dur = tl_in - cursor_frames
                children.append({
                    "OTIO_SCHEMA": "Gap.1",
                    "name": "",
                    "source_range": time_range_obj(0, gap_dur, fps),
                    "effects": [],
                    "markers": [],
                    "metadata": {},
                })
                cursor_frames = tl_in

            media_path = clip.get("media_path", "")
            children.append({
                "OTIO_SCHEMA": "Clip.2",
                "name": clip.get("name", Path(media_path).stem or "Clip"),
                "source_range": time_range_obj(src_in, dur, fps),
                "media_references": {
                    "DEFAULT_MEDIA": {
                        "OTIO_SCHEMA": "ExternalReference.1",
                        "name": Path(media_path).name,
                        "target_url": to_file_uri(media_path) if media_path else "",
                        "available_range": time_range_obj(0, src_in + dur, fps),
                        "metadata": {"source_path": media_path},
                    }
                },
                "active_media_reference_key": "DEFAULT_MEDIA",
                "effects": [],
                "markers": [],
                "metadata": {},
            })
            cursor_frames = max(cursor_frames, tl_in + dur)

        otio_tracks.append({
            "OTIO_SCHEMA": "Track.1",
            "name": track_name,
            "kind": kind,
            "children": children,
            "effects": [],
            "markers": [],
            "metadata": {},
        })

    otio_markers: List[Dict[str, Any]] = []
    for m in markers_in:
        color = str(m.get("color", "BLUE")).upper()
        if color not in VALID_MARKER_COLORS:
            color = "BLUE"
        m_frame = seconds_to_frames(float(m.get("time_s", 0.0)), fps)
        otio_markers.append({
            "OTIO_SCHEMA": "Marker.2",
            "name": m.get("name", "Marker"),
            "color": color,
            "marked_range": time_range_obj(m_frame, 1, fps),
            "comment": m.get("comment", ""),
            "metadata": {},
        })

    return {
        "OTIO_SCHEMA": "Timeline.1",
        "name": timeline_name,
        "global_start_time": rational_time_obj(seconds_to_frames(3600.0, fps), fps),
        "tracks": {
            "OTIO_SCHEMA": "Stack.1",
            "name": "tracks",
            "children": otio_tracks,
            "effects": [],
            "markers": otio_markers,
            "metadata": {},
        },
        "metadata": {
            "generator": "video-edit-lab/export_otio.py",
            "width": int(plan.get("width", 1920)),
            "height": int(plan.get("height", 1080)),
            "fps": fps,
        },
    }


def validate_otio_dict(doc: Dict[str, Any]) -> None:
    if doc.get("OTIO_SCHEMA") != "Timeline.1":
        raise ValueError("Invalid OTIO root schema.")
    tracks = doc.get("tracks", {}).get("children", [])
    if len(tracks) != len(STANDARD_TRACKS):
        raise ValueError(f"Expected {len(STANDARD_TRACKS)} studio tracks, got {len(tracks)}.")


def build_fcpxml(plan: Dict[str, Any]) -> str:
    fps = float(plan.get("fps", 24.0))
    width = int(plan.get("width", 1920))
    height = int(plan.get("height", 1080))
    timeline_name = plan.get("timeline_name", "VideoEditLab_Timeline")
    tracks_in = plan.get("tracks", {})
    markers_in = plan.get("markers", [])

    media_ids: Dict[str, str] = {}
    asset_counter = 2
    max_end_frames = 1
    for track_name, _ in STANDARD_TRACKS:
        for clip in tracks_in.get(track_name, []):
            mp = clip.get("media_path", "")
            if mp and mp not in media_ids:
                media_ids[mp] = f"r{asset_counter}"
                asset_counter += 1
            end_f = seconds_to_frames(float(clip.get("timeline_in_s", 0.0)) + float(clip.get("duration_s", 0.0)), fps)
            max_end_frames = max(max_end_frames, end_f)

    root = ET.Element("fcpxml", {"version": "1.10"})
    resources = ET.SubElement(root, "resources")
    ET.SubElement(
        resources,
        "format",
        {
            "id": "r1",
            "name": f"FFVideoFormat{height}p{int(round(fps))}",
            "frameDuration": frames_to_fcpxml_time(1, fps),
            "width": str(width),
            "height": str(height),
        },
    )
    for mp, rid in media_ids.items():
        asset_el = ET.SubElement(
            resources,
            "asset",
            {
                "id": rid,
                "name": Path(mp).name,
                "start": "0s",
                "duration": frames_to_fcpxml_time(max_end_frames, fps),
                "hasVideo": "1" if Path(mp).suffix.lower() in (".mp4", ".mov", ".mkv", ".mxf") else "0",
                "hasAudio": "1",
            },
        )
        ET.SubElement(asset_el, "media-rep", {"kind": "original-media", "src": to_file_uri(mp)})

    library = ET.SubElement(root, "library")
    event = ET.SubElement(library, "event", {"name": "Video Edit Lab Exports"})
    project = ET.SubElement(event, "project", {"name": timeline_name})
    sequence = ET.SubElement(
        project,
        "sequence",
        {
            "format": "r1",
            "duration": frames_to_fcpxml_time(max_end_frames, fps),
            "tcStart": "3600s",
            "tcFormat": "NDF",
        },
    )
    spine = ET.SubElement(sequence, "spine")

    v1_clips = sorted(tracks_in.get("V1_A_ROLL", []), key=lambda c: float(c.get("timeline_in_s", 0.0)))
    cursor = 0
    spine_elements: List[Tuple[int, int, ET.Element]] = []
    for clip in v1_clips:
        tl_in = seconds_to_frames(float(clip.get("timeline_in_s", cursor / fps)), fps)
        dur = max(1, seconds_to_frames(float(clip.get("duration_s", 1.0)), fps))
        src_in = max(0, seconds_to_frames(float(clip.get("source_in_s", 0.0)), fps))
        if tl_in > cursor:
            gap_el = ET.SubElement(
                spine,
                "gap",
                {
                    "name": "Gap",
                    "offset": frames_to_fcpxml_time(cursor, fps),
                    "start": "0s",
                    "duration": frames_to_fcpxml_time(tl_in - cursor, fps),
                },
            )
            spine_elements.append((cursor, tl_in, gap_el))
            cursor = tl_in

        rid = media_ids.get(clip.get("media_path", ""), "r1")
        clip_el = ET.SubElement(
            spine,
            "asset-clip",
            {
                "ref": rid,
                "name": clip.get("name", "Clip"),
                "offset": frames_to_fcpxml_time(tl_in, fps),
                "start": frames_to_fcpxml_time(src_in, fps),
                "duration": frames_to_fcpxml_time(dur, fps),
            },
        )
        spine_elements.append((tl_in, tl_in + dur, clip_el))
        cursor = tl_in + dur

    if not spine_elements:
        gap_el = ET.SubElement(
            spine,
            "gap",
            {"name": "BaseGap", "offset": "0s", "start": "0s", "duration": frames_to_fcpxml_time(max_end_frames, fps)},
        )
        spine_elements.append((0, max_end_frames, gap_el))

    lane_map = {
        "V2_B_ROLL": "1",
        "V3_GRAPHICS": "2",
        "A1_DIALOGUE": "-1",
        "A3_FOLEY_SFX": "-2",
        "A5_AMBIENCE": "-3",
        "A7_MUSIC": "-4",
    }
    anchor_el = spine_elements[0][2]
    for track_name, lane in lane_map.items():
        for clip in tracks_in.get(track_name, []):
            tl_in = seconds_to_frames(float(clip.get("timeline_in_s", 0.0)), fps)
            dur = max(1, seconds_to_frames(float(clip.get("duration_s", 1.0)), fps))
            src_in = max(0, seconds_to_frames(float(clip.get("source_in_s", 0.0)), fps))
            rid = media_ids.get(clip.get("media_path", ""), "r1")
            ET.SubElement(
                anchor_el,
                "asset-clip",
                {
                    "ref": rid,
                    "lane": lane,
                    "name": f"{track_name}:{clip.get('name', 'Clip')}",
                    "offset": frames_to_fcpxml_time(tl_in, fps),
                    "start": frames_to_fcpxml_time(src_in, fps),
                    "duration": frames_to_fcpxml_time(dur, fps),
                },
            )

    for m in markers_in:
        m_frame = seconds_to_frames(float(m.get("time_s", 0.0)), fps)
        ET.SubElement(
            anchor_el,
            "marker",
            {
                "start": frames_to_fcpxml_time(m_frame, fps),
                "duration": frames_to_fcpxml_time(1, fps),
                "value": f"[{str(m.get('color', 'BLUE')).upper()}] {m.get('name', 'Marker')}",
                "note": m.get("comment", ""),
            },
        )

    ET.indent(root, space="  ")
    xml_body = ET.tostring(root, encoding="unicode")
    full_xml = '<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE fcpxml>\n' + xml_body + "\n"
    ET.fromstring(xml_body)
    return full_xml


def build_edl(plan: Dict[str, Any]) -> str:
    fps = float(plan.get("fps", 24.0))
    timeline_name = plan.get("timeline_name", "VideoEditLab_Timeline")
    tracks_in = plan.get("tracks", {})
    markers_in = plan.get("markers", [])

    lines = [
        f"TITLE: {timeline_name}",
        "FCM: NON-DROP FRAME",
        "",
    ]

    v1_clips = sorted(tracks_in.get("V1_A_ROLL", []), key=lambda c: float(c.get("timeline_in_s", 0.0)))
    for idx, clip in enumerate(v1_clips, start=1):
        src_in = seconds_to_frames(float(clip.get("source_in_s", 0.0)), fps)
        dur = max(1, seconds_to_frames(float(clip.get("duration_s", 1.0)), fps))
        rec_in = seconds_to_frames(float(clip.get("timeline_in_s", 0.0)), fps)
        reel = sanitize_reel(clip.get("reel", clip.get("name", f"R{idx:03d}")))
        lines.append(
            f"{idx:03d}  {reel} V     C        "
            f"{frames_to_smpte(src_in, fps, start_hour=0)} {frames_to_smpte(src_in + dur, fps, start_hour=0)} "
            f"{frames_to_smpte(rec_in, fps, start_hour=1)} {frames_to_smpte(rec_in + dur, fps, start_hour=1)}"
        )
        lines.append(f"* FROM CLIP NAME: {clip.get('name', 'Clip')}")
        if clip.get("media_path"):
            lines.append(f"* SOURCE FILE: {Path(clip['media_path']).name}")
        lines.append("")

    if markers_in:
        lines.append("* EDITORIAL MARKERS")
        for m in markers_in:
            m_frame = seconds_to_frames(float(m.get("time_s", 0.0)), fps)
            color = str(m.get("color", "BLUE")).upper()
            lines.append(
                f"* LOC: {frames_to_smpte(m_frame, fps, start_hour=1)} {color:<7} {m.get('name', 'Marker')} | {m.get('comment', '')}"
            )
        lines.append("")

    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Compile a Video Edit Lab JSON edit plan into .otio, .fcpxml, and .edl.")
    parser.add_argument("--input", help="Path to Video Edit Lab JSON edit plan")
    parser.add_argument("--demo", action="store_true", help="Generate a sample 7-track timeline JSON and export it")
    parser.add_argument("--out-dir", default="./exports", help="Output directory (default: ./exports)")
    parser.add_argument("--formats", default="otio,fcpxml,edl", help="Comma-separated formats: otio,fcpxml,edl")
    args = parser.parse_args()

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    if args.demo:
        plan = build_demo_plan()
        demo_json = out_dir / "demo_plan.json"
        demo_json.write_text(json.dumps(plan, indent=2), encoding="utf-8")
        print(f"[export_otio] Wrote demo edit plan: {demo_json}")
    elif args.input:
        plan_path = Path(args.input)
        if not plan_path.exists():
            print(f"ERROR: Plan JSON not found: {plan_path}", file=sys.stderr)
            return 1
        plan = json.loads(plan_path.read_text(encoding="utf-8"))
    else:
        print("ERROR: Provide --input plan.json or --demo.", file=sys.stderr)
        return 1

    base_name = re.sub(r"[^A-Za-z0-9_-]+", "_", plan.get("timeline_name", "timeline"))
    requested = [f.strip().lower() for f in args.formats.split(",") if f.strip()]

    if "otio" in requested:
        otio_doc = build_otio_dict(plan)
        validate_otio_dict(otio_doc)
        otio_path = out_dir / f"{base_name}.otio"
        otio_path.write_text(json.dumps(otio_doc, indent=2), encoding="utf-8")
        print(f"[export_otio] Exported & validated OTIO   : {otio_path} ({len(otio_doc['tracks']['children'])} tracks)")

    if "fcpxml" in requested:
        xml_text = build_fcpxml(plan)
        xml_path = out_dir / f"{base_name}.fcpxml"
        xml_path.write_text(xml_text, encoding="utf-8")
        print(f"[export_otio] Exported & validated FCPXML : {xml_path}")

    if "edl" in requested:
        edl_text = build_edl(plan)
        edl_path = out_dir / f"{base_name}.edl"
        edl_path.write_text(edl_text, encoding="utf-8")
        print(f"[export_otio] Exported CMX 3600 EDL       : {edl_path}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
