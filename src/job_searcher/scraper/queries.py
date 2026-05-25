"""Load and build LinkedIn scraper Query objects from YAML."""

from enum import Enum
from pathlib import Path
from typing import Any, TypeVar

import yaml
from linkedin_jobs_scraper.filters import (
    ExperienceLevelFilters,
    IndustryFilters,
    OnSiteOrRemoteFilters,
    RelevanceFilters,
    SalaryBaseFilters,
    TimeFilters,
    TypeFilters,
)
from linkedin_jobs_scraper.query import Query, QueryFilters, QueryOptions

E = TypeVar("E", bound=Enum)

_ENUM_REGISTRY: dict[str, type[Enum]] = {
    "RelevanceFilters": RelevanceFilters,
    "TimeFilters": TimeFilters,
    "TypeFilters": TypeFilters,
    "ExperienceLevelFilters": ExperienceLevelFilters,
    "OnSiteOrRemoteFilters": OnSiteOrRemoteFilters,
    "IndustryFilters": IndustryFilters,
    "SalaryBaseFilters": SalaryBaseFilters,
}

_LIST_FILTER_KEYS = frozenset({"type", "experience", "on_site_or_remote", "industry"})
_SCALAR_FILTER_KEYS = frozenset({"relevance", "time", "base_salary", "company_jobs_url"})


def load_queries_from_yaml(path: Path) -> list[Query]:
    with path.open() as f:
        data = yaml.safe_load(f)

    raw_queries = data.get("queries", [])
    if not raw_queries:
        raise ValueError(f"No queries defined in {path}")

    return [_build_query(item) for item in raw_queries]


def _build_query(item: dict) -> Query:
    keyword = item.get("query")
    opts = dict(item.get("options") or {})
    filters_raw = opts.pop("filters", None)

    filters = QueryFilters(**_build_filters(filters_raw)) if filters_raw else None

    options = QueryOptions(
        locations=opts.get("locations"),
        limit=opts.get("limit"),
        apply_link=opts.get("apply_link", False),
        skip_promoted_jobs=opts.get("skip_promoted_jobs", False),
        page_offset=opts.get("page_offset", 0),
        filters=filters,
    )

    return Query(query=keyword, options=options) if keyword else Query(options=options)


def _build_filters(raw: dict) -> dict[str, Any]:
    resolved: dict[str, Any] = {}
    for key, value in raw.items():
        if key in _LIST_FILTER_KEYS:
            resolved[key] = _resolve_enum_list(value)
        elif key in _SCALAR_FILTER_KEYS:
            if key == "company_jobs_url":
                resolved[key] = value
            else:
                resolved[key] = _resolve_enum(value)
        else:
            resolved[key] = value
    return resolved


def _resolve_enum_list(values: list) -> list:
    return [_resolve_enum(v) for v in values]


def _resolve_enum(value: Any) -> Enum:
    if isinstance(value, Enum):
        return value
    if isinstance(value, dict):
        enum_name = value["enum"]
        member = value["value"]
        cls = _ENUM_REGISTRY[enum_name]
        return cls[member]
    if isinstance(value, str) and ":" in value:
        enum_name, member = value.split(":", 1)
        return _ENUM_REGISTRY[enum_name][member]
    if isinstance(value, str):
        for cls in _ENUM_REGISTRY.values():
            if value in cls.__members__:
                return cls[value]
        raise ValueError(f"Unknown filter enum member: {value}")
    raise ValueError(f"Cannot resolve filter value: {value!r}")
