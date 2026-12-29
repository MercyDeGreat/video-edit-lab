"""Create a shuffled A/B review pack from two MP4s, keeping the answer key separate."""

import argparse
import base64
import csv
import json
import random
import subprocess
from pathlib import Path

CRITERIA = ["meaning", "pacing", "clarity", "sound", "restraint"]


def prepare(first, second, out, embed=False):
    if first.samefile(second):
        raise ValueError("Choose two distinct renders.")
    sources = [first, second]
    random.SystemRandom().shuffle(sources)
    out.mkdir(parents=True, exist_ok=False)
    review = out / "review"
    review.mkdir()
    key = dict(zip("AB", sources))
    for label, source in key.items():
        subprocess.run(
            [
                "ffmpeg",
                "-v",
                "error",
                "-nostdin",
                "-i",
                str(source.resolve()),
                "-map",
                "0:v:0",
                "-map",
                "0:a:0?",
                "-map_metadata",
                "-1",
                "-map_chapters",
                "-1",
                "-map_metadata:s",
                "-1",
                "-c",
                "copy",
                "-movflags",
                "+faststart",
                str(review / f"{label}.mp4"),
            ],
            check=True,
        )
    page = Path(__file__).with_name("review.html").read_text(encoding="utf-8")
    page = page.replace("__CRITERIA__", json.dumps(CRITERIA))
    for label in ("A", "B"):
        src = f"{label}.mp4"
        if embed:
            src = "data:video/mp4;base64," + base64.b64encode((review / src).read_bytes()).decode("ascii")
        page = page.replace(f"__CLIP_{label}__", src)
    (review / "index.html").write_text(page, encoding="utf-8")
    (out / "key.json").write_text(json.dumps({k: str(p.resolve()) for k, p in key.items()}, indent=2))
    with (review / "scores.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["reviewer", "cut", *CRITERIA, "timestamp", "note"])
        for label in key:
            writer.writerow(["01", label] + [""] * (len(CRITERIA) + 2))
    (review / "instructions.txt").write_text(
        "Watch both versions at the same volume. Score each from 1 (poor) to 5 (excellent).\n"
        "Meaning: Did the edit preserve the speaker's point and the sequence of events?\n"
        "Pacing: Was there time to follow each thought or action?\n"
        "Clarity: Could you see the important detail?\n"
        "Sound: Were cuts and speech easy to hear?\n"
        "Restraint: Did an effect ever distract from the subject?\n"
        "Record a time and a specific reason. Use one pseudonymous ID per reviewer.\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("first", type=Path)
    parser.add_argument("second", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--embed", action="store_true", help="Include both short MP4s in the review page")
    args = parser.parse_args()
    prepare(args.first, args.second, args.out, args.embed)
    print(f"Share only {args.out / 'review'} after checking for identifying logos and captions.")
