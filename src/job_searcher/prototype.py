"""Scrape-only prototype (no Google Sheets). Uses config/queries.yaml by default."""

import json
import logging
from datetime import datetime, timezone
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()
from job_searcher.config import PROJECT_ROOT, load_scraper_settings
from job_searcher.models.export import build_jobs_json
from job_searcher.scraper.demo_queries import get_demo_queries
from job_searcher.scraper.queries import load_queries_from_yaml
from job_searcher.scraper.runner import run_linkedin_scraper

logger = logging.getLogger(__name__)


def _search_meta_from_queries(queries) -> tuple[str | None, str | None]:
    if not queries:
        return None, None
    q = queries[0]
    locations = q.options.locations if q.options else None
    location = locations[0] if locations else None
    return q.query or None, location


def run_prototype(
    *,
    queries_path: str | Path | None = None,
    use_demo: bool = False,
    output: Path | None = None,
    verbose: bool = True,
    print_json: bool = False,
    save: bool = True,
) -> Path | None:
    """
    Run the LinkedIn scraper with official event handlers printed to the console.

    By default uses config/queries.yaml. Pass use_demo=True or --demo for the README example.
    Writes structured JSON: name, company_link, description, date_posted, apply_link, easy_apply_link.
    """
    settings = load_scraper_settings()

    if queries_path:
        queries = load_queries_from_yaml(Path(queries_path))
        source = str(queries_path)
    elif use_demo:
        queries = get_demo_queries()
        source = "demo (README usage example)"
    else:
        queries = load_queries_from_yaml(settings.queries_path)
        source = str(settings.queries_path)

    search_query, search_location = _search_meta_from_queries(queries)

    logger.info("Prototype scrape — queries from %s", source)

    session = run_linkedin_scraper(settings, queries, verbose=verbose)

    print()
    print(f"Collected {len(session.jobs)} job(s)")
    if session.metrics_log:
        print(f"Metrics pages: {len(session.metrics_log)}")
    if session.errors:
        print(f"Errors: {len(session.errors)}")

    if not session.jobs:
        return None

    payload = build_jobs_json(
        session.jobs,
        source=source,
        search_query=search_query,
        search_location=search_location,
    )

    if print_json:
        print(json.dumps(payload, indent=2, ensure_ascii=False))

    if not save:
        return None

    if output is None:
        output = (
            PROJECT_ROOT
            / "data"
            / f"jobs_{datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')}.json"
        )

    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(
        json.dumps(payload, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    print(f"Saved structured JSON to {output}")
    return output
