from linkedin_jobs_scraper.query import Query

from job_searcher.scraper.demo_queries import get_demo_queries


def test_demo_queries_match_readme_example():
    queries = get_demo_queries()
    assert len(queries) == 2
    assert isinstance(queries[0], Query)
    assert queries[0].options.limit == 27
    assert queries[1].query == "Engineer"
    assert queries[1].options.limit == 5
    assert queries[1].options.apply_link is True
    filters = queries[1].options.filters
    assert filters is not None
    assert filters.relevance.value == "DD"  # RECENT
