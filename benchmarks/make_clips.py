"""Make four overlapping, three-second-plus-handles shots from the included dialogue reel."""

import argparse
import subprocess
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    out = parser.parse_args().out
    out.mkdir(parents=True, exist_ok=True)
    source = Path(__file__).resolve().parents[1] / "showcase" / "08_talking-head-jcut-clean-captions.mp4"
    for i in range(4):
        subprocess.run(
            [
                "ffmpeg",
                "-v",
                "error",
                "-nostdin",
                "-n",
                "-ss",
                str(3 * i),
                "-i",
                str(source),
                "-t",
                "3.25",
                "-vf",
                "scale=960:540,fps=24",
                "-c:v",
                "libx264",
                "-crf",
                "16",
                "-c:a",
                "aac",
                "-b:a",
                "192k",
                str(out / f"take-{i + 1}.mp4"),
            ],
            check=True,
        )


if __name__ == "__main__":
    main()
