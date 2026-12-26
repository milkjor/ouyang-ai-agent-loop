#!/usr/bin/env python3
"""Maintain top-level asset-index.json whenever a video/audio/image asset is inspected or approved (Ouyang #3988-#3993)."""
import argparse
import json
import os
from datetime import datetime


def main():
    parser = argparse.ArgumentParser(description="Register or query inspected media assets in top-level asset-index.json")
    parser.add_argument("--index", default="asset-index.json", help="Path to asset-index.json")
    parser.add_argument("--file", help="Asset file path to add/update")
    parser.add_argument("--tags", default="", help="Comma-separated tags")
    parser.add_argument("--summary", default="", help="Visual/audio content & rhythm summary")
    parser.add_argument("--status", default="approved", help="approved | previs | archived")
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
    tag_list = [t.strip() for t in args.tags.split(",") if t.strip()]
    entry = {
        "file": rel_or_abs,
        "status": args.status,
        "tags": tag_list,
        "summary": args.summary,
        "updated_at": datetime.now().isoformat(),
    }

    assets = [a for a in db.get("assets", []) if a.get("file") != rel_or_abs]
    assets.append(entry)
    db["assets"] = assets

    with open(args.index, "w", encoding="utf-8") as f:
        json.dump(db, f, ensure_ascii=False, indent=2)
    print(f"[OK] Indexed asset '{rel_or_abs}' (total={len(assets)}) in {os.path.abspath(args.index)}")


if __name__ == "__main__":
    main()
