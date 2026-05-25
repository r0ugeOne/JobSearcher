"""Append job rows to a Google Sheet."""

import json
import logging

import gspread
from google.oauth2.service_account import Credentials

from job_searcher.config import Settings
from job_searcher.models.job import JobRecord

logger = logging.getLogger(__name__)

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive",
]

# Same fields as JSON export (+ job_id for dedup, linkedin_job_link, place)
SHEET_HEADERS = [
    "job_id",
    "name",
    "company",
    "company_link",
    "date_posted",
    "apply_link",
    "easy_apply_link",
    "linkedin_job_link",
    "place",
    "description",
]


def spreadsheet_url(spreadsheet_id: str, worksheet_id: int | None = None) -> str:
    url = f"https://docs.google.com/spreadsheets/d/{spreadsheet_id}/edit"
    if worksheet_id is not None:
        url += f"#gid={worksheet_id}"
    return url


def _authorize(settings: Settings):
    if not settings.google_credentials_path.exists():
        raise FileNotFoundError(
            f"Google credentials not found at {settings.google_credentials_path}. "
            "See docs/GOOGLE_SHEETS_SETUP.md"
        )

    creds = Credentials.from_service_account_file(
        str(settings.google_credentials_path),
        scopes=SCOPES,
    )
    return gspread.authorize(creds)


def verify_google_sheets(settings: Settings) -> dict[str, str]:
    """
    Test API access and return connection details.
    Raises on misconfiguration (missing creds, sheet not shared, wrong ID).
    """
    client = _authorize(settings)
    spreadsheet = client.open_by_key(settings.spreadsheet_id)

    try:
        worksheet = spreadsheet.worksheet(settings.worksheet_name)
    except gspread.WorksheetNotFound:
        worksheet = spreadsheet.add_worksheet(
            title=settings.worksheet_name,
            rows=1000,
            cols=len(SHEET_HEADERS),
        )

    email = json.loads(settings.google_credentials_path.read_text()).get(
        "client_email", "(unknown)"
    )

    return {
        "service_account_email": email,
        "spreadsheet_title": spreadsheet.title,
        "spreadsheet_id": settings.spreadsheet_id,
        "spreadsheet_url": spreadsheet_url(settings.spreadsheet_id, worksheet.id),
        "worksheet_name": worksheet.title,
        "worksheet_gid": str(worksheet.id),
        "data_rows": str(max(0, len(worksheet.get_all_values()) - 1)),
    }


def tab_url(settings: Settings) -> str:
    """Direct link to the configured worksheet tab (includes #gid=)."""
    worksheet = _get_worksheet(settings)
    return spreadsheet_url(settings.spreadsheet_id, worksheet.id)


def _get_worksheet(settings: Settings):
    client = _authorize(settings)
    spreadsheet = client.open_by_key(settings.spreadsheet_id)
    try:
        return spreadsheet.worksheet(settings.worksheet_name)
    except gspread.WorksheetNotFound:
        logger.info("Creating worksheet %r", settings.worksheet_name)
        return spreadsheet.add_worksheet(
            title=settings.worksheet_name,
            rows=1000,
            cols=len(SHEET_HEADERS),
        )


def _existing_job_ids(worksheet) -> set[str]:
    """Read job_id column, skipping the header row when present."""
    values = worksheet.get_all_values()
    if not values:
        return set()
    start = 1 if values[0] == SHEET_HEADERS else 0
    return {row[0] for row in values[start:] if row and row[0]}


def _ensure_header_row(worksheet) -> None:
    """
    Write column headers to row 1 when the sheet is empty or row 1 is not the header.

    Google Sheets reports row_count=1000 on a new tab even when visually empty;
    row_values(1) is [] so we must use get_all_values() instead.
    """
    values = worksheet.get_all_values()
    if not values:
        worksheet.update([SHEET_HEADERS], "A1", value_input_option="USER_ENTERED")
        logger.info("Wrote header row to empty sheet")
        return

    if values[0] == SHEET_HEADERS:
        return

    # Row 1 exists but is not our header (often blank or old layout)
    if len(values[0]) < len(SHEET_HEADERS) or values[0][0] != "job_id":
        worksheet.update([SHEET_HEADERS], "A1", value_input_option="USER_ENTERED")
        logger.info("Wrote header row to row 1 (sheet had content without headers)")


def append_jobs(settings: Settings, jobs: list[JobRecord]) -> int:
    """Append new jobs to the sheet. Returns number of rows added."""
    if not jobs:
        logger.warning("No jobs to write")
        return 0

    worksheet = _get_worksheet(settings)
    values = worksheet.get_all_values()

    new_jobs = [job for job in jobs if job.job_id]
    if not new_jobs:
        logger.warning("No jobs with job_id to write")
        return 0

    # Completely empty tab: write header + all rows in one shot (reliable)
    if not values:
        rows = [SHEET_HEADERS] + [job.to_row() for job in new_jobs]
        worksheet.update(rows, "A1", value_input_option="USER_ENTERED")
        logger.info(
            "Wrote header + %d job row(s) to sheet %r",
            len(new_jobs),
            settings.worksheet_name,
        )
        return len(new_jobs)

    _ensure_header_row(worksheet)
    existing_ids = _existing_job_ids(worksheet)
    new_rows = [job.to_row() for job in new_jobs if job.job_id not in existing_ids]
    skipped = len(new_jobs) - len(new_rows)

    if skipped:
        logger.info("Skipped %d duplicate job(s) already in sheet", skipped)

    if new_rows:
        worksheet.append_rows(new_rows, value_input_option="USER_ENTERED")
        logger.info("Appended %d row(s) to sheet %r", len(new_rows), settings.worksheet_name)

    return len(new_rows)
