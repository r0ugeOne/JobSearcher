from linkedin_jobs_scraper.filters import OnSiteOrRemoteFilters, TimeFilters

from job_searcher.scraper.queries import _resolve_enum


def test_resolve_enum_string_shorthand():
    assert _resolve_enum("REMOTE") is OnSiteOrRemoteFilters.REMOTE
    assert _resolve_enum("WEEK") is TimeFilters.WEEK


def test_resolve_enum_qualified_string():
    assert _resolve_enum("TimeFilters:MONTH").value == "r2592000"
