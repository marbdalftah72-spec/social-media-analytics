"""Command-line interface.

Examples:
  python -m social_analytics demo
  python -m social_analytics analyze data.json --format markdown
  python -m social_analytics analyze data.csv --format json --out report.json
  python -m social_analytics search data.json analytics --platform twitter
  python -m social_analytics export data.json posts.csv
"""
from __future__ import annotations
import argparse, json, sys
from pathlib import Path
from .api import SocialAnalyticsAPI
from .config import Config
from .ingest import parse_file
from .sample_data import sample_posts
from .store import PostStore
from .export import write_export

def _load_api(path, brand):
    api = SocialAnalyticsAPI(config=Config(brand=brand))
    if path:
        posts, errors = parse_file(path)
        for error in errors:
            print(f"warning: skipped row {error['index']}: {error['error']}", file=sys.stderr)
        api.store.add_many(posts)
    else:
        api.store.add_many(sample_posts())
    return api

def build_parser():
    parser = argparse.ArgumentParser(prog="social-analytics", description="Social media analytics toolkit")
    parser.add_argument("--brand", default="My Brand", help="brand name used in reports")
    sub = parser.add_subparsers(dest="command", required=True)
    demo = sub.add_parser("demo", help="run the built-in sample dataset")
    demo.add_argument("--format", choices=["markdown", "html", "text", "json"], default="markdown")
    analyze = sub.add_parser("analyze", help="analyse a JSON/CSV file of posts")
    analyze.add_argument("file"); analyze.add_argument("--format", choices=["markdown", "html", "text", "json"], default="markdown")
    analyze.add_argument("--out", help="write output to this file instead of stdout")
    search = sub.add_parser("search", help="search posts in a file")
    search.add_argument("file"); search.add_argument("query", nargs="?", default="")
    search.add_argument("--platform"); search.add_argument("--hashtag"); search.add_argument("--limit", type=int, default=20)
    stats = sub.add_parser("stats", help="print headline stats as JSON")
    stats.add_argument("file", nargs="?")
    export = sub.add_parser("export", help="export posts to CSV/JSON")
    export.add_argument("file"); export.add_argument("out")
    return parser

def _emit(api, fmt, out=None):
    content = json.dumps(api.dashboard(), indent=2) if fmt == "json" else api.report(fmt)
    if out:
        Path(out).write_text(content, encoding="utf-8"); print(f"wrote {out}")
    else:
        print(content)
    return 0

def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        if args.command == "demo":
            return _emit(_load_api(None, args.brand), args.format)
        if args.command == "analyze":
            return _emit(_load_api(args.file, args.brand), args.format, args.out)
        if args.command == "search":
            api = _load_api(args.file, args.brand)
            results = api.search(query=args.query, platform=args.platform, hashtag=args.hashtag, limit=args.limit)
            print(json.dumps(results, indent=2)); return 0
        if args.command == "stats":
            api = _load_api(args.file, args.brand); dash = api.dashboard()
            print(json.dumps({"totals": dash["totals"], "engagement_rate": dash["engagement_rate"],
                              "sentiment": dash["sentiment"]}, indent=2)); return 0
        if args.command == "export":
            api = _load_api(args.file, args.brand)
            print(f"wrote {write_export(api.store.all(), args.out)}"); return 0
    except (ValueError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr); return 2
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
