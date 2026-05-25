"""Default queries from the linkedin-jobs-scraper README usage example."""

from linkedin_jobs_scraper.filters import (
    ExperienceLevelFilters,
    OnSiteOrRemoteFilters,
    RelevanceFilters,
    SalaryBaseFilters,
    TimeFilters,
    TypeFilters,
)
from linkedin_jobs_scraper.query import Query, QueryFilters, QueryOptions


def get_demo_queries() -> list[Query]:
    """Mirrors https://github.com/spinlud/py-linkedin-jobs-scraper#usage."""
    return [
        Query(
            options=QueryOptions(
                limit=27,
            )
        ),
        Query(
            query="Engineer",
            options=QueryOptions(
                locations=["United States", "Europe"],
                apply_link=True,
                skip_promoted_jobs=True,
                page_offset=2,
                limit=5,
                filters=QueryFilters(
                    company_jobs_url=(
                        "https://www.linkedin.com/jobs/search/?f_C=1441%2C17876832"
                        "%2C791962%2C2374003%2C18950635%2C16140%2C10440912&geoId=92000000"
                    ),
                    relevance=RelevanceFilters.RECENT,
                    time=TimeFilters.MONTH,
                    type=[TypeFilters.FULL_TIME, TypeFilters.INTERNSHIP],
                    on_site_or_remote=[OnSiteOrRemoteFilters.REMOTE],
                    experience=[ExperienceLevelFilters.MID_SENIOR],
                    base_salary=SalaryBaseFilters.SALARY_100K,
                ),
            ),
        ),
    ]
