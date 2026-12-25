#!/usr/bin/env python3
"""
Video Edit Lab: Persistent Style Card & Sound Library Manager (asset_library.py)

Cross-project JSON database (default ~/.video-edit-lab/library.json) that stores:
  - Verified real recorded sounds imported from sound_library_catalog.json (or Markdown fallback)
  - Extracted creator Style Cards imported from analyze_reference.py JSON reports
  - Project usage history to enforce the zero-single-track-reuse rule via --exclude-recent N

Author: Video Edit Lab (@MercyDeGreat)
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional


DEFAULT_DB_PATH = Path.home() / ".video-edit-lab" / "library.json"


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def empty_db() -> Dict[str, Any]:
    return {
        "schema_version": "1.0",
        "tool": "video-edit-lab/asset_library.py",
        "created_at": utc_now_iso(),
        "updated_at": utc_now_iso(),
        "sounds": [],
        "styles": [],
        "usage_log": [],
    }


def load_db(db_path: Path) -> Dict[str, Any]:
    if not db_path.exists():
        raise FileNotFoundError(f"Library DB not found: {db_path}. Run 'init' first.")
    return json.loads(db_path.read_text(encoding="utf-8"))


def save_db(db_path: Path, data: Dict[str, Any]) -> None:
    data["updated_at"] = utc_now_iso()
    db_path.parent.mkdir(parents=True, exist_ok=True)
    db_path.write_text(json.dumps(data, indent=2), encoding="utf-8")


def slugify(text: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return s or "style"


def parse_markdown_catalog(md_path: Path) -> List[Dict[str, Any]]:
    """Fallback parser for docs/sound_library_catalog.md tables."""
    sounds: List[Dict[str, Any]] = []
    current_family = "uncategorized"
    for line in md_path.read_text(encoding="utf-8").splitlines():
        h = re.match(r"^##+\s+(.+)$", line.strip())
        if h:
            current_family = slugify(h.group(1))
            continue
        if line.strip().startswith("|") and not re.match(r"^\|\s*[-:]+", line.strip()):
            cells = [c.strip().strip(chr(96)) for c in line.strip().strip("|").split("|")]
            if len(cells) >= 3 and re.match(r"^[A-Z]{1,3}\d{2,3}$", cells[0]):
                bpm_val = None
                for cell in cells:
                    m_bpm = re.search(r"(\d+(?:\.\d+)?)\s*BPM", cell, re.I)
                    if m_bpm:
                        bpm_val = float(m_bpm.group(1))
                        break
                sounds.append({
                    "id": cells[0],
                    "title": cells[1],
                    "family": current_family,
                    "bpm": bpm_val,
                    "license": cells[3] if len(cells) > 3 else "",
                    "vibe_tags": [],
                    "best_use_case": cells[-1] if len(cells) > 2 else "",
                    "path": "",
                })
    return sounds


def cmd_init(args: argparse.Namespace) -> int:
    db_path = Path(args.db).expanduser().resolve()
    if db_path.exists() and not args.force:
        print(f"OK: Library already initialized at {db_path}")
        return 0
    save_db(db_path, empty_db())
    print(f"OK: Initialized Video Edit Lab asset library at {db_path}")
    return 0


def cmd_import_sounds(args: argparse.Namespace) -> int:
    db_path = Path(args.db).expanduser().resolve()
    db = load_db(db_path) if db_path.exists() else empty_db()
    cat_path = Path(args.catalog).expanduser().resolve()
    if not cat_path.exists():
        print(f"ERROR: Catalog file not found: {cat_path}", file=sys.stderr)
        return 1

    incoming: List[Dict[str, Any]] = []
    if cat_path.suffix.lower() == ".json":
        raw = json.loads(cat_path.read_text(encoding="utf-8"))
        raw_list = raw.get("sounds", raw) if isinstance(raw, dict) else raw
        for item in raw_list:
            incoming.append({
                "id": str(item.get("id", "")),
                "title": str(item.get("title", item.get("filename", ""))),
                "family": str(item.get("category", item.get("family", "uncategorized"))),
                "filename": str(item.get("filename", "")),
                "path": str(item.get("path", "")),
                "artist_or_source": str(item.get("artist_or_source", "")),
                "license": str(item.get("license", "")),
                "duration_s": item.get("duration_s"),
                "lufs": item.get("lufs"),
                "true_peak_dbtp": item.get("true_peak_dbtp"),
                "bpm": item.get("bpm_if_music", item.get("bpm")),
                "vibe_tags": list(item.get("vibe_tags", [])),
                "best_use_case": str(item.get("best_use_case", "")),
                "sha256": str(item.get("sha256", "")),
            })
    else:
        incoming = parse_markdown_catalog(cat_path)

    existing_by_id = {s["id"]: s for s in db["sounds"]}
    added = 0
    updated = 0
    for s in incoming:
        sid = s["id"]
        if not sid:
            continue
        if sid in existing_by_id:
            existing_by_id[sid].update(s)
            updated += 1
        else:
            existing_by_id[sid] = s
            added += 1

    db["sounds"] = sorted(existing_by_id.values(), key=lambda x: x["id"])
    save_db(db_path, db)
    print(f"OK: Imported sounds from {cat_path.name} (added={added}, updated={updated}, total={len(db['sounds'])})")
    return 0


def cmd_add_style(args: argparse.Namespace) -> int:
    db_path = Path(args.db).expanduser().resolve()
    db = load_db(db_path) if db_path.exists() else empty_db()
    src = Path(args.from_json).expanduser().resolve()
    if not src.exists():
        print(f"ERROR: Reference analysis JSON not found: {src}", file=sys.stderr)
        return 1

    report = json.loads(src.read_text(encoding="utf-8"))
    meta = report.get("metadata", {})
    cuts = report.get("cuts", {})
    beats = report.get("beats", {})
    loud = report.get("loudness", {})
    rec = report.get("recommendation", {})

    style_id = f"STYLE-{slugify(args.name)}"
    tags = [t.strip() for t in (args.tags or "").split(",") if t.strip()]

    vmeta = meta.get("video", meta)
    card = {
        "id": style_id,
        "name": args.name,
        "tags": tags,
        "source_file": meta.get("filename", meta.get("file", src.name)),
        "resolution": f"{vmeta.get('width', 0)}x{vmeta.get('height', 0)}",
        "fps": vmeta.get("fps"),
        "duration_s": meta.get("duration_s"),
        "cut_count": cuts.get("total_cuts", cuts.get("cut_count")),
        "avg_shot_length_s": cuts.get("avg_shot_length_s"),
        "bpm": beats.get("tempo_bpm", beats.get("bpm")),
        "beat_aligned_pct": beats.get("beat_sync_pct", beats.get("beat_aligned_pct")),
        "integrated_lufs": loud.get("integrated_lufs"),
        "true_peak_dbtp": loud.get("true_peak_dbtp"),
        "lra_lu": loud.get("lra_lu"),
        "sync_law": rec.get("sync_law"),
        "rationale": rec.get("rationale"),
        "added_at": utc_now_iso(),
    }

    db["styles"] = [s for s in db["styles"] if s["id"] != style_id]
    db["styles"].append(card)
    save_db(db_path, db)
    print(
        f"OK: Saved Style Card '{card['name']}' ({style_id}) | "
        f"ASL={card['avg_shot_length_s']}s | BPM={card['bpm']} | Law={card['sync_law']}"
    )
    return 0


def cmd_mark_used(args: argparse.Namespace) -> int:
    db_path = Path(args.db).expanduser().resolve()
    db = load_db(db_path)

    known_ids = {s["id"] for s in db["sounds"]} | {s["id"] for s in db["styles"]}
    if args.id not in known_ids:
        print(f"ERROR: Asset ID '{args.id}' not found in library.", file=sys.stderr)
        return 1

    entry = {
        "id": args.id,
        "project": args.project,
        "used_at": utc_now_iso(),
    }
    db["usage_log"].append(entry)
    save_db(db_path, db)
    print(f"OK: Logged usage of {args.id} in project '{args.project}' at {entry['used_at']}")
    return 0


def cmd_search(args: argparse.Namespace) -> int:
    db_path = Path(args.db).expanduser().resolve()
    db = load_db(db_path)

    excluded_ids = set()
    if args.exclude_recent > 0 and db.get("usage_log"):
        recent_ids: List[str] = []
        for entry in reversed(db["usage_log"]):
            aid = entry["id"]
            if aid not in recent_ids:
                recent_ids.append(aid)
            if len(recent_ids) >= args.exclude_recent:
                break
        excluded_ids = set(recent_ids)

    results: List[Dict[str, Any]] = []
    q = (args.query or "").lower().strip()
    fam = (args.family or "").lower().strip()

    if args.type in ("sound", "all"):
        for s in db["sounds"]:
            if s["id"] in excluded_ids:
                continue
            if fam and fam not in str(s.get("family", "")).lower():
                continue
            bpm = s.get("bpm")
            if args.bpm_min is not None and (bpm is None or float(bpm) < args.bpm_min):
                continue
            if args.bpm_max is not None and (bpm is None or float(bpm) > args.bpm_max):
                continue
            if q:
                blob = " ".join([
                    str(s.get("id", "")),
                    str(s.get("title", "")),
                    str(s.get("family", "")),
                    " ".join(s.get("vibe_tags", [])),
                    str(s.get("best_use_case", "")),
                ]).lower()
                if q not in blob:
                    continue
            results.append({"type": "sound", **s})

    if args.type in ("style", "all"):
        for st in db["styles"]:
            if st["id"] in excluded_ids:
                continue
            if fam:
                continue
            bpm = st.get("bpm")
            if args.bpm_min is not None and (bpm is None or float(bpm) < args.bpm_min):
                continue
            if args.bpm_max is not None and (bpm is None or float(bpm) > args.bpm_max):
                continue
            if q:
                blob = " ".join([
                    str(st.get("id", "")),
                    str(st.get("name", "")),
                    " ".join(st.get("tags", [])),
                    str(st.get("sync_law", "")),
                ]).lower()
                if q not in blob:
                    continue
            results.append({"type": "style", **st})

    if args.json_out:
        print(json.dumps(results[: args.limit], indent=2))
        return 0

    print(
        f"Found {len(results)} match(es)"
        + (f" (excluded {len(excluded_ids)} recently used: {', '.join(sorted(excluded_ids))})" if excluded_ids else "")
    )
    for item in results[: args.limit]:
        if item["type"] == "sound":
            bpm_str = f"{item['bpm']} BPM" if item.get("bpm") else "SFX/Foley"
            print(f"  [{item['id']}] {item['title']} | {item['family']} | {bpm_str} | {item.get('best_use_case', '')}")
        else:
            print(f"  [{item['id']}] {item['name']} | ASL={item.get('avg_shot_length_s')}s | BPM={item.get('bpm')} | {item.get('sync_law')}")
    return 0


def cmd_stats(args: argparse.Namespace) -> int:
    db_path = Path(args.db).expanduser().resolve()
    db = load_db(db_path)

    fam_counts = Counter(s.get("family", "uncategorized") for s in db["sounds"])
    print(f"Video Edit Lab Asset Library: {db_path}")
    print(f"  Total Sounds: {len(db['sounds'])}")
    print(f"  Total Styles: {len(db['styles'])}")
    print(f"  Usage Events: {len(db['usage_log'])}")
    if fam_counts:
        print("  Sounds by Family:")
        for fam, cnt in sorted(fam_counts.items()):
            print(f"    - {fam}: {cnt}")
    if db["usage_log"]:
        print("  Most Recently Used:")
        for entry in db["usage_log"][-5:][::-1]:
            print(f"    - {entry['id']} in '{entry['project']}' ({entry['used_at']})")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Persistent cross-project Style Card & Sound Library manager with anti-reuse tracking."
    )
    parser.add_argument("--db", default=str(DEFAULT_DB_PATH), help=f"Path to JSON library DB (default: {DEFAULT_DB_PATH})")
    sub = parser.add_subparsers(dest="command", required=True)

    p_init = sub.add_parser("init", help="Initialize an empty asset library database")
    p_init.add_argument("--force", action="store_true", help="Overwrite existing DB")
    p_init.set_defaults(func=cmd_init)

    p_imp = sub.add_parser("import-sounds", help="Import sound catalog JSON or Markdown table")
    p_imp.add_argument("--catalog", required=True, help="Path to sound_library_catalog.json or .md")
    p_imp.set_defaults(func=cmd_import_sounds)

    p_style = sub.add_parser("add-style", help="Save a Style Card from analyze_reference.py JSON")
    p_style.add_argument("--from-json", required=True, help="Path to analyze_reference.py output JSON")
    p_style.add_argument("--name", required=True, help="Human-readable Style Card label")
    p_style.add_argument("--tags", help="Comma-separated tags (e.g. dark-ui,linear,24fps)")
    p_style.set_defaults(func=cmd_add_style)

    p_search = sub.add_parser("search", help="Search sounds or styles with recent-use exclusion")
    p_search.add_argument("--type", choices=("sound", "style", "all"), default="sound", help="Asset type (default: sound)")
    p_search.add_argument("--family", help="Filter sound family substring (e.g. music, foley, whoosh)")
    p_search.add_argument("--bpm-min", type=float, help="Minimum BPM filter")
    p_search.add_argument("--bpm-max", type=float, help="Maximum BPM filter")
    p_search.add_argument("--query", help="Free-text substring search")
    p_search.add_argument("--exclude-recent", type=int, default=0, help="Exclude the last N recently used assets")
    p_search.add_argument("--limit", type=int, default=25, help="Max results to print (default: 25)")
    p_search.add_argument("--json", dest="json_out", action="store_true", help="Print results as JSON")
    p_search.set_defaults(func=cmd_search)

    p_used = sub.add_parser("mark-used", help="Record that an asset was used in a project")
    p_used.add_argument("--id", required=True, help="Asset ID (e.g. M01 or STYLE-...)")
    p_used.add_argument("--project", required=True, help="Project name")
    p_used.set_defaults(func=cmd_mark_used)

    p_stats = sub.add_parser("stats", help="Show library summary counts and recent usage")
    p_stats.set_defaults(func=cmd_stats)

    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
