# Google Sheets setup (quick link)

Full step-by-step guide: **[docs/GOOGLE_SHEETS_SETUP.md](../docs/GOOGLE_SHEETS_SETUP.md)**

Quick checklist:

1. Create a Google Sheet → copy **Spreadsheet ID** from the URL.
2. Google Cloud → enable **Sheets API** + **Drive API**.
3. Create **Service Account** → download JSON → save as `config/credentials.json`.
4. **Share** the sheet with the service account `client_email` as **Editor**.
5. Set `GOOGLE_SHEETS_SPREADSHEET_ID` in `.env`.
6. Run: `job-searcher sheets-check` then `job-searcher run`.
