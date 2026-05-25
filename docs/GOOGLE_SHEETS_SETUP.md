# Google Sheets setup for JobSearcher

Follow these steps once. After that, `job-searcher run` scrapes LinkedIn and appends rows to your sheet.

## What you need

| Item | Purpose |
|------|---------|
| Google account | Owns the spreadsheet |
| Google Cloud project | API access for the bot |
| Service account JSON | `config/credentials.json` (never commit) |
| Google Sheet | Where jobs are stored |
| `.env` | Spreadsheet ID + paths |

---

## Step 1: Create a Google Sheet

1. Open [Google Sheets](https://sheets.google.com) and create a new spreadsheet (e.g. **JobSearcher – Data Engineering India**).
2. Copy the **Spreadsheet ID** from the URL:

   ```
   https://docs.google.com/spreadsheets/d/<SPREADSHEET_ID>/edit
   ```

   Example: if the URL is  
   `https://docs.google.com/spreadsheets/d/1abcXYZ_example_id/edit`  
   then `1abcXYZ_example_id` is your ID.

3. (Optional) Rename the first tab to `Jobs` — or set another name in `.env` as `GOOGLE_SHEETS_WORKSHEET_NAME`.

---

## Step 2: Google Cloud project & APIs

1. Go to [Google Cloud Console](https://console.cloud.google.com/).
2. Create a project (top bar) → **New Project** → name it e.g. `job-searcher`.
3. With that project selected, open **APIs & Services** → **Library**.
4. Enable:
   - **Google Sheets API**
   - **Google Drive API** (needed for gspread to open spreadsheets)

---

## Step 3: Service account & key

1. **APIs & Services** → **Credentials** → **Create credentials** → **Service account**.
2. Name it e.g. `job-searcher-bot` → **Create and continue** (roles optional for personal use) → **Done**.
3. Click the new service account → **Keys** → **Add key** → **Create new key** → **JSON** → download.
4. Move the file into this project:

   ```bash
   mv ~/Downloads/your-project-*.json config/credentials.json
   ```

5. Open `config/credentials.json` and copy the **`client_email`** value. It looks like:

   ```
   job-searcher-bot@your-project.iam.gserviceaccount.com
   ```

---

## Step 4: Share the sheet with the bot

The service account is a separate “user” — it only sees sheets shared with it.

1. Open your Google Sheet.
2. Click **Share**.
3. Paste the **service account email** (`client_email` from the JSON).
4. Role: **Editor**.
5. Uncheck “Notify people” (it’s a robot) → **Share**.

---

## Step 5: Configure `.env`

```bash
cp .env.example .env
```

Edit `.env`:

```env
# Required for job-searcher run
GOOGLE_SHEETS_SPREADSHEET_ID=paste_your_spreadsheet_id_here
GOOGLE_SHEETS_WORKSHEET_NAME=Jobs
GOOGLE_APPLICATION_CREDENTIALS=./config/credentials.json

# LinkedIn (you already use this for authenticated scraping)
LI_AT_COOKIE=your_li_at_cookie_value
```

---

## Step 6: Verify connection

```bash
source .venv/bin/activate
job-searcher sheets-check
```

You should see:

- `service_account_email`
- `spreadsheet_title`
- `spreadsheet_url`
- `worksheet_name`

If this fails:

| Error | Fix |
|-------|-----|
| Credentials file not found | Put JSON at `config/credentials.json` |
| Spreadsheet not found | Wrong `GOOGLE_SHEETS_SPREADSHEET_ID` |
| Permission denied | Share sheet with service account email as **Editor** |
| API not enabled | Enable Sheets + Drive APIs in Cloud Console |

---

## Step 7: Run the full pipeline

```bash
job-searcher run
```

This will:

1. Scrape jobs from `config/queries.yaml` (your Data Engineering / India / last 24h search).
2. Save a JSON backup under `data/jobs_<timestamp>.json`.
3. Append **new** jobs to the sheet (deduped by `job_id`).

### Sheet columns (same as JSON)

| Column | Description |
|--------|-------------|
| `name` | Job title |
| `company` | Company name |
| `company_link` | LinkedIn company URL |
| `date_posted` | e.g. “3 hours ago” |
| `apply_link` | External apply URL |
| `easy_apply_link` | LinkedIn Easy Apply job URL |
| `linkedin_job_link` | LinkedIn job posting URL |
| `place` | Location |
| `description` | Job description text |
| `job_id` | LinkedIn job ID (used to avoid duplicates) |

---

## Commands reference

```bash
job-searcher sheets-check    # test Google setup only
job-searcher run             # scrape + JSON + Google Sheet
job-searcher prototype       # scrape + JSON only (no Google)
```

---

## Security notes

- Do **not** commit `config/credentials.json` or `.env` (already in `.gitignore`).
- Rotate the service account key if it leaks: Cloud Console → Keys → delete old → create new.
- `LI_AT_COOKIE` is your LinkedIn session — treat it like a password.
