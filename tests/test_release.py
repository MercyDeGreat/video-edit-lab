"""Regression tests for the Studio save, direction, sound and review workflows."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import direction
import editorial
import mix_listen_qa


def example():
    pictures = [dict(at=t, motion=m, label="harbour", score=0.28) for t, m in [(1, 0), (2, 20), (3, 4)]]
    shot = dict(source=0, role="shot", start=0, seconds=4, why="See the boats", pictures=pictures)
    return shot, dict(clip="1.mp4", speech=[])


class Release(unittest.TestCase):
    def test_beats_report_missing_coverage(self):
        s, m = example()
        recipe = [
            dict(scene="harbour", role="setup", why="Locate the boat"),
            dict(scene="dock", role="payoff", why="Confirm arrival"),
        ]
        matches, missing = direction.beat_sheet(recipe, [s], [m], ["harbour", "dock"])
        self.assertEqual(matches[0]["clip"], m["clip"])
        self.assertEqual(missing[0]["beat"], 2)

    def test_no_duplicate_or_single_frame_evidence(self):
        s, m = example()
        beat = dict(scene="harbour", role="setup", why="Locate the boat")
        found, missing = direction.beat_sheet([beat, beat], [s], [m], ["harbour"])
        self.assertEqual(len(found), 1)
        self.assertEqual(len(missing), 1)
        for row in s["pictures"][:2]:
            row.pop("label")
        self.assertFalse(direction.beat_sheet([beat], [s], [m], ["harbour"])[0])

    def test_alternatives_respect_range_and_pacing(self):
        s, m = example()
        out = direction.drafts([s], [m], 24, {"action": 1.25})
        self.assertEqual(set(out), {"full", "action", "detail"})
        self.assertEqual(out["action"][0]["seconds"], 1.25)
        for rows in out.values():
            self.assertGreaterEqual(rows[0]["in"], 0)
            self.assertLessEqual(rows[0]["in"] + rows[0]["seconds"], 4.000001)

    def test_alternatives_leave_protected_shots_intact(self):
        s, m = example()
        for shot in [
            dict(s, role="dialogue"),
            dict(s, role="proof"),
            dict(s, callout={"label": "A"}),
            dict(s, insert={}),
        ]:
            self.assertEqual(list(direction.drafts([shot], [m], 24, {})), ["full"])
        m["speech"] = [dict(start=0, end=1, text="keep")]
        self.assertEqual(list(direction.drafts([s], [m], 24, {})), ["full"])

    def test_corrected_caption_replay_and_crossed_phrase(self):
        spec = {"speech": {"a.mov": [dict(start=1, end=2, text="corrected")]}}
        s = dict(media_path="/archive/a.mov", source_in_s=0.5, duration_s=2, timeline_in_s=0)
        rows = direction.timeline_cues(spec, [s, dict(s, timeline_in_s=2)])
        self.assertEqual([x["start"] for x in rows], [0.5, 2.5])
        self.assertEqual(rows[-1]["text"], "corrected")
        with self.assertRaisesRegex(ValueError, "crosses"):
            direction.timeline_cues(spec, [dict(s, source_in_s=1.5)])

    def test_invalid_transcript(self):
        for bad in [{"text": 1, "start": 0, "end": 1}, {"text": "a", "start": 0, "end": float("nan")}]:
            with self.assertRaises(ValueError):
                direction.speech_data({"speech": {"take": [bad]}})

    def test_transition_validation(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "bad.json"
            path.write_text(
                json.dumps({"shots": [dict(clip="1.mp4", role="shot", why="x", transition="bogus")]})
            )
            with self.assertRaisesRegex(ValueError, "dip"):
                editorial.shot_requests([dict(name="1.mp4", path="1.mp4")], story=path)

    def test_steady_transients_and_bad_peaks(self):
        spectrum = dict(duration_s=20, crest_db=14, clipped_samples=0)
        loud = dict(integrated_lufs=-14, true_peak_dbtp=-2, lra_lu=1.7)

        def verdict(**change):
            return mix_listen_qa.evaluate_checks(dict(loud, **change), spectrum, {}, -14, -1.5)[0]

        self.assertEqual(verdict(), "WARN")
        self.assertEqual(verdict(true_peak_dbtp=0.4), "FAIL")
        self.assertEqual(verdict(integrated_lufs=-21), "FAIL")
        self.assertEqual(verdict(lra_lu=18), "FAIL")

    def test_audio_opt_in_and_dialogue(self):
        with tempfile.TemporaryDirectory() as f:
            rule = Path(f) / "map.json"
            (rule.parent / "dock.wav").touch()
            cfg = dict(scene="harbour", file="dock.wav", kind="action")
            rule.write_text(json.dumps([cfg, dict(cfg, kind="room")]))
            s = dict(
                media_path="1.mp4",
                source_in_s=0,
                duration_s=4,
                timeline_in_s=1,
                role="action",
                has_audio=True,
            )
            with patch.object(direction, "pictures", return_value=example()[0]["pictures"]):
                plan = direction.sound_plan([s], rule, None)
                self.assertEqual([x["at"] for x in plan], [1, 3])
                self.assertEqual(len(direction.sound_plan([dict(s, role="dialogue")], rule, None)), 1)
                self.assertEqual(direction.sound_plan([dict(s, insert={})], rule, None), [])
            rule.write_text(json.dumps([dict(cfg, file="../other.wav")]))
            with self.assertRaises(ValueError):
                direction.sound_plan([s], rule, None)

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "Needs FFmpeg")
    def test_browser_project(self):
        try:
            from playwright.sync_api import sync_playwright
        except ImportError:
            self.skipTest("Needs Playwright")
        with sync_playwright() as p, tempfile.TemporaryDirectory() as tmp:
            executable = os.environ.get("VEL_CHROMIUM", p.chromium.executable_path)
            if not Path(executable).is_file():
                self.skipTest("Install Playwright Chromium or set VEL_CHROMIUM")
            folder = Path(tmp)
            src = folder / "take.mp4"
            subprocess.run(
                ["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "color=blue:size=160x90:r=24:d=2", str(src)],
                check=True,
            )
            asset = folder / "boat.mp4"
            shutil.copyfile(src, asset)
            source = folder / "source.json"
            shot = dict(
                clip=src.name,
                seconds=2,
                why="Open",
                role="shot",
                callout=dict(label="Pin", seconds=1, **{"from": [0.4, 0.4]}),
                insert=dict(clip=asset.name, seconds=0.5),
            )
            source.write_text(
                json.dumps(
                    dict(
                        shots=[shot],
                        speech={src.name: [dict(text="Hello", start=0, end=1, words=[{"word": "Hello"}])]},
                    )
                )
            )
            out = folder / "preview"
            subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "scripts/studio.py"),
                    "--clips",
                    str(src),
                    "--broll",
                    str(asset),
                    "--story",
                    str(source),
                    "--out-dir",
                    str(out),
                ],
                check=True,
            )
            browser = p.chromium.launch(executable_path=executable)
            page = browser.new_page(viewport={"width": 390, "height": 844})
            page.set_default_timeout(5000)
            errors = []
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.goto((out / "index.html").as_uri())
            self.assertEqual(page.input_value("#x2"), "40")
            self.assertEqual(page.input_value("#offset"), "0")
            self.assertNotIn("boat.mp4", page.inner_text("#suggest"))
            page.select_option("#type", "serif")
            page.locator("#transcript textarea").fill("A boat arrives.")
            self.assertIn("boat.mp4", page.inner_text("#suggest"))
            page.reload()
            self.assertEqual(page.locator("#transcript textarea").input_value(), "A boat arrives.")
            with page.expect_download() as event:
                page.click("#export")
            saved = json.loads(event.value.path().read_text())
            self.assertEqual(saved["typography"], "serif")
            self.assertNotIn("words", saved["speech"][src.name][0])
            self.assertEqual(saved["speech"][src.name][0]["text"], "A boat arrives.")
            page.uncheck("#autosave")
            page.reload()
            self.assertEqual(page.locator("#transcript textarea").input_value(), "Hello")
            self.assertFalse(errors)
            browser.close()
