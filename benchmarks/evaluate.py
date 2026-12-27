"""Run a repeatable transcript comparison against a Video Edit Lab checkout."""

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
FIXTURE = HERE / "fixtures" / "mic-comparison.json"
EXPECTED = [1, 2, 3, 5, 6, 7, 8, 9]


def score(checkout):
    editor = checkout / "scripts" / "rough_cut_paper_edit.py"
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(
            [sys.executable, str(editor), "--transcript", str(FIXTURE), "--out-dir", d],
            stdout=subprocess.PIPE,
            check=True,
        )
        plan = json.loads((Path(d) / "mic-comparison_cutlist.json").read_text(encoding="utf-8"))
    rows = json.loads(FIXTURE.read_text(encoding="utf-8"))["segments"]
    by_time = {round(s["start"], 3): i for i, s in enumerate(rows, 1)}
    ids = [by_time[round(s["source_in_s"], 3)] for s in plan["tracks"]["V1_A_ROLL"]]
    return {
        "fixture": FIXTURE.name,
        "expected": EXPECTED,
        "kept": ids,
        "wrongly_removed": sorted(set(EXPECTED) - set(ids)),
        "duplicate_kept": 4 in ids,
        "exact_match": ids == EXPECTED,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkout", type=Path, default=HERE.parent)
    result = score(parser.parse_args().checkout)
    print(json.dumps(result, indent=2))
    sys.exit(0 if result["exact_match"] else 1)
