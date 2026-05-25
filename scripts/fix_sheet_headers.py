#!/usr/bin/env python3
"""
One-time fix: write header row to row 1 on the configured worksheet.

Run if a previous scrape appended jobs without column headers.
Does not delete existing rows — only sets A1:J1 to the standard headers.
"""

from job_searcher.config import load_settings
from job_searcher.sheets.writer import SHEET_HEADERS, _ensure_header_row, _get_worksheet, tab_url


def main() -> None:
    settings = load_settings()
    worksheet = _get_worksheet(settings)
    before = len(worksheet.get_all_values())
    _ensure_header_row(worksheet)
    print(f"Tab: {settings.worksheet_name}")
    print(f"Rows with data (approx): {before}")
    print(f"Headers set on row 1: {SHEET_HEADERS}")
    print(f"Open: {tab_url(settings)}")


if __name__ == "__main__":
    main()
