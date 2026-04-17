from __future__ import annotations

import argparse
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.config import load_settings
from app.schemas import HotNotesRequest
from app.services.orchestrator import HotNotesOrchestrator


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run the xiaohongshu-hot-notes mock demo.")
    parser.add_argument("--keyword", required=True, help="Keyword to analyze.")
    parser.add_argument("--limit", type=int, default=None, help="Maximum notes to collect.")
    parser.add_argument("--top-n", type=int, default=None, help="Top N notes to return.")
    parser.add_argument(
        "--adapter",
        default="mock",
        choices=["mock", "mediacrawler"],
        help="Adapter to use. Default is mock.",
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
    print("=== xiaohongshu-hot-notes ===")
    print(f"keyword: {response.keyword}")
    print(f"adapter: {response.adapter}")
    print(f"collected: {response.collected_count}")
    print(f"json: {response.json_path}")
    print(f"markdown: {response.markdown_path}")
    print("top notes:")
    for index, note in enumerate(response.json_payload["top_notes"], start=1):
        print(f"  {index}. {note['title']} | score={note['hot_score']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
