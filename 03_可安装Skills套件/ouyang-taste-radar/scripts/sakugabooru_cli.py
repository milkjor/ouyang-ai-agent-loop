#!/usr/bin/env python3
"""Read Sakugabooru's public JSON API without a login or third-party packages."""
import argparse
import hashlib
import http.client
import json
import math
import os
from pathlib import Path
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request

BASE_URL = "https://www.sakugabooru.com"
USER_AGENT = "OuyangAIAgentLoop-SakugabooruCLI/1.1 (https://github.com/milkjor/ouyang-ai-agent-loop)"
# Exact tokens only. Keep native tags, exclusions and metatags intact.
ALIASES = {
    "冲击帧": "impact_frames", "拖影": "smears", "角色表演": "character_acting",
    "人物表演": "character_acting", "打斗": "fighting", "奔跑": "running",
    "头发": "hair", "布料": "fabric", "烟雾": "smoke", "火焰": "fire",
    "碎片": "debris", "液体": "liquid", "特效": "effects",
    "背景作画": "background_animation", "中村丰": "yutaka_nakamura",
}
VIDEO_EXTS = {"mp4", "webm", "mov", "m4v"}
IMAGE_EXTS = {"jpg", "jpeg", "png", "gif", "webp", "avif"}


def translate(query):
    terms = []
    for word in query.split():
        prefix = "-" if word.startswith("-") else ""
        name = word[len(prefix):]
        terms.append(prefix + ALIASES.get(name, name))
    if not terms:
        raise ValueError("A tag or tag fragment is required.")
    return " ".join(terms)


def site_url(value):
    if not value:
        return ""
    parts = urllib.parse.urlsplit(urllib.parse.urljoin(BASE_URL + "/", value))
    if parts.netloc.lower() not in {"sakugabooru.com", "www.sakugabooru.com"} or parts.scheme not in {"http", "https"}:
        raise ValueError("Unexpected media URL outside Sakugabooru.")
    return parts._replace(scheme="https").geturl()


class SiteRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return super().redirect_request(req, fp, code, msg, headers, site_url(newurl))


def request(url, timeout, accept):
    req = urllib.request.Request(site_url(url), headers={"User-Agent": USER_AGENT, "Accept": accept})
    return urllib.request.build_opener(SiteRedirect()).open(req, timeout=timeout)


def get_list(path, params, timeout):
    with request(path + "?" + urllib.parse.urlencode(params), timeout, "application/json") as response:
        try:
            rows = json.load(response)
        except ValueError as exc:
            raise ValueError("Expected JSON from Sakugabooru. Check connectivity or retry later.") from exc
    if not isinstance(rows, list) or not all(isinstance(r, dict) and isinstance(r.get("id"), int) for r in rows):
        raise ValueError("Unexpected Sakugabooru API response. Check the query or retry later.")
    return rows


def post_info(p):
    result = {k: p.get(k) for k in ("id", "score", "rating", "file_ext", "file_size", "md5", "width", "height")}
    result.update(
        size=f"{p['width']}x{p['height']}" if p.get("width") and p.get("height") else "",
        tags=p.get("tags") or "", source=p.get("source") or "",
        file_url=site_url(p.get("file_url")), preview_url=site_url(p.get("preview_url")),
        post_url=f"{BASE_URL}/post/show/{p['id']}",
    )
    return result


def lookup(post_id, timeout):
    rows = get_list("/post.json", {"tags": f"id:{post_id}", "limit": 1}, timeout)
    if not rows or rows[0]["id"] != post_id:
        raise ValueError(f"No matching post for id={post_id}.")
    return post_info(rows[0])


