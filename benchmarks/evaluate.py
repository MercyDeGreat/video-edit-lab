"""Check the actual ranges selected by the CLI, and measure repeated-phrase decisions."""

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
FIXTURE = HERE / "fixtures" / "mic-comparison.json"
PAIR = HERE / "fixtures" / "mic-ab.json"
EXPECTED = [1, 2, 3, 5, 6, 7, 8, 9]


def run(checkout, fixture, *options):
    editor = checkout / "scripts" / "rough_cut_paper_edit.py"
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(
            [sys.executable, str(editor), "--transcript", str(fixture), "--out-dir", d, *options],
            stdout=subprocess.PIPE,
            check=True,
        )
        plan = json.loads((Path(d) / (fixture.stem + "_cutlist.json")).read_text(encoding="utf-8"))
    rows = json.loads(fixture.read_text(encoding="utf-8"))["segments"]
    by_time = {round(s["start"], 3): i for i, s in enumerate(rows, 1)}
    ids = [by_time[round(s["source_in_s"], 3)] for s in plan["tracks"]["V1_A_ROLL"]]
    return ids, plan.get("review_ids", [])


def score(checkout, *options):
    ids, _ = run(checkout, FIXTURE, *options)
    return {
        "fixture": FIXTURE.name,
        "expected": EXPECTED,
        "kept": ids,
        "wrongly_removed": sorted(set(EXPECTED) - set(ids)),
        "duplicate_kept": 4 in ids,
        "exact_match": ids == EXPECTED,
    }


def check_defaults(checkout):
    ids, review = run(checkout, PAIR)
    auto_ids, auto_review = run(checkout, PAIR, "--retakes", "safe")
    protected, flags = run(checkout, FIXTURE)
    safe, pending = run(checkout, FIXTURE, "--retakes", "safe")
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "confirmed.json"
        data = json.loads(FIXTURE.read_text(encoding="utf-8"))
        data["segments"][4]["retake_of"] = 4
        path.write_text(json.dumps(data), encoding="utf-8")
        confirmed, _ = run(checkout, path, "--retakes", "safe")
    reviewed = score(checkout, "--cut-beat", "4")
    return {
        "mic_comparison_default": {"kept": ids, "review": review},
        "mic_comparison_opt_in": {"kept": auto_ids, "review": auto_review},
        "nine_lines_default": {"kept": protected, "review": flags},
        "opt_in_cleanup": {"kept": safe, "review": pending},
        "confirmed_cleanup": confirmed,
        "confirmed_cut": reviewed,
        "passed": (
            ids == auto_ids == [1, 2]
            and review == auto_review == [1]
            and protected == list(range(1, 10))
            and flags == [1, 4, 6, 8]
            and safe == protected
            and pending == flags
            and confirmed == EXPECTED
            and reviewed["exact_match"]
        ),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkout", type=Path, help="Score an older checkout using its own defaults.")
    args = parser.parse_args()
    if args.checkout:
        result = score(args.checkout)
        success = result["exact_match"]
    else:
        result = check_defaults(HERE.parent)
        success = result["passed"]
    print(json.dumps(result, indent=2))
    sys.exit(0 if success else 1)
