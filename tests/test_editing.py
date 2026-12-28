import argparse
import json
import math
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import editorial as ed
import rough_cut_paper_edit as rough
import run_pipeline as pipeline


class TranscriptTests(unittest.TestCase):
    def pair(self, a, b, speaker="A", gap=0.2, **options):
        rows = [
            dict(id=1, start_s=0, end_s=1, text=a, speaker="A", status="KEEP"),
            dict(id=2, start_s=1 + gap, end_s=2 + gap, text=b, speaker=speaker, status="KEEP"),
        ]
        rough.collapse_retakes(rows, **options)
        return rows

    def test_numbers_units_negations_and_scripts_survive(self):
        cases = [
            ("The first mic costs $50.", "The second mic costs $500."),
            ("I would buy it.", "I would not buy it."),
            ("The test took 2 seconds.", "The test took 2 minutes."),
            ("The free plan allows 5 exports.", "The paid plan allows 50 exports."),
            ("This costs €50 per month.", "This costs $50 per month."),
            ("هذه الكاميرا تعمل في الليل", "هذه الكاميرا لا تعمل في الليل"),
            ("A 10 MB file is small.", "A 10 Mb file is small."),
            ("The value fell to -15.", "The value fell to 15."),
        ]
        for a, b in cases:
            with self.subTest(a=a):
                rows = self.pair(a, b)
                self.assertEqual([r["status"] for r in rows], ["KEEP", "KEEP"])
                self.assertIn("review", rows[0])

    def test_same_speaker_exact_take(self):
        line = "Use a microphone on the desk."
        rows = self.pair(line, line, mode="safe")
        self.assertEqual(rows[0]["status"], "KEEP")
        rows[1]["retake_of"] = 1
        rough.collapse_retakes(rows, mode="safe")
        self.assertEqual(rows[0]["status"], "RETAKE_CUT")

    def test_keep_short_unknown_speaker_and_late_repetition(self):
        line = "Use a microphone on the desk."
        for opts in (
            {"speaker": "B"},
            {"speaker": "unknown"},
            {"gap": 4.0},
            {"gap": -0.5},
            {"mode": "review"},
            {"keep": [1]},
            {"mode": "off"},
        ):
            self.assertEqual(self.pair(line, line, **{"mode": "safe", **opts})[0]["status"], "KEEP")
        self.assertEqual(self.pair("No.", "No.", mode="safe")[0]["status"], "KEEP")

    def test_unassigned_speakers_cannot_confirm_a_retake(self):
        for label in (None, "", " ", "UNKNOWN", "Speaker_Unknown", "Unassigned"):
            rows = [
                dict(id=i, start_s=i, end_s=i + 0.8, text="That was the second microphone.",
                     speaker=label, status="KEEP")
                for i in (1, 2)
            ]
            rough.collapse_retakes(rows, mode="safe")
            self.assertEqual([s["status"] for s in rows], ["KEEP", "KEEP"])
        self.assertEqual(rough.speaker_id(0), "0")

    def test_manual_cuts_and_review_pairs_are_auditable(self):
        rows = rough.load_transcript_segments(ROOT / "benchmarks/fixtures/mic-comparison.json")
        rows[4]["retake_of"] = 4
        rough.collapse_retakes(rows, mode="safe", cut=[9])
        md, plan, _ = rough.build_outputs(rows, "mic.mp4", 24, 1920, 1080, 18.9)
        self.assertEqual(plan["summary"]["manual_cuts"], 1)
        self.assertEqual(plan["summary"]["pruned_retakes"], 1)
        reviews = md.split("## Check these lines before cutting")[1].split("## Source decisions")[0]
        self.assertIn("$500.", reviews)
        self.assertIn("$50.", reviews)
        self.assertIn("guest", reviews)

    def test_manual_override_does_not_drop_both(self):
        line = "Use a microphone on the desk."
        a, b = self.pair(line, line, cut=[2], mode="safe")
        self.assertEqual((a["status"], b["status"]), ("KEEP", "MANUAL_CUT"))
        for opts in ({"keep": [1], "cut": [1]}, {"keep": [3]}, {"cut": [1, 2]}):
            with self.assertRaises(ValueError):
                self.pair(line, line, **opts)

    def test_word_speaker_change(self):
        words = [
            {"word": "Sure", "speaker": "A", "start": 0, "end": 0.4},
            {"word": "Sure", "speaker": "B", "start": 0.5, "end": 0.9},
        ]
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "words.json"
            path.write_text(json.dumps(words))
            self.assertEqual([s["speaker"] for s in rough.load_transcript_segments(path)], ["A", "B"])

    def test_pause_never_reintroduces_an_omitted_line(self):
        rows = self.pair("What happened?", "A false start", cut=[2])
        rough.retain_pauses(rows, 3, ["1=10"])
        self.assertEqual(rows[0]["hold_s"], 0.2)
        self.assertEqual(rows[0]["end_s"], 1.2)
        self.assertEqual(rows[0]["role"], "tension")
        with self.assertRaises(ValueError):
            rough.retain_pauses(rows, 3, ["2=1"])

    def test_fixture_and_markers(self):
        rows = rough.load_transcript_segments(ROOT / "benchmarks/fixtures/mic-comparison.json")
        rows[4]["retake_of"] = 4
        rough.collapse_retakes(rows, mode="safe")
        rough.retain_pauses(rows, 18.9, [])
        md, plan, edl = rough.build_outputs(rows, "mic.mp4", 24, 1920, 1080, 18.9)
        self.assertEqual([x["beat"] for x in plan["tracks"]["V1_A_ROLL"]], [1, 2, 3, 5, 6, 7, 8, 9])
        self.assertEqual(plan["review_ids"], [1, 6, 8])
        self.assertIn("$50.", edl)
        self.assertIn("Kept #8 and #9", md)


