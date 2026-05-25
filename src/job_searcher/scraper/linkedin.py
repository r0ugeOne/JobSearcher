"""LinkedIn job scraping via linkedin-jobs-scraper."""

from linkedin_jobs_scraper.query import Query

from job_searcher.config import ScraperSettings
from job_searcher.models.job import JobRecord
from job_searcher.scraper.runner import run_linkedin_scraper


def scrape_jobs(
    settings: ScraperSettings,
    queries: list[Query],
    *,
    verbose: bool = False,
) -> list[JobRecord]:
    session = run_linkedin_scraper(settings, queries, verbose=verbose)
    return session.jobs
