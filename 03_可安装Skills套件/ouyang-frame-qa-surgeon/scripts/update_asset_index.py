#!/usr/bin/env python3
"""Maintain top-level asset-index.json whenever a video/audio/image asset is inspected or approved (Ouyang #3988-#3993)."""
import argparse
import json
import os
import math
import tempfile
from datetime import datetime


def main():
    parser = argparse.ArgumentParser(description="Register or query inspected media assets in top-level asset-index.json")
    parser.add_argument("--index", default="asset-index.json", help="Path to asset-index.json")
    parser.add_argument("--file", help="Asset file path to add/update")
    parser.add_argument("--tags", help="Comma-separated tags")
    parser.add_argument("--summary", help="Visual/audio content and rhythm summary")
    parser.add_argument("--status", choices=("approved", "previs", "archived"), help="New entries default to previs")
    parser.add_argument("--usable", nargs=2, type=float, action="append", metavar=("IN", "OUT"),
                        help="Usable source interval in seconds, end exclusive. Repeat to replace the interval list.")
    parser.add_argument("--issue", help="Time and defect to check before editing")
    parser.add_argument("--search", default="", help="Keyword to search existing index")
    args = parser.parse_args()

    if os.path.exists(args.index):
        with open(args.index, "r", encoding="utf-8") as f:
            db = json.load(f)
    else:
        db = {"project": "AI-Film", "created_at": datetime.now().isoformat(), "assets": []}

    if args.search:
        q = args.search.lower()
        hits = [a for a in db.get("assets", []) if q in json.dumps(a, ensure_ascii=False).lower()]
        print(json.dumps(hits, ensure_ascii=False, indent=2))
        return

    if not args.file:
        print(f"Total indexed assets: {len(db.get('assets', []))}")
        return

    rel_or_abs = args.file
    assets = db.setdefault("assets", [])
    entry = next((a for a in assets if a.get("file") == rel_or_abs), None)
    if entry is None:
        entry = {"file": rel_or_abs, "status": "previs", "tags": [], "summary": ""}
        assets.append(entry)
    if args.usable is not None:
        for start, end in args.usable:
            if not (0 <= start < end and math.isfinite(end)):
                parser.error("--usable needs finite seconds with 0 <= IN < OUT")
        entry["usable_seconds"] = sorted(args.usable)
    if args.tags is not None:
        entry["tags"] = [t.strip() for t in args.tags.split(",") if t.strip()]
    for field in ("summary", "status", "issue"):
        value = getattr(args, field)
        if value is not None:
            entry[field] = value
    entry["updated_at"] = datetime.now().isoformat()

    parent = os.path.dirname(os.path.abspath(args.index))
    os.makedirs(parent, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=parent) as tmp:
        staging = os.path.join(tmp, "index.json")
        with open(staging, "w", encoding="utf-8") as f:
            json.dump(db, f, ensure_ascii=False, indent=2)
        os.replace(staging, args.index)

    print(f"[OK] Indexed asset '{rel_or_abs}' (total={len(assets)}) in {os.path.abspath(args.index)}")


if __name__ == "__main__":
    main()
