"""Run LinkedinScraper with README-style event wiring."""

import logging
import os

from linkedin_jobs_scraper import LinkedinScraper
from linkedin_jobs_scraper.events import Events
from linkedin_jobs_scraper.query import Query

from job_searcher.config import ScraperSettings
from job_searcher.scraper.chrome_driver import resolve_chromedriver
from job_searcher.scraper.handlers import ScrapeSession, build_event_handlers

logger = logging.getLogger("li:scraper")


def run_linkedin_scraper(
    settings: ScraperSettings,
    queries: list[Query],
    *,
    verbose: bool = True,
) -> ScrapeSession:
    """
    Run the scraper using the same pattern as the official usage script:
    LinkedinScraper + Events.DATA / METRICS / ERROR / END listeners + run(queries).
    """
    if settings.li_at_cookie:
        os.environ["LI_AT_COOKIE"] = settings.li_at_cookie

    session = ScrapeSession()
    on_data, on_metrics, on_error, on_end = build_event_handlers(session, verbose=verbose)

    chromedriver_path = resolve_chromedriver(settings.chrome_executable_path)

    scraper = LinkedinScraper(
        chrome_executable_path=chromedriver_path,
        chrome_binary_location=settings.chrome_binary_location,
        chrome_options=None,
        headless=settings.headless,
        max_workers=settings.max_workers,
        slow_mo=settings.slow_mo,
        page_load_timeout=settings.page_load_timeout,
    )

    scraper.on(Events.DATA, on_data)
    scraper.on(Events.METRICS, on_metrics)
    scraper.on(Events.ERROR, on_error)
    scraper.on(Events.END, on_end)

    logger.info("Running %d query/queries", len(queries))
    scraper.run(queries)

    if session.errors and not session.jobs:
        raise RuntimeError(
            f"Scrape failed with {len(session.errors)} error(s)"
        ) from session.errors[0]

    return session
