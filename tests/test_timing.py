"""Regression cases for speech cuts and editable timeline exports."""

import argparse
import json
import sys
import tempfile
import unittest
from fractions import Fraction
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import editorial as ed
import export_otio as export
import rough_cut_paper_edit as rough


def smpte_frames(stamp, rate=24):
    hour, minute, second, frame = map(int, stamp.split(":"))
    return (((hour - 1) * 60 + minute) * 60 + second) * rate + frame


def seconds(element, attr):
    return Fraction(element.get(attr).removesuffix("s"))


class TimingTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        self.source = self.folder / "answer.mp4"
        self.clip = dict(
            path=str(self.source),
            name=self.source.name,
            duration_s=12.5,
            has_audio=True,
        )

    def plan(self, *, story=None, cutlist=None, style=None, fps=24, cap=None):
        args = argparse.Namespace(
            story=None,
            cutlist=None,
            preferences=None,
            fps=fps,
            fx="auto",
            max_duration=cap,
        )
        for key, spec in (("story", story), ("cutlist", cutlist)):
            if spec is not None:
                path = self.folder / (key + ".json")
                path.write_text(json.dumps(spec), encoding="utf-8")
                setattr(args, key, path)
        return ed.plan_shots([self.clip], args, ed.load_card(style), 3)

    def paper(self, spans, fps=24, cut=()):
        rows = [
            dict(
                id=i,
                start_s=start,
                end_s=end,
                duration_s=round(end - start, 4),
                text=f"Speaker {i}",
                speaker=f"S{i}",
                status="KEEP",
                reason="clean_delivery",
            )
            for i, (start, end) in enumerate(spans, 1)
        ]
        rough.collapse_retakes(rows, mode="off", cut=cut)
        rough.retain_pauses(rows, 12.5, [])
        return rough.build_outputs(rows, str(self.source), fps, 1920, 1080, 12.5)

    def test_dialogue_keeps_remaining_source_until_explicitly_trimmed(self):
        shot = dict(clip=self.source.name, role="dialogue", why="Hear the entire answer.")
        for style in (
            "editorial-talking-head",
            "podcast-vertical-clip",
            "room-tone",
            "field-test",
            None,
        ):
            with self.subTest(style=style):
                segments, total = self.plan(story={"shots": [shot]}, style=style)
                self.assertEqual(total, 12.5)
                self.assertEqual(segments[0]["fx"], [])
                self.assertEqual(
                    self.plan(story={"shots": [{**shot, "in": 1.5}]}, style=style)[1],
                    11,
                )
                self.assertEqual(
                    self.plan(story={"shots": [{**shot, "seconds": 2}]}, style=style)[1],
                    2,
                )
        with self.assertRaises(ValueError):
            self.plan(story={"shots": [shot]}, cap=4)

    def test_two_speakers_one_source_interval(self):
        md, doc, _ = self.paper([(0, 2), (1.5, 3.5)])
        shots, total = self.plan(cutlist=doc)
        self.assertEqual(total, 3.5)
        self.assertEqual(len(shots), 1)
        self.assertEqual(doc["tracks"]["V1_A_ROLL"][0]["beats"], [1, 2])
        self.assertEqual(doc["tracks"]["A1_DIALOGUE"][0]["duration_s"], 3.5)
        self.assertEqual(doc["decisions"][1]["timeline_in_s"], 1.5)
        self.assertIn("Speaker 1", md)
        self.assertIn("Speaker 2", md)
        self.assertIn("overlap", md.lower())
        self.assertTrue(any(m["color"] == "YELLOW" for m in doc["markers"]))

    def test_nested_chained_and_omitted_speech(self):
        _, doc, _ = self.paper([(0, 2), (0.5, 1), (1.8, 3), (2.8, 4), (3.9, 5), (5, 6)], cut=[5])
        shots, total = self.plan(cutlist=doc)
        self.assertEqual(total, 5)
        self.assertEqual([s["source_in_s"] for s in shots], [0, 5])
        self.assertEqual(doc["tracks"]["V1_A_ROLL"][0]["beats"], [1, 2, 3, 4])
        self.assertEqual(doc["summary"]["kept_beats"], 5)

    def test_repeated_story_windows_stay_intentional(self):
        shot = dict(clip=self.source.name, role="proof", why="Second look.", seconds=2)
        shots, total = self.plan(story={"shots": [shot, shot]})
        self.assertEqual((len(shots), total), (2, 4))

    def test_older_paper_edit_plays_shared_audio_once(self):
        old = {
            "decisions": [],
            "tracks": {
                "V1_A_ROLL": [
                    dict(media_path=str(self.source), source_in_s=t, duration_s=2, beat=i)
                    for i, t in enumerate([0, 1.5], 1)
                ]
            },
        }
        shots, total = self.plan(cutlist=old)
        self.assertEqual((len(shots), total), (1, 3.5))
        self.assertIn("1, 2", shots[0]["selection_reason"])

    def test_audio_and_markers_anchor_to_the_correct_source_position(self):
        _, doc, _ = self.paper([(0, 1), (7, 9)])
        doc["markers"] = [{"time_s": 1.5, "name": "Check this"}]
        xml = ET.fromstring(export.build_fcpxml(doc))
        parent = xml.findall(".//spine/asset-clip")[1]
        sound = parent.find("asset-clip")
        self.assertEqual(parent.get("srcEnable"), "video")
        self.assertEqual(sound.get("srcEnable"), "audio")
        self.assertEqual(seconds(sound, "offset"), 7)
        self.assertEqual(seconds(parent.find("marker"), "start"), 7.5)

    def test_short_mix_still_reports_lra_and_rejects_clipping(self):
        import mix_listen_qa

        levels = dict(integrated_lufs=-14, true_peak_dbtp=-2, lra_lu=0.8)

        def verdict(duration, clipped=0):
            spectrum = dict(duration_s=duration, clipped_samples=clipped)
            return mix_listen_qa.evaluate_checks(levels, spectrum, {}, -14, -1.5)[0]

        self.assertEqual(verdict(3.5), "WARN")
        self.assertEqual(verdict(3.5, 100), "FAIL")
        self.assertEqual(verdict(60), "WARN")
        self.assertEqual(verdict(60, 100), "FAIL")
        flat = dict(duration_s=60, clipped_samples=0, crest_db=2.8)
        self.assertEqual(mix_listen_qa.evaluate_checks(levels, flat, {}, -14, -1.5)[0], "FAIL")

    def test_twenty_short_cuts_agree_in_all_formats(self):
        spans = [(round(i * 0.51, 3), round(i * 0.51 + 0.48, 3)) for i in range(20)]
        _, doc, edl = self.paper(spans)
        shots, total = self.plan(cutlist=doc)
        self.assertEqual(round(total * 24), 230)
        boundaries = [round(i * 0.48 * 24) for i in range(21)]
        expected = list(zip(boundaries, boundaries[1:]))
        for e in (edl, export.build_edl(doc)):
            records = [
                tuple(map(smpte_frames, row.split()[-2:])) for row in e.splitlines() if row[:1].isdigit()
            ]
            self.assertEqual(records, expected)
        self.assertEqual([round(s["timeline_in_s"] * 24) for s in shots], boundaries[:-1])
        otio = export.build_otio_dict(doc)
        track = otio["tracks"]["children"][0]["children"]
        self.assertEqual(
            [c["source_range"]["duration"]["value"] for c in track],
            [b - a for a, b in expected],
        )
        xml = ET.fromstring(export.build_fcpxml(doc))
        self.assertEqual(seconds(xml.find(".//sequence"), "duration") * 24, 230)
        edits = xml.findall(".//spine/asset-clip")
        self.assertEqual(
            [(seconds(x, "offset") * 24, seconds(x, "duration") * 24) for x in edits],
            [(a, b - a) for a, b in expected],
        )

    def test_fractional_rate_and_explicit_story_windows(self):
        row = dict(clip=self.source.name, role="proof", why="Compare.", seconds=0.48)
        for fps in (23.976, 24, 29.97, 30, 60):
            plan, _ = self.plan(story={"shots": [row] * 100}, fps=fps)
            self.assertEqual(sum(round(s["duration_s"] * fps) for s in plan), round(48 * fps))

    def test_per_file_lengths_are_independent_of_sequence_length(self):
        ranges = [
            dict(
                media_path="portrait.mp4",
                source_in_s=0,
                duration_s=5,
                timeline_in_s=0,
                source_duration_s=12.5,
            ),
            dict(
                media_path="portrait.mp4",
                source_in_s=7,
                duration_s=2.5,
                timeline_in_s=5,
                source_duration_s=12.5,
            ),
        ]
        plan = {
            "fps": 24,
            "tracks": {
                "V1_A_ROLL": ranges,
                "V3_GRAPHICS": [
                    dict(
                        media_path="title.mov",
                        source_in_s=0,
                        duration_s=2,
                        timeline_in_s=1,
                        has_audio=False,
                    )
                ],
            },
        }
        xml = ET.fromstring(export.build_fcpxml(plan))
        assets = {a.get("name"): a for a in xml.findall(".//asset")}
        self.assertEqual(seconds(xml.find(".//sequence"), "duration"), 7.5)
        self.assertEqual(seconds(assets["portrait.mp4"], "duration"), 12.5)
        self.assertEqual(seconds(assets["title.mov"], "duration"), 2)
        self.assertEqual(assets["title.mov"].get("hasAudio"), "0")
        for clip in ranges:
            del clip["source_duration_s"]
        xml = ET.fromstring(export.build_fcpxml(plan))
        self.assertEqual(seconds(xml.find(".//asset[@name='portrait.mp4']"), "duration"), 9.5)
