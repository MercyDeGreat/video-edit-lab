"""Small, offline tests crossing the Python and FFmpeg boundary."""

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import editorial as ed


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg required")
class MediaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.work = tempfile.TemporaryDirectory()
        cls.root = Path(cls.work.name)
        cls.media = cls.root / "still detail.mp4"
        subprocess.run(
            [
                "ffmpeg",
                "-v",
                "error",
                "-f",
                "lavfi",
                "-i",
                "color=orange:size=192x108:rate=24:duration=5",
                "-c:v",
                "libx264",
                str(cls.media),
            ],
            check=True,
        )

    @classmethod
    def tearDownClass(cls):
        cls.work.cleanup()

    def cli(self, name, *args):
        p = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / name), *map(str, args)],
            cwd=self.root,
            capture_output=True,
            text=True,
        )
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)

    def test_real_sample_and_rejected_effect(self):
        info = ed.motion_sample(self.media, 0, 1.5)
        self.assertEqual(info["median"], 0)
        story = self.root / "story.json"
        story.write_text(
            json.dumps(
                {
                    "shots": [
                        {
                            "clip": self.media.name,
                            "role": "detail",
                            "seconds": 1.5,
                            "why": "Show the texture.",
                        }
                    ]
                }
            )
        )
        profile = self.root / "local.velprefs.json"
        plan = self.root / "planned" / "edit_decisions.json"
        db = self.root / "library.json"
        args = [
            "--clips",
            self.media,
            "--story",
            story,
            "--out-dir",
            plan.parent,
            "--library-db",
            db,
            "--style",
            "field-test",
            "--plan-only",
        ]
        self.cli("run_pipeline.py", *args)
        self.assertFalse(db.exists())
        self.assertEqual(ed.read_json(plan)["shots"][0]["fx"], ["punch_zoom"])
        self.cli("editorial.py", "--preferences", profile, "--decisions", plan, "--reject-shot", 1)
        self.cli("run_pipeline.py", *args, "--preferences", profile)
        self.assertEqual(ed.read_json(plan)["shots"][0]["fx"], [])
        self.assertFalse((plan.parent / "05_master.mp4").exists())

    def test_transcript_reaches_renderer_in_order(self):
        data = {
            "segments": [
                {"start": 0.1, "end": 1.5, "text": "The first mic costs $50.", "speaker": "host"},
                {"start": 2.4, "end": 4.1, "text": "The second mic costs $500.", "speaker": "host"},
            ]
        }
        transcript = self.root / "words.json"
        transcript.write_text(json.dumps(data))
        folder = self.root / "paper"
        self.cli(
            "rough_cut_paper_edit.py",
            "--input",
            self.media,
            "--transcript",
            transcript,
            "--out-dir",
            folder,
        )
        cut = folder / (self.media.stem + "_cutlist.json")
        self.cli(
            "run_pipeline.py",
            "--clips",
            self.media,
            "--cutlist",
            cut,
            "--fx",
            "auto",
            "--out-dir",
            folder,
            "--plan-only",
        )
        shots = ed.read_json(folder / "edit_decisions.json")["shots"]
        self.assertEqual([s["source_in_s"] for s in shots], [0.1, 2.4])
        self.assertTrue(all(not s["fx"] and s["protected"] for s in shots))

    def test_non_aligned_seek_keeps_frame_count(self):
        output = self.root / "exact.mp4"
        duration = 32 / 24
        subprocess.run(
            [
                "ffmpeg",
                "-v",
                "error",
                "-ss",
                "0.137",
                "-t",
                str(duration),
                "-i",
                str(self.media),
                "-vf",
                ed.frame_filter(duration, 24),
                "-c:v",
                "libx264",
                str(output),
            ],
            check=True,
        )
        ed.verify_frames(output, [{"duration_s": duration}], 24)
        with self.assertRaises(RuntimeError):
            ed.verify_frames(output, [{"duration_s": duration + 1 / 24}], 24)

    def test_fractional_duration_survives_audio_mux(self):
        import run_pipeline
        import export_otio
        from xml.etree import ElementTree as ET

        duration = 230 / 24
        shots = [
            {
                "media_path": str(self.media),
                "source_in_s": 0,
                "duration_s": frames / 24,
                "timeline_in_s": start / 24,
                "has_audio": False,
            }
            for frames, start in [(120, 0), (110, 120)]
        ]
        master = self.root / "fractional.mp4"
        run_pipeline.render_master(shots, duration, 192, 108, 24, None, None, 0, None, -14, master)
        ed.verify_frames(master, shots, 24)
        xml = ET.fromstring(export_otio.build_fcpxml({"fps": 24, "tracks": {"V1_A_ROLL": shots}}))
        self.assertEqual(xml.find(".//asset").get("duration"), "5/1s")
        self.assertEqual(xml.find(".//asset").get("hasAudio"), "0")

    def test_reference_single_shot_and_stills(self):
        import recreate_style as ref

        cuts, durs = ref.build_quantized_shot_grid([8.0], [], 1.5, 24)
        self.assertEqual(cuts, [0.0, 1.5])
        candidate = dict(
            path="frame.png",
            name="frame.png",
            media_type="image",
            duration_s=4,
            quality_score=0.8,
            mean_motion=0,
            peak_motion_s=0,
        )
        plan = ref.match_shots([candidate], {}, cuts, durs, "auto", ed.read_preferences(None))
        self.assertEqual(plan[0]["fx"], [])

    def test_reference_avoids_repeats_and_short_sources(self):
        import recreate_style as ref

        clips = [
            dict(
                path=name,
                name=name,
                media_type="video",
                duration_s=d,
                quality_score=0.9,
                mean_motion=m,
                peak_motion_s=1,
                best_in_s=0,
            )
            for name, d, m in [("short", 0.4, 0), ("calm", 2, 0), ("busy", 2, 12)]
        ]
        plan = ref.match_shots(
            clips,
            {"shot_motion_energy": [0, 12, 0]},
            [0, 1, 2, 3],
            [1, 1, 1],
            "none",
            ed.read_preferences(None),
        )
        self.assertEqual([s["media_path"] for s in plan], ["calm", "busy", "calm"])
        self.assertFalse(any(s["fx"] for s in plan))
