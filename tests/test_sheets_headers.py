from job_searcher.models.job import JobRecord
from job_searcher.sheets.writer import SHEET_HEADERS


def test_to_row_matches_sheet_headers():
    job = JobRecord(
        job_id="123",
        name="Data Engineer",
        company="Acme",
        company_link="https://linkedin.com/company/acme",
        description="Desc",
        date_posted="1h ago",
        apply_link="https://apply.example.com",
        easy_apply_link="https://linkedin.com/jobs/view/123",
        linkedin_job_link="https://linkedin.com/jobs/view/123",
        place="India",
    )
    assert len(job.to_row()) == len(SHEET_HEADERS)
