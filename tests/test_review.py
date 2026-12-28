"""Regression tests for the same words serving different editorial purposes."""

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "benchmarks")]
import compare_retakes
import cut_review as review
import editorial as ed
import evaluate
import rough_cut_paper_edit as rough


class RepeatedDelivery(unittest.TestCase):
    def test_default_and_optional_cleanup_through_cli(self):
        result = evaluate.check_defaults(ROOT)
        self.assertTrue(result["passed"], result)

    def test_identical_words_do_not_establish_intent(self):
        for line in ("We did it without a budget.", "فعلناها من دون ميزانية على الإطلاق.", "再来一次。"):
            row = compare_retakes.pair({"first": line, "second": line}, "review")
            self.assertEqual(row["status"], "KEEP")
            self.assertEqual(row["review"]["with"], 2)

    def test_cues_never_trigger_deletion(self):
        for line in (
            "Here's what this room sounds like.",
            "Listen to the wind over the water.",
            "The camera test starts right here.",
        ):
            row = compare_retakes.pair({"first": line, "second": line}, "safe")
            self.assertEqual(row["status"], "KEEP")
            self.assertIn("demonstration", row["review"]["reason"])

    def test_intent_blocks_auto_and_preserves_the_setup(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "words.json"
            sample = ed.read_json(evaluate.PAIR)
            for intent in [*rough.INTENT_ROLES, "mistyped"]:
                for row in sample["segments"]:
                    row["text"] = "We did it without a budget."
                sample["segments"][1]["intent"] = intent
                path.write_text(json.dumps(sample))
                if intent == "mistyped":
                    with self.assertRaises(ValueError):
                        rough.load_transcript_segments(path)
                    continue
                rows = rough.load_transcript_segments(path)
                rough.collapse_retakes(rows, mode="safe")
                rough.retain_pauses(rows, 5, [])
                self.assertEqual([s["status"] for s in rows], ["KEEP", "KEEP"])
                self.assertIn(intent, rows[0]["review"]["reason"])
                if intent == "punchline":
                    self.assertEqual(rows[0]["hold_s"], 0.6)
                    self.assertEqual(rows[1]["role"], "payoff")

    def test_cutlist_carries_pair_to_decision_log_and_manual_override(self):
        rows = rough.load_transcript_segments(evaluate.PAIR)
        rough.collapse_retakes(rows)
        _, doc, _ = rough.build_outputs(rows, "voice.mp4", 24, 1920, 1080, 5)
        with tempfile.TemporaryDirectory() as folder:
            cut = Path(folder) / "cut.json"
            cut.write_text(json.dumps(doc))
            selected = ed.shot_requests([{"path": "voice.mp4", "name": "voice.mp4"}], cutlist=cut)
        self.assertEqual(len(selected), 2)
        self.assertIn("Compare beats 1 and 2", selected[0][1]["why"])
        self.assertEqual(selected[0][1]["reviews"][0]["with"], 2)
        rough.collapse_retakes(rows, cut=[2])
        self.assertNotIn("review", rows[0])
        self.assertEqual(rows[1]["status"], "MANUAL_CUT")

    def test_recomputing_review_restores_a_previously_auto_cut_beat(self):
        rows = rough.load_transcript_segments(evaluate.FIXTURE)
        rows[4]["retake_of"] = 4
        rough.collapse_retakes(rows, mode="safe")
        self.assertEqual(rows[3]["status"], "RETAKE_CUT")
        rough.collapse_retakes(rows)
        self.assertTrue(all(row["status"] == "KEEP" for row in rows))
        self.assertEqual(rows[3]["review"]["with"], 5)

    def test_retake_benchmark_scores_both_kinds_of_errors(self):
        scores = compare_retakes.compare()
        self.assertEqual(scores["cases"], 12)
        self.assertEqual(scores["default_cuts"]["unwanted"], [])
        self.assertEqual(scores["review_flags_only"]["missed"], [])
        self.assertNotIn("mic-demo", scores["opt_in_cuts"]["proposed"])
        with self.assertRaises(ValueError):
            compare_retakes.measure([{"case": "one", "remove": False}], {"one": 1})


class ApprovalTests(unittest.TestCase):
    def test_medians_are_role_and_style_specific_with_undo(self):
        with tempfile.TemporaryDirectory() as folder:
            base = Path(folder)
            profile = base / "pace.velprefs.json"
            report = base / "edit_decisions.json"

            def save(*args):
                with patch.object(sys, "argv", ["editorial", "--preferences", str(profile), *args]):
                    ed.feedback()

            for durations in [[1, 2, 9], [3]]:
                shots = [
                    dict(role="detail", duration_s=duration, media_path="/my/file.mp4")
                    for duration in durations
                ]
                shots += [
                    dict(role="dialogue", duration_s=10),
                    dict(role="proof", duration_s=10, protected=True),
                ]
                report.write_text(json.dumps(dict(version=1, style="field-test", shots=shots)))
                save("--approve-edit", str(report))
            self.assertEqual(ed.read_preferences(profile)["pace"], {("field-test", "detail"): 2.5})
            self.assertNotIn("file.mp4", profile.read_text())
            story = base / "story.json"
            row = dict(clip="one.mp4", role="detail", why="Inspect lens.")
            story.write_text(json.dumps(dict(shots=[row, dict(row, seconds=1)])))
            args = argparse.Namespace(
                fps=24, max_duration=None, story=story, cutlist=None, preferences=profile, fx="none"
            )
            clip = dict(name="one.mp4", path="one.mp4", duration_s=5, has_audio=False)

            def durations(style):
                return [s["duration_s"] for s in ed.plan_shots([clip], args, ed.load_card(style), 3)[0]]

            self.assertEqual(durations("field-test"), [2.5, 1])
            self.assertEqual(durations(None), [3, 1])
            save("--undo")
            self.assertEqual(durations("field-test"), [2, 1])
            save("--role", "detail", "--extra-seconds", "0.25")
            self.assertEqual(durations("field-test"), [1.75, 1])

    def test_reject_empty_or_unlabelled_edit(self):
        with self.assertRaises(ValueError):
            ed.approved_pacing({"version": 1, "shots": [dict(role="shot", duration_s=3)]})


class FramingTests(unittest.TestCase):
    def test_single_stationary_face_and_two_separated_faces(self):
        left = (0.05, 0.2, 0.14, 0.3)
        right = (0.76, 0.2, 0.14, 0.3)
        result = review.follow_face(16 / 9, 9 / 16, [[right]] * 3, 2)
        self.assertEqual(result["mode"], "crop")
        self.assertGreater(result["x"], 0.9)
        pair = review.follow_face(16 / 9, 9 / 16, [[left, right]] * 3, 2)
        self.assertEqual(pair["mode"], "fit")

    def test_moving_face_requires_all_three_samples_and_bounded_motion(self):
        detections = [[(x, 0.2, 0.23, 0.4)] for x in [0.22, 0.31, 0.4]]
        follow = review.follow_face(16 / 9, 9 / 16, detections, 2)
        self.assertEqual(follow["mode"], "follow")
        self.assertEqual(follow["offsets"], sorted(follow["offsets"]))
        detections[1] = []
        self.assertEqual(review.follow_face(16 / 9, 9 / 16, detections, 2)["mode"], "fit")

    def test_reframe_visible_object_and_preserve_screen(self):
        clip = {"width": 1920, "height": 1080}
        shot = {"role": "proof"}
        review.plan_framing(shot, clip, 9 / 16, "auto")
        self.assertEqual(shot["framing"]["mode"], "fit")
        shot["focus"] = [0.02, 0.4, 0.14, 0.12]
        review.plan_framing(shot, clip, 9 / 16, "auto")
        self.assertEqual(shot["framing"]["x"], 0)
        shot.update(timeline_in_s=0, duration_s=1)
        ed.direct(shot, "auto", ed.read_preferences(None), -10)
        self.assertEqual(shot["fx"], [])
        with self.assertRaises(ValueError):
            ed.direct(shot, "punch_zoom", ed.read_preferences(None), -10)
        for bad in ([0.1, 0.2, 1, 1], [0, 0, 0, 0.5], [1, 0], [0, 0, float("nan"), 1], None):
            with self.assertRaises(ValueError):
                review.focus_box(bad)

    def test_fallback_without_classifier(self):
        shot = {"role": "dialogue", "duration_s": 2}
        with (
            patch.object(review, "_samples", return_value=[None] * 3),
            patch.object(review, "_face_detector", return_value=None),
        ):
            review.plan_framing(shot, dict(width=1920, height=1080), 9 / 16, "auto")
        self.assertEqual(shot["framing"]["mode"], "fit")


class CutChecks(unittest.TestCase):
    def test_audio_fades_skip_continuous_takes(self):
        shots = [dict(media_path="x", duration_s=1, source_in_s=x) for x in (0, 1, 3)]
        self.assertEqual(review.soften_edges(shots, 0), "")
        self.assertEqual(review.soften_edges(shots, 1), ",afade=t=out:ss=47760:ns=240")
        self.assertEqual(review.soften_edges(shots, 2), ",afade=t=in:ss=0:ns=240")

    @unittest.skipUnless(shutil.which("ffmpeg"), "FFmpeg required")
    def test_rendered_flash_and_click_are_flagged_at_the_right_join(self):
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder)
            master = out / "pulse.mkv"
            subprocess.run(
                [
                    "ffmpeg",
                    "-nostdin",
                    "-v",
                    "error",
                    "-f",
                    "lavfi",
                    "-i",
                    "color=gray:size=192x108:rate=24:duration=2,drawbox=t=fill:color=black:enable='eq(n,24)'",
                    "-f",
                    "lavfi",
                    "-i",
                    "aevalsrc='if(eq(n,48000),0.9,0)':s=48000:d=2",
                    "-c:v",
                    "ffv1",
                    "-c:a",
                    "pcm_s16le",
                    str(master),
                ],
                check=True,
            )
            report = review.inspect_joins(master, [{"duration_s": s} for s in (0.5, 0.5, 1)], 24, out)
            self.assertEqual(report["flagged"], 1)
            row = report["joins"][1]
            self.assertEqual(row["frames"], [22, 23, 24, 25])
            self.assertEqual(len(row["flags"]), 2)
            self.assertTrue((out / row["preview"]).is_file())
            self.assertEqual(ed.read_json(out / "cut_review.json"), report)


class BlindReview(unittest.TestCase):
    def test_count_only_paired_scores_and_report_missing(self):
        import tally

        with tempfile.TemporaryDirectory() as folder:
            sheet = Path(folder) / "scores.csv"
            text = (
                "reviewer,cut,meaning,pacing,clarity,sound,restraint\n"
                "p1,A,5,3,4,2,\np1,B,2,3,4,4,5\np2,B,2,2,2,2,2\n"
            )
            sheet.write_text(text)
            counts = tally.summarize(sheet)["criteria"]
            self.assertEqual(counts["meaning"], dict(A=1, B=0, tied=0, incomplete=1))
            self.assertEqual(counts["sound"]["B"], 1)
            self.assertEqual(counts["pacing"]["tied"], 1)
            self.assertEqual(counts["restraint"]["incomplete"], 2)
            for bad in ("p1,A,3,3,3,3,3\n", "p3,A,0,3,3,3,3\n"):
                sheet.write_text(text + bad)
                with self.assertRaises(ValueError):
                    tally.summarize(sheet)
