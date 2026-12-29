"""Offline UCF101 smoke test. No footage or model weights in this repository."""

import argparse
from collections import Counter
import json
from pathlib import Path
import re
import sys
import tarfile
import subprocess

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import editorial
import run_pipeline as pipeline

PROMPTS = {
    "ApplyEyeMakeup": "applying eye makeup",
    "ApplyLipstick": "applying lipstick",
    "Archery": "archery with a bow and arrow",
    "BabyCrawling": "a crawling baby",
    "BalanceBeam": "gymnastics on a balance beam",
    "BandMarching": "a marching band",
    "BaseballPitch": "a baseball pitcher",
    "Basketball": "playing basketball",
    "BasketballDunk": "a basketball slam dunk",
    "BenchPress": "a bench press with a barbell",
}


def choose(archive, folder):
    """First file in each of the first two distinct test groups per class."""
    folder.mkdir()
    sources = []
    with tarfile.open(archive) as tar:
        names = sorted(tar.getmembers(), key=lambda m: m.name)
        for cls, label in PROMPTS.items():
            seen = set()
            for item in names:
                hit = re.fullmatch(
                    r"UCF101_subset/test/" + cls + "/v_" + cls + r"_g(\d+)_c\d+\.avi", item.name
                )
                if not (hit and item.isfile() and item.size < 50_000_000) or hit[1] in seen:
                    continue
                seen.add(hit[1])
                name = f"{len(sources):02d}.avi"
                with tar.extractfile(item) as stream:
                    (folder / name).write_bytes(stream.read())
                sources.append(dict(name=name, source=Path(item.name).name, expected=label))
                if len(seen) == 2:
                    break
            if len(seen) != 2:
                raise ValueError(f"Missing two groups for {cls}. Check the subset archive.")
    return sources


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--archive", type=Path, required=True)
    ap.add_argument("--vision", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()
    root = args.out.resolve()
    root.mkdir(parents=True, exist_ok=False)
    clips = root / "footage"
    cases = choose(args.archive, clips)
    labels = root / "labels.txt"
    labels.write_text("\n".join(PROMPTS.values()), encoding="utf-8")
    suite = root / "studio"
    subprocess.run(
        [
            sys.executable,
            str(ROOT / "scripts/studio.py"),
            "--clips",
            str(clips),
            "--vision",
            str(args.vision),
            "--concepts",
            str(labels),
            "--out-dir",
            str(suite),
            "--alternatives",
            "--montage",
        ],
        check=True,
    )
    page = (suite / "index.html").read_text(encoding="utf-8")
    project = json.loads(re.search(r'id="project">(.*?)</script>', page, re.S)[1])
    for case, m in zip(cases, project["media"], strict=True):
        if case["name"] != m["clip"]:
            raise RuntimeError("Unexpected clip order.")
        votes = Counter(p["label"] for p in m["pictures"] if "label" in p)
        winner = votes.most_common(1)
        case["observed"] = winner[0][0] if winner and winner[0][1] > len(m["pictures"]) / 2 else None
    result = dict(correct=sum(c["expected"] == c["observed"] for c in cases), cases=cases, renders={})
    files = [pipeline.probe_media(clips / c["name"]) for c in cases]
    for name in ("full", "action", "detail"):
        options = argparse.Namespace(
            fps=24,
            story=suite / (name + ".json"),
            cutlist=None,
            preferences=None,
            fx="none",
            max_duration=None,
        )
        shots, total = editorial.plan_shots(files, options, {}, 3)
        if [Path(s["media_path"]).name for s in shots] != [c["name"] for c in cases]:
            raise RuntimeError("Changed shot order or coverage.")
        dest = root / (name + ".mp4")
        pipeline.render_master(shots, total, 384, 216, 24, None, None, 0, None, -14, dest)
        editorial.verify_frames(dest, shots, 24)
        subprocess.run(
            ["ffmpeg", "-nostdin", "-xerror", "-v", "error", "-i", str(dest), "-f", "null", "-"], check=True
        )
        result["renders"][name] = dict(seconds=total, frames=round(total * 24))
    if len({r["frames"] for r in result["renders"].values()}) != 3:
        raise RuntimeError("Expected three distinct timelines for these inputs.")
    (root / "results.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(
        f"{result['correct']} of {len(cases)} majority labels matched. Three frame counts and decodes verified."
    )


if __name__ == "__main__":
    main()
