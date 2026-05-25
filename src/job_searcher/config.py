"""Application settings from environment variables."""

from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv
import os

PROJECT_ROOT = Path(__file__).resolve().parents[2]


@dataclass(frozen=True)
class ScraperSettings:
    li_at_cookie: str | None
    headless: bool
    slow_mo: float
    max_workers: int
    page_load_timeout: int
    chrome_executable_path: str | None
    chrome_binary_location: str | None
    log_level: str
    queries_path: Path


@dataclass(frozen=True)
class Settings(ScraperSettings):
    spreadsheet_id: str
    worksheet_name: str
    google_credentials_path: Path


def _load_env() -> None:
    load_dotenv(PROJECT_ROOT / ".env")


def _scraper_fields() -> ScraperSettings:
    return ScraperSettings(
        li_at_cookie=os.getenv("LI_AT_COOKIE") or None,
        headless=os.getenv("SCRAPER_HEADLESS", "true").lower() == "true",
        slow_mo=float(os.getenv("SCRAPER_SLOW_MO", "0.5")),
        max_workers=int(os.getenv("SCRAPER_MAX_WORKERS", "1")),
        page_load_timeout=int(os.getenv("SCRAPER_PAGE_LOAD_TIMEOUT", "40")),
        chrome_executable_path=os.getenv("SCRAPER_CHROME_EXECUTABLE_PATH") or None,
        chrome_binary_location=os.getenv("SCRAPER_CHROME_BINARY_LOCATION") or None,
        log_level=os.getenv("LOG_LEVEL", "INFO"),
        queries_path=PROJECT_ROOT / "config" / "queries.yaml",
    )


def load_scraper_settings() -> ScraperSettings:
    """Settings for scrape-only commands (no Google Sheets required)."""
    _load_env()
    return _scraper_fields()


def load_settings() -> Settings:
    """Full settings including Google Sheets (required for `run`)."""
    _load_env()

    spreadsheet_id = os.getenv("GOOGLE_SHEETS_SPREADSHEET_ID", "").strip()
    if not spreadsheet_id:
        raise ValueError(
            "GOOGLE_SHEETS_SPREADSHEET_ID is required. Copy .env.example to .env and set it."
        )

    creds = os.getenv(
        "GOOGLE_APPLICATION_CREDENTIALS",
        str(PROJECT_ROOT / "config" / "credentials.json"),
    )
    scraper = _scraper_fields()

    return Settings(
        li_at_cookie=scraper.li_at_cookie,
        headless=scraper.headless,
        slow_mo=scraper.slow_mo,
        max_workers=scraper.max_workers,
        page_load_timeout=scraper.page_load_timeout,
        chrome_executable_path=scraper.chrome_executable_path,
        chrome_binary_location=scraper.chrome_binary_location,
        log_level=scraper.log_level,
        queries_path=scraper.queries_path,
        spreadsheet_id=spreadsheet_id,
        worksheet_name=os.getenv("GOOGLE_SHEETS_WORKSHEET_NAME", "Jobs"),
        google_credentials_path=Path(creds),
    )
