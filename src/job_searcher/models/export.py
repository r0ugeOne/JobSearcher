"""Build structured JSON documents from scraped jobs."""

from datetime import datetime, timezone
from typing import Any

from job_searcher.models.job import JobRecord


def build_jobs_json(
    jobs: list[JobRecord],
    *,
    source: str,
    search_query: str | None = None,
    search_location: str | None = None,
) -> dict[str, Any]:
    """Top-level JSON envelope written to data/*.json."""
    return {
        "scraped_at": datetime.now(timezone.utc).isoformat(),
        "source": source,
        "search": {
            "query": search_query,
            "location": search_location,
        },
        "job_count": len(jobs),
        "jobs": [job.to_json_dict() for job in jobs],
    }
