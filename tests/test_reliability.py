import json
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import audit_master
import mix_listen_qa as mix
import rough_cut_paper_edit as rough
import run_pipeline as pipeline


class Reliability(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.dest = self.root / "editor"

    def install(self, *args, ok=True):
        result = subprocess.run(
            ["bash", str(ROOT / "install.sh"), "--dir", str(self.dest), *args], capture_output=True, text=True
        )
        self.assertEqual(result.returncode == 0, ok, result.stderr)

    @unittest.skipUnless(shutil.which("bash"), "requires bash")
    def test_local_files_survive_updates_and_uninstall(self):
        self.install()
        self.install()
        local = self.dest / "scripts/doctor.py"
        extra = self.dest / "scripts/custom.txt"
        local.write_text("mine")
        extra.write_text("extra")
        self.install(ok=False)
        self.install("--uninstall")
        self.assertEqual(local.read_text(), "mine")
        self.assertEqual(extra.read_text(), "extra")
        self.assertFalse((self.dest / "SKILL.md").exists())

    @unittest.skipUnless(shutil.which("bash"), "requires bash")
    def test_legacy_upgrade_archives_changes(self):
        self.install()
        (self.dest / ".video-edit-lab-files.json").unlink()
        (self.dest / "scripts/doctor.py").write_text("original")
        self.install()
        with zipfile.ZipFile(next(self.root.glob("*.zip"))) as backup:
            self.assertEqual(backup.read("scripts/doctor.py"), b"original")

    @unittest.skipUnless(shutil.which("bash"), "requires bash")
    def test_unknown_destination(self):
        folder = self.dest / "scripts"
        folder.mkdir(parents=True)
        sentinel = folder / "doctor.py"
        sentinel.write_text("user")
        self.install(ok=False)
        self.install("--uninstall", ok=False)
        self.assertEqual(sentinel.read_text(), "user")

    def test_no_stale_pass(self):
        path = self.root / "report.json"
        path.write_text('{"overall":"PASS"}')
        rc, result = pipeline.run_quality_check(
            [sys.executable, "-c", "raise SystemExit(1)"], path, "overall"
        )
        self.assertNotEqual(rc, 0)
        self.assertEqual(result["overall"], "FAIL")
        self.assertEqual(json.loads(path.read_text()), result)

    def test_missing_repetition(self):
        self.assertEqual(mix.normalize_words("Café, 東京!"), ["café", "東京"])
        self.assertEqual(mix.compute_wer(["yes", "yes"], ["yes"]), (0.5, ["yes"]))

    def test_invalid_times(self):
        path = self.root / "words.json"
        for item in [{"end": 1}, {"start": 0, "end": float("nan")}, {"start": 0.2, "end": 2}]:
            path.write_text(json.dumps([dict(word="hello", start=1, end=2), dict(word="world", **item)]))
            with self.assertRaises(ValueError):
                rough.load_transcript_segments(path)

    def test_confirmation_respects_intent(self):
        path = self.root / "lines.json"
        data = [dict(text="I said exactly what I meant.", speaker="A", start=i, end=i + 0.9) for i in (0, 1)]
        data[1].update(retake_of=1, intent="emphasis")
        path.write_text(json.dumps(dict(segments=data)))
        rows = rough.load_transcript_segments(path)
        rough.collapse_retakes(rows, mode="safe")
        self.assertEqual(rows[0]["status"], "KEEP")
        data[1]["retake_of"] = 2
        path.write_text(json.dumps(dict(segments=data)))
        with self.assertRaises(ValueError):
            rough.load_transcript_segments(path)

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "requires FFmpeg")
    def test_freeze_to_eof_and_silent_export(self):
        source = self.root / "still.mp4"
        subprocess.run(
            ["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "color=blue:s=160x90:r=24:d=2", str(source)],
            check=True,
        )
        with self.assertRaises(ValueError):
            rough.detect_speech_via_silencedetect(source, 2)
        _, freezes = audit_master.detect_black_and_freeze(source)
        self.assertAlmostEqual(freezes[0]["duration_s"], 2, places=1)
        master = self.root / "master.mp4"
        pipeline.render_master(
            [dict(media_path=str(source), source_in_s=0, duration_s=1)],
            1,
            160,
            90,
            24,
            None,
            None,
            0,
            None,
            -14,
            master,
        )
        self.assertLessEqual(mix.native_levels(master)[0], -170)
        self.assertFalse(rough.detect_speech_via_silencedetect(master, 1))
