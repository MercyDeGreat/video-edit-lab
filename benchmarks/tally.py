"""Summarize paired A/B ratings without revealing the key or naming reviewers."""

import argparse
import csv
import json
from pathlib import Path

if __package__:
    from .blind_review import CRITERIA
else:
    from blind_review import CRITERIA


def summarize(path):
    pairs = {}
    with path.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        if not {"reviewer", "cut", *CRITERIA} <= set(reader.fieldnames or []):
            raise ValueError("Use the columns from the review pack.")
        for row in reader:
            who = (row.get("reviewer") or "").strip()
            cut = (row.get("cut") or "").strip().upper()
            if not who or cut not in ("A", "B"):
                raise ValueError(f"Missing reviewer or invalid cut at row {reader.line_num}.")
            pair = pairs.setdefault(who, {})
            if cut in pair:
                raise ValueError(f"Duplicate rating at row {reader.line_num}.")
            scores = {c: (row.get(c) or "").strip() for c in CRITERIA}
            if any(value not in {"", "1", "2", "3", "4", "5"} for value in scores.values()):
                raise ValueError(f"Use whole ratings from 1 to 5 at row {reader.line_num}.")
            pair[cut] = scores
    counts = {}
    for criterion in CRITERIA:
        totals = dict(A=0, B=0, tied=0, incomplete=0)
        for pair in pairs.values():
            a = pair.get("A", {}).get(criterion)
            b = pair.get("B", {}).get(criterion)
            if not a or not b:
                totals["incomplete"] += 1
            else:
                totals["tied" if a == b else "A" if int(a) > int(b) else "B"] += 1
        counts[criterion] = totals
    return {"reviewer_ids": len(pairs), "criteria": counts}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scores", type=Path)
    print(json.dumps(summarize(parser.parse_args().scores), indent=2))
