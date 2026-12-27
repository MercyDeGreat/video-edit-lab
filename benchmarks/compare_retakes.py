"""Compare proposed cuts on paired transcripts without claiming a viewer preference."""

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scripts"))
from rough_cut_paper_edit import collapse_retakes


def pair(case, mode):
    start = 2.2 + case.get("gap", 0.6)
    rows = [
        dict(id=1, start_s=0, end_s=2.2, speaker="host", text=case["first"]),
        dict(
            id=2,
            start_s=start,
            end_s=start + 2.2,
            speaker="guest" if case.get("guest") else "host",
            text=case["second"],
        ),
    ]
    collapse_retakes(rows, mode=mode)
    return rows[0]


def measure(cases, proposals):
    names = {row["case"] for row in cases}
    if (
        not isinstance(proposals, dict)
        or set(proposals) != names
        or len(names) != len(cases)
        or not all(type(v) is bool for v in proposals.values())
    ):
        raise ValueError("Supply one boolean for every case, keyed by its unique name.")
    known = {row["case"] for row in cases if row["remove"]}
    proposed = {name for name, value in proposals.items() if value}
    return {
        "proposed": sorted(proposed),
        "unwanted": sorted(proposed - known),
        "retakes_found": len(proposed & known),
        "missed": sorted(known - proposed),
    }


def compare(other=None):
    cases = json.loads((HERE / "fixtures/retake-pairs.json").read_text())
    defaults = {c["case"]: pair(c, "review") for c in cases}
    result = {
        "cases": len(cases),
        "intended_removals": sum(c["remove"] for c in cases),
        "default_cuts": measure(cases, {k: s["status"] != "KEEP" for k, s in defaults.items()}),
        "review_flags_only": measure(cases, {k: "review" in s for k, s in defaults.items()}),
        "opt_in_cuts": measure(cases, {c["case"]: pair(c, "safe")["status"] != "KEEP" for c in cases}),
    }
    if other:
        result["external_proposals"] = measure(cases, json.loads(other.read_text(encoding="utf-8")))
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--proposals", type=Path, help="JSON mapping case names to a proposed first-line cut."
    )
    print(json.dumps(compare(parser.parse_args().proposals), indent=2))
