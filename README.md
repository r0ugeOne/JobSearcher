# JobSearcher

Scrape public LinkedIn job listings and append them to a Google Sheet.

Uses [py-linkedin-jobs-scraper](https://github.com/spinlud/py-linkedin-jobs-scraper) for extraction and [gspread](https://github.com/burnash/gspread) for Google Sheets.

> **Disclaimer:** LinkedIn data is for personal or educational use only. Respect LinkedIn's terms of service and rate limits.

## Project layout

```
JobSearcher/
├── config/                 # Credentials & search config (not committed)
│   ├── credentials.json    # Google service account (gitignored)
│   └── queries.yaml        # LinkedIn search queries
├── data/                   # Optional local exports
├── logs/                   # Runtime logs
├── scripts/                # One-off helpers
├── src/job_searcher/       # Application package
│   ├── scraper/            # LinkedIn extraction
│   ├── sheets/             # Google Sheets writer
│   ├── models/             # Shared data types
│   └── cli.py              # Entry point
└── tests/
```

## Setup

1. **Python 3.10+** and **Google Chrome**. ChromeDriver is auto-resolved (see `python scripts/check_chrome.py`). If you hit a version mismatch, upgrade or unlink Homebrew's stale `chromedriver` (`brew upgrade chromedriver` or `brew unlink chromedriver`).

2. Create a virtual environment and install dependencies:

   ```bash
   python -m venv .venv
   source .venv/bin/activate
   pip install -e ".[dev]"
   ```

3. Copy environment template and fill in values:

   ```bash
   cp .env.example .env
   ```

4. **Google Sheets** — full guide: **[docs/GOOGLE_SHEETS_SETUP.md](docs/GOOGLE_SHEETS_SETUP.md)**

   ```bash
   job-searcher sheets-check   # after config/credentials.json + .env
   job-searcher run            # scrape → JSON + sheet
   ```

5. **LinkedIn** (if anonymous mode fails in your environment)
   - Set `LI_AT_COOKIE` from your browser's `li_at` cookie (see scraper README).

6. Edit `config/queries.yaml` with your search terms and filters.

## Usage

### Prototype (scrape only, no Google Sheets)

Uses the [official usage example](https://github.com/spinlud/py-linkedin-jobs-scraper#usage) queries and prints `[ON_DATA]`, `[ON_METRICS]`, `[ON_ERROR]`, `[ON_END]` to the console:

```bash
job-searcher prototype
# or
python scripts/run_prototype.py
```

Optional: custom queries YAML, skip JSON export:

```bash
job-searcher prototype --queries config/queries.yaml
job-searcher prototype --no-save
```

### Full pipeline (scrape → JSON + Google Sheet)

Requires Google setup (see [docs/GOOGLE_SHEETS_SETUP.md](docs/GOOGLE_SHEETS_SETUP.md)):

```bash
job-searcher sheets-check   # verify credentials + sheet access
job-searcher run            # uses config/queries.yaml
```

Also writes `data/jobs_<timestamp>.json` with the same structured fields as the prototype.

## Configuration

| Variable | Description |
|----------|-------------|
| `LI_AT_COOKIE` | LinkedIn session cookie (optional) |
| `GOOGLE_SHEETS_SPREADSHEET_ID` | Target spreadsheet ID from the URL |
| `GOOGLE_SHEETS_WORKSHEET_NAME` | Tab name (default: `Jobs`) |
| `GOOGLE_APPLICATION_CREDENTIALS` | Path to service account JSON |
| `SCRAPER_*` | Headless, slow_mo, workers, timeouts |

## License

MIT
