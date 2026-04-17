from __future__ import annotations

import argparse
import json

from app.config import load_settings
from app.schemas import HotNotesRequest
from app.services.orchestrator import HotNotesOrchestrator


def run_skill(
    keyword: str,
    limit: int | None = None,
    top_n: int | None = None,
    adapter: str | None = None,
) -> dict:
    settings = load_settings()
    request = HotNotesRequest(
        keyword=keyword,
        limit=limit or settings.default_limit,
        top_n=top_n or settings.default_top_n,
        adapter=adapter,
    )
    response = HotNotesOrchestrator(settings=settings).run(request)
    return response.json_payload


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Analyze Xiaohongshu hot notes with mock data.")
    parser.add_argument("--keyword", required=True, help="Keyword to analyze.")
    parser.add_argument("--limit", type=int, default=None, help="Maximum notes to collect.")
    parser.add_argument("--top-n", type=int, default=None, help="Top N notes to output.")
    parser.add_argument(
        "--adapter",
        default=None,
        choices=["mock", "mediacrawler"],
        help="Adapter name.",
    )
    parser.add_argument(
        "--print-json",
        action="store_true",
        help="Print the final JSON payload.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    settings = load_settings()
    request = HotNotesRequest(
        keyword=args.keyword,
        limit=args.limit or settings.default_limit,
        top_n=args.top_n or settings.default_top_n,
        adapter=args.adapter,
    )
    response = HotNotesOrchestrator(settings=settings).run(request)
    print(f"Keyword: {response.keyword}")
    print(f"Adapter: {response.adapter}")
    print(f"Collected: {response.collected_count}")
    print(f"JSON: {response.json_path}")
    print(f"Markdown: {response.markdown_path}")
    if args.print_json:
        print(json.dumps(response.json_payload, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
