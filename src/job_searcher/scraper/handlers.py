"""Event handlers matching the linkedin-jobs-scraper README usage example."""

import logging
from dataclasses import dataclass, field

from linkedin_jobs_scraper.events import EventData, EventMetrics

from job_searcher.models.job import JobRecord

logger = logging.getLogger(__name__)


@dataclass
class ScrapeSession:
    jobs: list[JobRecord] = field(default_factory=list)
    errors: list[Exception] = field(default_factory=list)
    metrics_log: list[str] = field(default_factory=list)
    finished: bool = False


def build_event_handlers(session: ScrapeSession, *, verbose: bool = True):
    """Return on_data, on_metrics, on_error, on_end callables for scraper.on()."""

    def on_data(data: EventData) -> None:
        job = JobRecord.from_event_data(data)
        session.jobs.append(job)

        if verbose:
            print(
                "[ON_DATA]",
                job.name,
                job.company,
                job.company_link,
                job.date_posted,
                job.easy_apply_link or job.apply_link,
                len(job.description),
            )
        else:
            logger.info(
                "Job: %s @ %s (%s)",
                job.name,
                job.company,
                job.linkedin_job_link,
            )

    def on_metrics(metrics: EventMetrics) -> None:
        line = f"[ON_METRICS] {metrics}"
        session.metrics_log.append(str(metrics))
        if verbose:
            print(line)
        else:
            logger.info(line)

    def on_error(error: Exception) -> None:
        session.errors.append(error)
        if verbose:
            print("[ON_ERROR]", error)
        else:
            logger.error("Scraper error: %s", error)

    def on_end() -> None:
        session.finished = True
        if verbose:
            print("[ON_END]")
        else:
            logger.info("Scrape finished")

    return on_data, on_metrics, on_error, on_end
