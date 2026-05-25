"""Normalized job record for storage and export."""

from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from linkedin_jobs_scraper.events import EventData

_LINKEDIN_JOB_HOSTS = ("linkedin.com", "www.linkedin.com")


@dataclass
class JobRecord:
    job_id: str
    name: str
    company: str
    company_link: str
    description: str
    date_posted: str
    apply_link: str = ""
    easy_apply_link: str = ""
    linkedin_job_link: str = ""
    place: str = ""
    insights: list[str] = field(default_factory=list)

    @classmethod
    def from_event_data(cls, data: "EventData") -> "JobRecord":
        """Map scraper EventData to our export schema."""
        insights = list(data.insights or [])
        linkedin_job_link = (data.link or "").strip()
        raw_apply = (data.apply_link or "").strip()
        date_posted = (data.date_text or data.date or "").strip()

        apply_link, easy_apply_link = _split_apply_links(
            raw_apply=raw_apply,
            linkedin_job_link=linkedin_job_link,
            insights=insights,
        )

        return cls(
            job_id=str(data.job_id or ""),
            name=(data.title or "").strip(),
            company=(data.company or "").strip(),
            company_link=(data.company_link or "").strip(),
            description=(data.description or "").strip(),
            date_posted=date_posted,
            apply_link=apply_link,
            easy_apply_link=easy_apply_link,
            linkedin_job_link=linkedin_job_link,
            place=(data.place or "").strip(),
            insights=insights,
        )

    def to_json_dict(self) -> dict[str, Any]:
        """Structured JSON object for one job (user-facing export shape)."""
        return {
            "name": self.name,
            "company": self.company,
            "company_link": self.company_link,
            "description": self.description,
            "date_posted": self.date_posted,
            "apply_link": self.apply_link,
            "easy_apply_link": self.easy_apply_link,
        }

    def to_row(self) -> list[str]:
        """Row values matching SHEET_HEADERS in sheets/writer.py."""
        return [
            self.job_id,
            self.name,
            self.company,
            self.company_link,
            self.date_posted,
            self.apply_link,
            self.easy_apply_link,
            self.linkedin_job_link,
            self.place,
            self.description[:50000],
        ]


def _split_apply_links(
    *,
    raw_apply: str,
    linkedin_job_link: str,
    insights: list[str],
) -> tuple[str, str]:
    """
    Separate external apply URL from LinkedIn Easy Apply.

    - apply_link: off-site / company application URL
    - easy_apply_link: LinkedIn job page used for Easy Apply
    """
    easy_from_insights = _is_easy_apply(insights)
    external = raw_apply if raw_apply and not _is_linkedin_url(raw_apply) else ""
    easy = ""

    if linkedin_job_link and _is_linkedin_job_url(linkedin_job_link):
        if easy_from_insights or not external:
            easy = linkedin_job_link
        if external and not easy_from_insights:
            easy = ""

    if raw_apply and _is_linkedin_url(raw_apply) and not easy:
        easy = raw_apply

    return external, easy


def _is_easy_apply(insights: list[str]) -> bool:
    return any("easy apply" in insight.lower() for insight in insights)


def _is_linkedin_url(url: str) -> bool:
    lower = url.lower()
    return any(host in lower for host in _LINKEDIN_JOB_HOSTS)


def _is_linkedin_job_url(url: str) -> bool:
    lower = url.lower()
    return _is_linkedin_url(url) and "/jobs/" in lower
