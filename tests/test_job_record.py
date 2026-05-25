from linkedin_jobs_scraper.events import EventData

from job_searcher.models.export import build_jobs_json
from job_searcher.models.job import JobRecord


def test_from_event_data_splits_apply_links():
    data = EventData(
        job_id="123",
        title="Data Engineer",
        company="Acme",
        company_link="https://www.linkedin.com/company/acme",
        link="https://www.linkedin.com/jobs/view/123",
        apply_link="",
        description="Build pipelines",
        date_text="2 hours ago",
        insights=["Easy Apply", "Full-time"],
    )
    job = JobRecord.from_event_data(data)
    assert job.name == "Data Engineer"
    assert job.easy_apply_link == "https://www.linkedin.com/jobs/view/123"
    assert job.apply_link == ""
    assert job.date_posted == "2 hours ago"


def test_from_event_data_external_apply():
    data = EventData(
        title="Engineer",
        company="Corp",
        link="https://www.linkedin.com/jobs/view/99",
        apply_link="https://careers.corp.com/apply/99",
        insights=["Full-time"],
    )
    job = JobRecord.from_event_data(data)
    assert job.apply_link == "https://careers.corp.com/apply/99"
    assert job.easy_apply_link == ""


def test_to_json_dict_shape():
    job = JobRecord(
        job_id="1",
        name="Engineer",
        company="Acme",
        company_link="https://linkedin.com/company/acme",
        description="Desc",
        date_posted="1 day ago",
        apply_link="https://apply.example.com",
        easy_apply_link="",
    )
    d = job.to_json_dict()
    assert set(d.keys()) == {
        "name",
        "company",
        "company_link",
        "description",
        "date_posted",
        "apply_link",
        "easy_apply_link",
    }
    assert d["name"] == "Engineer"


def test_build_jobs_json_envelope():
    job = JobRecord(
        job_id="1",
        name="Engineer",
        company="Acme",
        company_link="",
        description="x",
        date_posted="today",
    )
    doc = build_jobs_json([job], source="test", search_query="DE", search_location="India")
    assert doc["job_count"] == 1
    assert doc["jobs"][0]["name"] == "Engineer"
    assert doc["search"]["location"] == "India"
