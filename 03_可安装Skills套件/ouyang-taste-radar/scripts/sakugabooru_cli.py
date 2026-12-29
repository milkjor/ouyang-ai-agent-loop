#!/usr/bin/env python3
"""Zero-dependency CLI client for the free Sakugabooru public API (https://www.sakugabooru.com/).

Supports discovering exact animation technique/artist/series tags, searching tagged sakuga
reference clips, and optionally downloading clips politely for AI visual/terminology alignment.
"""
import argparse
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

BASE_URL = "https://www.sakugabooru.com"
USER_AGENT = "OuyangAIAgentLoop-SakugabooruCLI/1.0 (https://github.com/milkjor/ouyang-ai-agent-loop)"


def _get_json(path: str, params: dict, timeout: float = 20.0):
    query = urllib.parse.urlencode(params)
    url = f"{BASE_URL}{path}?{query}" if query else f"{BASE_URL}{path}"
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _safe_filename(name: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]+", "_", name).strip("_") or "clip"


def cmd_search(args: argparse.Namespace) -> int:
    params = {"tags": args.tags, "limit": max(1, min(args.limit, 40)), "page": max(1, args.page)}
    posts = _get_json("/post.json", params, timeout=args.timeout)
    if not isinstance(posts, list):
        print(f"Unexpected response format: {type(posts).__name__}", file=sys.stderr)
        return 1

    results = []
    for p in posts:
        pid = p.get("id")
        file_url = p.get("file_url") or ""
        if file_url.startswith("//"):
            file_url = "https:" + file_url
        item = {
            "id": pid,
            "score": p.get("score"),
            "rating": p.get("rating"),
            "file_ext": p.get("file_ext"),
            "size": f"{p.get('width')}x{p.get('height')}",
            "tags": p.get("tags", ""),
            "source": p.get("source", ""),
            "file_url": file_url,
            "post_url": f"{BASE_URL}/post/show/{pid}" if pid else "",
        }
        results.append(item)

    if args.out:
        os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
        print(f"[OK] Saved {len(results)} posts to {args.out}")
    elif args.json:
        print(json.dumps(results, ensure_ascii=False, indent=2))
    else:
        print(f"Found {len(results)} post(s) for tags='{args.tags}' (page {args.page}):")
        for r in results:
            tag_preview = " ".join(r["tags"].split()[:12])
            print(f"  - id={r['id']} | {r['file_ext']} {r['size']} | score={r['score']} | {r['post_url']}")
            print(f"    tags: {tag_preview}")
            if r["file_url"]:
                print(f"    file: {r['file_url']}")
    return 0


def cmd_tags(args: argparse.Namespace) -> int:
    params = {"name": args.name, "limit": max(1, min(args.limit, 50)), "order": args.order}
    tags = _get_json("/tag.json", params, timeout=args.timeout)
    if not isinstance(tags, list):
        print(f"Unexpected response format: {type(tags).__name__}", file=sys.stderr)
        return 1

    type_map = {0: "general", 1: "artist", 3: "series", 4: "character", 5: "meta"}
    if args.json:
        print(json.dumps(tags, ensure_ascii=False, indent=2))
    else:
        print(f"Found {len(tags)} tag(s) matching '{args.name}':")
        for t in tags:
            tname = type_map.get(t.get("type"), str(t.get("type")))
            print(f"  - {t.get('name')} ({tname}, count={t.get('count')})")
    return 0


def cmd_download(args: argparse.Namespace) -> int:
    os.makedirs(args.out_dir, exist_ok=True)
    posts = _get_json("/post.json", {"tags": f"id:{args.id}", "limit": 1}, timeout=args.timeout)
    if not posts:
        print(f"Post id={args.id} not found.", file=sys.stderr)
        return 1
    p = posts[0]
    file_url = p.get("file_url") or ""
    if file_url.startswith("//"):
        file_url = "https:" + file_url
    if not file_url:
        print(f"Post id={args.id} has no downloadable file_url.", file=sys.stderr)
        return 1

    ext = _safe_filename(p.get("file_ext") or "mp4")
    out_path = os.path.join(args.out_dir, f"sakuga_{args.id}.{ext}")
    if args.delay > 0:
        time.sleep(args.delay)

    req = urllib.request.Request(file_url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=args.timeout) as resp, open(out_path, "wb") as f:
        while True:
            chunk = resp.read(65536)
            if not chunk:
                break
            f.write(chunk)

    meta_path = os.path.join(args.out_dir, f"sakuga_{args.id}.json")
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(
            {
                "id": p.get("id"),
                "tags": p.get("tags", ""),
                "source": p.get("source", ""),
                "post_url": f"{BASE_URL}/post/show/{p.get('id')}",
                "file_url": file_url,
                "local_file": out_path,
            },
            f,
            ensure_ascii=False,
            indent=2,
        )
    print(f"[OK] Downloaded: {out_path} ({os.path.getsize(out_path)} B)")
    print(f"[OK] Metadata:   {meta_path}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Search and download tagged animation reference clips via Sakugabooru public API."
    )
    parser.add_argument("--timeout", type=float, default=20.0, help="HTTP request timeout in seconds")
    sub = parser.add_subparsers(dest="command", required=True)

    p_search = sub.add_parser("search", help="Search posts by space-separated Sakugabooru tags")
    p_search.add_argument("--tags", required=True, help='Tags query, e.g. "impact_frames" or "smears effects"')
    p_search.add_argument("--limit", type=int, default=5, help="Max results (1-40)")
    p_search.add_argument("--page", type=int, default=1, help="Page number (1-indexed)")
    p_search.add_argument("--json", action="store_true", help="Print JSON array to stdout")
    p_search.add_argument("--out", default="", help="Optional path to save JSON results")
    p_search.set_defaults(func=cmd_search)

    p_tags = sub.add_parser("tags", help="Search exact Sakugabooru tag names")
    p_tags.add_argument("--name", required=True, help='Partial tag name, e.g. "smear" or "impact"')
    p_tags.add_argument("--limit", type=int, default=15, help="Max tags (1-50)")
    p_tags.add_argument("--order", choices=["count", "name", "date"], default="count", help="Sort order")
    p_tags.add_argument("--json", action="store_true", help="Print JSON array to stdout")
    p_tags.set_defaults(func=cmd_tags)

    p_dl = sub.add_parser("download", help="Download a specific Sakugabooru post and its tag metadata")
    p_dl.add_argument("--id", type=int, required=True, help="Sakugabooru post ID")
    p_dl.add_argument("--out-dir", default="references/sakuga_clips", help="Output directory")
    p_dl.add_argument("--delay", type=float, default=1.0, help="Polite delay before download (seconds)")
    p_dl.set_defaults(func=cmd_download)
    return parser


def main() -> int:
    args = build_parser().parse_args()
    try:
        return args.func(args)
    except urllib.error.HTTPError as e:
        print(f"HTTP error {e.code} from Sakugabooru API: {e.reason}", file=sys.stderr)
        return 2
    except urllib.error.URLError as e:
        print(f"Network error accessing Sakugabooru API: {e.reason}", file=sys.stderr)
        return 3


if __name__ == "__main__":
    raise SystemExit(main())
