#!/usr/bin/env python3
"""Print Chrome / ChromeDriver versions and the path JobSearcher will use."""

import shutil
import subprocess
import sys

from job_searcher.scraper.chrome_driver import resolve_chromedriver


def main() -> None:
    print("=== System ===")
    which = shutil.which("chromedriver")
    if which:
        out = subprocess.run([which, "--version"], capture_output=True, text=True, check=False)
        print(f"PATH chromedriver: {which}")
        print(f"  {out.stdout.strip() or out.stderr.strip()}")
    else:
        print("PATH chromedriver: (not found)")

    try:
        chrome = subprocess.run(
            ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "--version"],
            capture_output=True,
            text=True,
            check=True,
        )
        print(f"Google Chrome: {chrome.stdout.strip()}")
    except (subprocess.SubprocessError, FileNotFoundError):
        print("Google Chrome: (not found at default macOS path)")

    print("\n=== JobSearcher will use ===")
    try:
        path = resolve_chromedriver()
        out = subprocess.run([path, "--version"], capture_output=True, text=True, check=True)
        print(f"{path}")
        print(f"  {out.stdout.strip()}")
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
