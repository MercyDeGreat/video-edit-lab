import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import editorial
import footage
import inserts
import run_pipeline as pipeline


class Direction(unittest.TestCase):
    def setUp(self):
        self.shot = dict(timeline_in_s=1.25, duration_s=2, insert=dict(clip="door.mov", at=0.5, seconds=1))
        self.asset = dict(name="door.mov", path="/source/door.mov", duration_s=1.5, has_audio=True)

    def test_shot_relative_insert(self):
        cuts, graphics = inserts.plan([self.shot], [self.asset], 24)
        self.assertEqual(cuts[0]["timeline_in_s"], 1.75)
        self.assertEqual(graphics, [])

    def test_only_allow_supplied_files(self):
        for sources in ([], [self.asset, self.asset]):
            with self.assertRaises(ValueError):
                inserts.plan([self.shot], sources, 24)

    def test_boundary(self):
        for options in ({"seconds": 1.7}, {"at": -1}, {"at": 1.2}, {"in": 0.9}, {"seconds": float("nan")}):
            obj = dict(self.shot, insert={**self.shot["insert"], **options})
            with self.assertRaises(ValueError):
                inserts.plan([obj], [self.asset], 24)

    def test_motion(self):
        spec = {"label": "Pin", "from": [0.1, 0.4], "to": [0.4, 0.8], "seconds": 1}
        shot = dict(self.shot, callout=spec)
        _, motion = inserts.plan([shot], [self.asset], 24)
        with tempfile.TemporaryDirectory() as tmp:
            f = Path(tmp) / "notes.ass"
            inserts.write_ass(f, motion, 1920, 1080)
            self.assertIn("0:00:01.25,0:00:02.25", f.read_text(encoding="utf-8"))
            self.assertIn(r"\move(192,432,768,864)", f.read_text(encoding="utf-8"))
        for change in ({"label": "{bad}"}, {"from": [0.4, -0.1]}, {"label": "bad\ncue"}):
            with self.assertRaises(ValueError):
                inserts.plan([dict(shot, callout={**spec, **change})], [self.asset], 24)

    def test_speaker_conflict(self):
        row = dict(start=0, end=1)
        self.assertEqual(footage.speaker(row, [(0, 0.5, "A"), (0.5, 1, "B")]), "UNKNOWN")
        self.assertEqual(footage.speaker(row, [(0, 0.9, "A"), (0.8, 1, "B")]), "A")

    def test_channel_assignment(self):
        samples = np.repeat([[0.2, 0], [0, 0], [0.2, 0.2], [0, 0.2]], 1600, axis=0)
        self.assertEqual(footage.channel_turns(samples), [(0, 0.1, "LEFT"), (0.3, 0.4, "RIGHT")])

    def test_retention_handles_boundaries(self):
        shots = [dict(timeline_in_s=i, duration_s=1) for i in range(2)]
        with tempfile.TemporaryDirectory() as tmp:
            f = Path(tmp) / "retention.csv"
            f.write_text("seconds,retention_percent\n0,100\n1,99\n2,84\n")
            self.assertEqual(footage.retention(f, shots), [dict(start=1, end=2, points=-15, shots=[2])])
            for row in ("1,88", "1.5,NaN", "3,57"):
                f.write_text("seconds,retention_percent\n1,95\n" + row)
                with self.assertRaises(ValueError):
                    footage.retention(f, shots)

    def test_taste_reorders_matches_only(self):
        choices = [dict(clip="a", tags="cable"), dict(clip="b", tags="socket")]
        profile = dict(
            version=1,
            approved=[
                dict(role="detail", seconds=n, offered=["cable", "socket"], chosen=["socket"])
                for n in (1, 1.5, 12)
            ],
        )
        pacing, votes = footage.read_taste(profile)
        self.assertEqual(pacing["detail"], 1.5)
        self.assertEqual(footage.suggest("Plug cable into socket", choices, votes)[0]["clip"], "b")
        self.assertEqual(footage.suggest("long grass", choices, votes), [])

    def test_caption_clock(self):
        self.assertEqual(footage.timecode(3600.01), "01:00:00,010")
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                footage.write_srt(
                    Path(tmp) / "a.srt", [dict(start=1, end=2, text="a"), dict(start=1.5, end=3, text="b")]
                )

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "Requires FFmpeg")
    def test_insert_keeps_original_audio_and_clock(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            a, b = folder / "a.mp4", folder / "b.mp4"
            for path, color, pitch in [(a, "blue", 440), (b, "red", 880)]:
                subprocess.run(
                    [
                        "ffmpeg",
                        "-v",
                        "error",
                        "-f",
                        "lavfi",
                        "-i",
                        f"color={color}:size=160x90:r=24:d=2",
                        "-f",
                        "lavfi",
                        "-i",
                        f"sine=frequency={pitch}:duration=2",
                        str(path),
                    ],
                    check=True,
                )
            segment = dict(
                media_path=str(a),
                source_in_s=0,
                duration_s=2,
                has_audio=True,
                timeline_in_s=0,
                insert=dict(clip=b.name, at=11 / 24, seconds=1),
            )
            cuts, _ = inserts.plan([segment], [pipeline.probe_media(b)], 24)
            out = folder / "edit.mp4"
            pipeline.render_master([segment], 2, 160, 90, 24, None, None, 0, None, -14, out, broll=cuts)
            editorial.verify_frames(out, [segment], 24)
            raw = subprocess.check_output(
                [
                    "ffmpeg",
                    "-v",
                    "error",
                    "-i",
                    str(out),
                    "-vf",
                    "scale=4:4",
                    "-pix_fmt",
                    "rgb24",
                    "-f",
                    "rawvideo",
                    "-",
                ]
            )
            red = np.frombuffer(raw, np.uint8).reshape(-1, 4, 4, 3)[:, 0, 0, 0] > 128
            self.assertEqual(np.flatnonzero(red).tolist(), list(range(11, 35)))
            tone = footage.audio(out)[10000:18000]
            self.assertEqual(np.argmax(np.abs(np.fft.rfft(tone))) * 2, 440)

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "Requires FFmpeg")
    def test_portable_project_and_blind_pack(self):
        with tempfile.TemporaryDirectory() as d:
            folder = Path(d)
            movies = []
            for color in ("blue", "red"):
                path = folder / (color + ".mp4")
                movies.append(str(path))
                subprocess.run(
                    [
                        "ffmpeg",
                        "-v",
                        "error",
                        "-f",
                        "lavfi",
                        "-i",
                        "color=" + color + ":size=160x90:r=24:d=1",
                        str(path),
                    ],
                    check=True,
                )
            out = folder / "project"
            subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "scripts/studio.py"),
                    "--clips",
                    movies[0],
                    "--broll",
                    movies[1],
                    "--embed",
                    "--out-dir",
                    str(out),
                ],
                check=True,
                capture_output=True,
            )
            page = (out / "index.html").read_text(encoding="utf-8")
            self.assertNotIn("__STUDIO_DATA__", page)
            self.assertNotIn(str(folder), page)
            self.assertIn("data:video/mp4;base64,", page)
            trial = folder / "trial"
            subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "benchmarks/blind_review.py"),
                    *movies,
                    "--embed",
                    "--out",
                    str(trial),
                ],
                check=True,
                capture_output=True,
            )
            review = (trial / "review/index.html").read_text(encoding="utf-8")
            self.assertNotIn("__CLIP_A__", review)
            self.assertNotIn("__CRITERIA__", review)
            self.assertNotIn("blue.mp4", review)
            self.assertEqual(review.count("data:video/mp4;base64,"), 2)