def save_json(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
        output = Path(tmp) / "result.json"
        output.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        output.replace(path)


def download(args):
    post = lookup(args.id, args.timeout)
    ext = (post["file_ext"] or "").lower()
    if not post["file_url"] or ext not in VIDEO_EXTS | IMAGE_EXTS:
        raise ValueError("No supported media for this post.")
    folder = Path(args.out_dir)
    media = folder / f"sakuga_{args.id}.{ext}"
    meta = media.with_suffix(".json")
    if not args.force and (media.exists() or meta.exists()):
        raise FileExistsError(f"Existing media or metadata in {folder}. Use --force to replace.")
    folder.mkdir(parents=True, exist_ok=True)
    time.sleep(args.delay)
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        target = Path(tmp) / media.name
        digest = hashlib.md5(usedforsecurity=False)  # API-provided file integrity checksum
        with request(post["file_url"], args.timeout, "*/*") as response, target.open("wb") as out:
            if response.headers.get_content_type() == "text/html":
                raise ValueError("The file endpoint returned HTML instead of media.")
            while chunk := response.read(65536):
                digest.update(chunk)
                out.write(chunk)
        size = target.stat().st_size
        if not size or (post["file_size"] and size != post["file_size"]):
            raise ValueError("Incomplete download: file size mismatch.")
        if post["md5"] and digest.hexdigest() != post["md5"].lower():
            raise ValueError("Download failed the site's file checksum.")
        post["local_file"] = str(media)
        save_json(Path(tmp) / meta.name, post)
        target.replace(media)
        (Path(tmp) / meta.name).replace(meta)
    print(f"[OK] Downloaded {media} ({size} bytes)\n[OK] Metadata: {meta}")


def run(args):
    if args.command == "download":
        return download(args)
    if args.command == "aliases":
        data = ALIASES
    elif args.command == "tags":
        # The live /tag.json matches fragments with name; name_pattern can return unrelated tags.
        params = dict(name=translate(args.name), limit=args.limit, page=args.page, order=args.order)
        data = get_list("/tag.json", params, args.timeout)
    elif args.command == "search":
        params = dict(tags=translate(args.tags), limit=args.limit, page=args.page)
        data = [post_info(p) for p in get_list("/post.json", params, args.timeout)]
    else:
        data = lookup(args.id, args.timeout)

    if args.out:
        save_json(args.out, data)
        print(f"[OK] Saved {args.out}", file=sys.stderr if args.json else sys.stdout)
    if args.json:
        print(json.dumps(data, ensure_ascii=False, indent=2))
    elif not args.out:
        if args.command == "aliases":
            for zh, tag in data.items():
                print(f"{zh}\t{tag}")
        elif args.command == "tags":
            types = {0: "general", 1: "artist", 3: "series", 4: "character"}
            for t in data:
                kind = types.get(t.get("type"), t.get("type"))
                print(f"{t['name']}\tcount={t.get('count')}\ttype={kind}\tid={t['id']}")
        else:
            for p in data if isinstance(data, list) else [data]:
                print(f"id={p['id']} | {p['file_ext']} {p['size']} | score={p['score']} | {p['post_url']}")
                print(f"  tags: {p['tags']}")
                if p["source"]:
                    print(f"  source: {p['source']}")
                if p["file_url"]:
                    print(f"  file: {p['file_url']}")
        if not data:
            print("No matches.")


def positive_int(text):
    n = int(text)
    if n < 1:
        raise argparse.ArgumentTypeError("expected a positive integer")
    return n


def build_parser():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--timeout", type=float, default=20, help="HTTP timeout in seconds (default 20)")
    sub = parser.add_subparsers(dest="command", required=True)
    aliases = sub.add_parser("aliases", help="List supported Chinese shorthand offline")
    tags = sub.add_parser("tags", help="Find tags by name fragment")
    tags.add_argument("--name", required=True, help="Example: impact")
    tags.add_argument("--order", choices=["count", "name", "date"], default="count")
    search = sub.add_parser("search", help="Find posts by space-separated tags or Chinese shorthand")
    search.add_argument("--tags", required=True, help='Example: "冲击帧 rating:s order:score"')
    show = sub.add_parser("show", help="Inspect one post without downloading media")
    dl = sub.add_parser("download", help="Save one media file and its metadata")
    dl.add_argument("--out-dir", default="references/sakuga_clips")
    dl.add_argument("--delay", type=float, default=1, help="Seconds to wait before fetching media")
    dl.add_argument("--force", action="store_true", help="Replace existing media and metadata")
    for action in (show, dl):
        action.add_argument("--id", type=positive_int, required=True, help="Post ID")
    for action, default in ((tags, 15), (search, 5)):
        action.add_argument("--limit", type=positive_int, default=default, help="Results per page (1-100)")
        action.add_argument("--page", type=positive_int, default=1)
    for action in (aliases, tags, search, show):
        action.add_argument("--json", action="store_true", help="Print JSON to stdout")
        action.add_argument("--out", help="Write UTF-8 JSON to this file")
    for action in (tags, search, show, dl):
        action.add_argument("--timeout", type=float, default=argparse.SUPPRESS, help="HTTP timeout in seconds")
    return parser


def main():
    parser = build_parser()
    args = parser.parse_args()
    if not math.isfinite(args.timeout) or args.timeout <= 0:
        parser.error("--timeout must be a positive finite number")
    if getattr(args, "limit", 1) > 100:
        parser.error("--limit must be between 1 and 100")
    if args.command == "download" and (not math.isfinite(args.delay) or args.delay < 0):
        parser.error("--delay must be a non-negative finite number")
    try:
        run(args)
        return 0
    except urllib.error.HTTPError as exc:
        hint = " Retry later." if exc.code in (421, 429, 503) else ""
        print(f"Sakugabooru HTTP {exc.code}: {exc.reason}.{hint}", file=sys.stderr)
        return 2
    except (urllib.error.URLError, TimeoutError, http.client.HTTPException) as exc:
        print(f"Sakugabooru network error: {exc}", file=sys.stderr)
        return 3
    except (OSError, ValueError, KeyError, OverflowError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main())
