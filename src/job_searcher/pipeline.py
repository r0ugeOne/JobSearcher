"""Orchestrates scraping, JSON backup, and Google Sheets export."""

import json
import logging
from datetime import datetime, timezone
from pathlib import Path

from job_searcher.config import PROJECT_ROOT, Settings
from job_searcher.models.export import build_jobs_json
from job_searcher.scraper.linkedin import scrape_jobs
from job_searcher.scraper.queries import load_queries_from_yaml
from job_searcher.sheets.writer import append_jobs, tab_url

logger = logging.getLogger(__name__)


def _search_meta_from_queries(queries) -> tuple[str | None, str | None]:
    if not queries:
        return None, None
    q = queries[0]
    locations = q.options.locations if q.options else None
    location = locations[0] if locations else None
    return q.query or None, location


def _save_json_backup(
    jobs,
    *,
    source: str,
    search_query: str | None,
    search_location: str | None,
    output: Path | None = None,
) -> Path:
    if output is None:
        output = (
            PROJECT_ROOT
            / "data"
            / f"jobs_{datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')}.json"
        )
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    payload = build_jobs_json(
        jobs,
        source=source,
        search_query=search_query,
        search_location=search_location,
    )
    output.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    return output


def run_pipeline(
    settings: Settings,
    queries_path: str | Path | None = None,
    *,
    json_output: Path | None = None,
    save_json: bool = True,
) -> None:
    path = Path(queries_path) if queries_path else settings.queries_path
    queries = load_queries_from_yaml(path)
    source = str(path)
    search_query, search_location = _search_meta_from_queries(queries)

    logger.info("Starting scrape with %d query/queries", len(queries))
    jobs = scrape_jobs(settings, queries, verbose=False)

    logger.info("Scraped %d job(s)", len(jobs))

    if save_json and jobs:
        json_path = _save_json_backup(
            jobs,
            source=source,
            search_query=search_query,
            search_location=search_location,
            output=json_output,
        )
        logger.info("JSON backup saved to %s", json_path)

    added = append_jobs(settings, jobs)
    url = tab_url(settings)

    print()
    print(f"Scraped:  {len(jobs)} job(s)")
    print(f"Added:    {added} new row(s) to tab '{settings.worksheet_name}'")
    print(f"Open:     {url}")
    print("          (use the tab named above — not Sheet1, unless that is your tab)")
    if save_json and jobs:
        print(f"JSON:     {json_path}")
    print("Done")
