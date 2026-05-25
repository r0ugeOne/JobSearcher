"""Google Sheets API client helpers."""

import json
from pathlib import Path

import gspread
from google.oauth2.service_account import Credentials

from job_searcher.config import Settings

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive",
]


def service_account_email(credentials_path: Path) -> str:
    data = json.loads(credentials_path.read_text(encoding="utf-8"))
    return data["client_email"]


def open_spreadsheet(settings: Settings):
    if not settings.google_credentials_path.exists():
        raise FileNotFoundError(
            f"Google credentials not found at {settings.google_credentials_path}. "
            "See scripts/setup_google_auth.md"
        )

    creds = Credentials.from_service_account_file(
        str(settings.google_credentials_path),
        scopes=SCOPES,
    )
    client = gspread.authorize(creds)
    return client.open_by_key(settings.spreadsheet_id)


def verify_sheets_setup(settings: Settings) -> dict:
    """
    Validate credentials, spreadsheet access, and worksheet.
    Returns a dict suitable for printing to the user.
    """
    creds_path = settings.google_credentials_path
    if not creds_path.exists():
        return {
            "ok": False,
            "error": f"Missing credentials file: {creds_path}",
            "hint": "Download service account JSON → config/credentials.json",
        }

    email = service_account_email(creds_path)
    result = {
        "ok": True,
        "service_account_email": email,
        "spreadsheet_id": settings.spreadsheet_id,
        "worksheet_name": settings.worksheet_name,
    }

    try:
        spreadsheet = open_spreadsheet(settings)
        result["spreadsheet_title"] = spreadsheet.title
        result["spreadsheet_url"] = spreadsheet.url

        try:
            worksheet = spreadsheet.worksheet(settings.worksheet_name)
            result["worksheet_exists"] = True
            result["worksheet_rows"] = worksheet.row_count
        except gspread.WorksheetNotFound:
            result["worksheet_exists"] = False
            result["hint"] = (
                f"Tab {settings.worksheet_name!r} will be created on first run"
            )

    except gspread.exceptions.APIError as exc:
        result["ok"] = False
        result["error"] = str(exc)
        result["hint"] = (
            f"Share the spreadsheet with {email} as Editor "
            "(Share button in Google Sheets)"
        )
    except Exception as exc:
        result["ok"] = False
        result["error"] = str(exc)

    return result