class Decisions(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.tmp = Path(temp.name)
        self.profile = self.tmp / "test.velprefs.json"
        self.clips = [
            {"path": str(self.tmp / name), "name": name, "duration_s": 7, "has_audio": False}
            for name in ["one.mp4", "two.mp4"]
        ]
        self.args = argparse.Namespace(
            fps=24, max_duration=None, story=None, cutlist=None, preferences=None, fx="auto"
        )

    def shot(self, role="detail", **kw):
        return dict(
            dict(
                role=role,
                duration_s=2,
                timeline_in_s=0,
                source_in_s=0,
                media_path="raw.mp4",
                available_s=5,
                has_audio=False,
                selection_reason="Check the part.",
            ),
            **kw,
        )

    def apply(self, target, motion, prev=-math.inf, mode="auto", prefs=None):
        with patch.object(ed, "motion_sample", return_value=motion):
            ed.direct(target, mode, prefs or ed.read_preferences(None), prev)
        return target["fx"]

    def story(self, shots):
        self.args.story = self.tmp / "story.json"
        self.args.story.write_text(json.dumps({"shots": shots}))

    def feedback(self, *args):
        with patch.object(sys, "argv", ["editorial", "--preferences", str(self.profile), *args]):
            ed.feedback()

    def test_no_positional_pattern(self):
        fast = {"median": 10, "peak": 20, "peak_s": 1}
        for index in range(8):
            self.assertEqual(self.apply(self.shot("action", slot=index), fast), ["velocity_ramp"])
            self.assertEqual(self.apply(self.shot("shot", slot=index), {"median": 0, "peak": 0}), [])

    def test_effect_limits_and_cooldown(self):
        self.assertEqual(self.apply(self.shot(), {"median": 1, "peak": 2}), ["punch_zoom"])
        self.assertEqual(self.apply(self.shot(), {"median": 1, "peak": 2}, prev=-1), [])
        self.assertEqual(self.apply(self.shot(), {"median": 1, "peak": 75}), [])
        self.assertEqual(self.apply(self.shot("action", has_audio=True), {"median": 12, "peak": 15}), [])
        self.assertEqual(self.apply(self.shot("action", available_s=2), {"median": 10, "peak": 18}), [])
        self.assertEqual(self.apply(self.shot(), {}), [])

    def test_no_automatic_effects_over_dialogue_or_proof(self):
        for role in ed.PROTECTED:
            self.assertEqual(self.apply(self.shot(role), {"median": 11, "peak": 14}), [])
        self.assertEqual(self.apply(self.shot("shot", has_audio=True), {"median": 10, "peak": 12}), [])
        self.assertEqual(self.apply(self.shot(), {}, mode="none"), [])

    def test_reject_one_effect_then_undo(self):
        steady = {"median": 1, "peak": 3}
        shot = self.shot()
        self.apply(shot, steady)
        ed.write_decisions(self.tmp, [shot])
        self.feedback("--decisions", str(self.tmp / "edit_decisions.json"), "--reject-shot", "1")
        self.assertEqual(self.apply(self.shot(), steady, prefs=ed.read_preferences(self.profile)), [])
        self.feedback("--undo")
        self.assertEqual(
            self.apply(self.shot(), steady, prefs=ed.read_preferences(self.profile)), ["punch_zoom"]
        )

    def test_invalid_feedback_cannot_overwrite_other_json(self):
        self.profile.write_text('{"other": 1}')
        with self.assertRaises(ValueError):
            self.feedback("--avoid", "punch_zoom")
        self.assertEqual(self.profile.read_text(), '{"other": 1}')

    def test_requested_order_and_duration_precedence(self):
        self.story(
            [
                {"clip": "two.mp4", "role": "payoff", "why": "Show the result."},
                {"clip": "one.mp4", "role": "payoff", "seconds": 1.5, "why": "Replay."},
            ]
        )
        self.feedback("--role", "payoff", "--extra-seconds", "0.75")
        self.args.preferences = self.profile
        plan, length = ed.plan_shots(self.clips, self.args, ed.load_card("field-test"), 3)
        self.assertEqual([s["media_path"] for s in plan], [c["path"] for c in reversed(self.clips)])
        self.assertEqual(round(length * 24), round((2.6 + 0.75) * 24) + 36)
        self.assertEqual(plan[1]["duration_s"], 1.5)

    def test_style_and_source_change_pacing_without_changing_the_brief(self):
        self.story([{"clip": "one.mp4", "role": "reaction", "why": "Keep the pause."}])
        for card, seconds in [("field-test", 1.3), ("room-tone", 3.2)]:
            plan, length = ed.plan_shots(self.clips, self.args, ed.load_card(card), 3)
            self.assertEqual(round(length * 24), round(seconds * 24))
            self.assertEqual(plan[0]["fx"], [])
        self.args.story.write_text("[]")
        with self.assertRaises(ValueError):
            ed.plan_shots(self.clips, self.args, {}, 3)

    def test_story_cannot_introduce_unlisted_media(self):
        for fields in (
            {"clip": "other.mp4"},
            {"in": -1},
            {"in": 6, "seconds": 2},
            {"role": "typo"},
            {"seconds": float("inf")},
            {"why": ""},
            {"badkey": True},
        ):
            self.story([{"clip": "one.mp4", "role": "detail", "why": "Check this.", **fields}])
            with self.assertRaises(ValueError):
                ed.plan_shots(self.clips, self.args, {}, 3)

    def test_no_replay_to_fill_duration(self):
        self.args.max_duration = 20
        self.args.fx = "none"
        plan, length = ed.plan_shots(self.clips, self.args, {}, 3)
        self.assertEqual((len(plan), length), (2, 6))

    def test_reviewed_timeline_never_silently_truncated(self):
        self.story([{"clip": "two.mp4", "role": "proof", "seconds": 2, "why": "Read numbers."}])
        self.args.max_duration = 1.0
        with self.assertRaises(ValueError):
            ed.plan_shots(self.clips, self.args, {}, 3)

    def test_style_choice_and_text_escaping(self):
        self.assertFalse(ed.load_card("room-tone")["editorial"]["effects"])
        with self.assertRaises(ValueError):
            ed.load_card("../outside")
        for name, color in [("field-test", "#eb522e"), ("room-tone", "#17342e")]:
            title = pipeline.build_editorial_lower_third_html("<raw>", "", 2, 1920, 1080, style=name)
            self.assertIn("&lt;raw&gt;", title)
            self.assertIn(color, title)
