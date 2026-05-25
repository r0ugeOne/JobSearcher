from pathlib import Path

import pytest
from linkedin_jobs_scraper.query import Query

from job_searcher.scraper.queries import load_queries_from_yaml

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def test_load_queries_from_default_config():
    path = PROJECT_ROOT / "config" / "queries.yaml"
    queries = load_queries_from_yaml(path)
    assert len(queries) >= 1
    assert isinstance(queries[0], Query)
    assert queries[0].query
    assert queries[0].options.locations
    assert queries[0].options.filters.time.value == "r86400"  # DAY = last 24h


def test_load_queries_empty_raises(tmp_path):
    path = tmp_path / "empty.yaml"
    path.write_text("queries: []\n")
    with pytest.raises(ValueError, match="No queries"):
        load_queries_from_yaml(path)
