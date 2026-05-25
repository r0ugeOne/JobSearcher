"""Command-line entry point."""

import argparse
import logging
import sys

from job_searcher.config import load_scraper_settings, load_settings
from job_searcher.pipeline import run_pipeline
from job_searcher.prototype import run_prototype
from job_searcher.sheets.writer import verify_google_sheets


def _configure_logging(level: str) -> None:
    logging.basicConfig(level=getattr(logging, level.upper(), logging.INFO))
    logging.getLogger("li:scraper").setLevel(getattr(logging, level.upper(), logging.INFO))


def _cmd_sheets_check(settings) -> None:
    info = verify_google_sheets(settings)
    print("Google Sheets connection OK\n")
    for key, value in info.items():
        print(f"  {key}: {value}")
    print("\nShare your spreadsheet with the service account email above (Editor access).")


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Scrape LinkedIn jobs into Google Sheets")
    subparsers = parser.add_subparsers(dest="command", required=True)

    run_parser = subparsers.add_parser(
        "run",
        help="Scrape LinkedIn jobs → JSON backup + Google Sheet",
    )
    run_parser.add_argument(
        "--queries",
        default=None,
        help="Path to queries YAML (default: config/queries.yaml)",
    )
    run_parser.add_argument(
        "--json-output",
        default=None,
        help="Path for JSON backup (default: data/jobs_<timestamp>.json)",
    )
    run_parser.add_argument(
        "--no-json",
        action="store_true",
        help="Skip writing a local JSON backup",
    )

    subparsers.add_parser(
        "sheets-check",
        help="Verify Google service account can access your spreadsheet",
    )

    proto_parser = subparsers.add_parser(
        "prototype",
        help="Scrape only (config/queries.yaml); optional JSON to stdout",
    )
    proto_parser.add_argument(
        "--queries",
        default=None,
        help="Path to queries YAML (default: config/queries.yaml)",
    )
    proto_parser.add_argument(
        "--demo",
        action="store_true",
        help="Use the README library demo queries instead of config/queries.yaml",
    )
    proto_parser.add_argument(
        "--output",
        default=None,
        help="JSON path (default: data/jobs_<timestamp>.json)",
    )
    proto_parser.add_argument(
        "--no-save",
        action="store_true",
        help="Do not write a JSON file under data/",
    )
    proto_parser.add_argument(
        "--print-json",
        action="store_true",
        help="Also print the full structured JSON to stdout",
    )
    proto_parser.add_argument(
        "--quiet",
        action="store_true",
        help="Less console noise during scrape (no [ON_DATA] lines)",
    )

    args = parser.parse_args(argv)

    if args.command == "run":
        settings = load_settings()
        _configure_logging(settings.log_level)
        run_pipeline(
            settings,
            queries_path=args.queries,
            json_output=args.json_output,
            save_json=not args.no_json,
        )
    elif args.command == "sheets-check":
        settings = load_settings()
        _configure_logging(settings.log_level)
        try:
            _cmd_sheets_check(settings)
        except Exception as exc:
            print(f"Google Sheets check failed: {exc}", file=sys.stderr)
            sys.exit(1)
    elif args.command == "prototype":
        settings = load_scraper_settings()
        _configure_logging(settings.log_level)
        run_prototype(
            queries_path=args.queries,
            use_demo=args.demo,
            output=args.output,
            verbose=not args.quiet,
            print_json=args.print_json,
            save=not args.no_save,
        )
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
