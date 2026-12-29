import argparse
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import cut_review
import run_pipeline
import editorial


class DirectionTests(unittest.TestCase):
    def test_light_floor_and_dark_stage(self):
        for level, expected in [(215, True), (25, False)]:
            image = np.full((90, 160, 3), level, np.uint8)
            result = cut_review.title_space([(image, [])])
            self.assertEqual(result["dark_ink"], expected)
            self.assertFalse(result["backing"])
            html = run_pipeline.build_editorial_lower_third_html(
                "Floorwork", "", 2, 1920, 1080, layout=result
            )
            self.assertIn("#161616" if expected else "#fffefa", html)

    def test_moving_face_and_captions(self):
        image = np.zeros((90, 160, 3), np.uint8)
        layout = cut_review.title_space([(image, []), (image, [(0, 0.1, 0.3, 0.2)])], captions=True)
        self.assertEqual(layout["position"], "top-right")
        self.assertFalse(layout["face_risk"])

    def test_vertical_risk_is_visible(self):
        layout = cut_review.title_space([(np.zeros((160, 90, 3), np.uint8), [(0, 0, 1, 1)])], True, True)
        self.assertTrue(layout["face_risk"])

    def test_similar_views_flagged_without_deleting(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            shots = []
            for i, level in enumerate([220, 0, 214]):
                name = f"{i}.jpg"
                strip = np.full((90, 162), level, np.uint8)
                if i == 2:
                    strip[:, :54] = 100
                cv2.imwrite(str(root / name), strip)
                shots.append(dict(preview=name))
            warnings = cut_review.repeated_views(shots, root)
            self.assertEqual(len(shots), 3)
            self.assertEqual(len(warnings), 1)
            self.assertIn("1 and 3", warnings[0])

    def test_caption_validation(self):
        parser = Mock()
        parser.error.side_effect = ValueError
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "speech.srt"
            cue = "1\n00:00:00,000 --> 00:00:02,000\nThe first sample."
            path.write_text(cue)
            run_pipeline.validate_captions(path, 2, parser)
            for content in ("", cue + "<b>", cue + "\n\n" + cue, cue.replace("02,000", "03,000")):
                path.write_text(content)
                with self.assertRaises(ValueError):
                    run_pipeline.validate_captions(path, 2, parser)

    def test_single_take_and_explicit_limit(self):
        clip = dict(name="a.mp4", path="a.mp4", duration_s=9, has_audio=True)
        for cap, expected in [(None, 9), (4, 4)]:
            args = argparse.Namespace(
                fps=24, preferences=None, story=None, cutlist=None, max_duration=cap, fx="none"
            )
            _, duration = editorial.plan_shots([clip], args, {}, 3)
            self.assertEqual(duration, expected)

    def test_interviews_preserve_source_color(self):
        for style in ("editorial-talking-head", "podcast-vertical-clip"):
            self.assertEqual(editorial.load_card(style)["pipeline_flags"]["lut-preset"], "none")
