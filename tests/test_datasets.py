from __future__ import annotations

import pytest

from dutch_gov_mcp.clients.ckan import CKANClient
from dutch_gov_mcp.tools.datasets import (
    _shape_dataset,
    _shape_organization,
    _shape_resource,
    _truncate,
    _date,
)


def test_client_instantiates():
    c = CKANClient()
    assert c._base_url.endswith("/")


def test_truncate_none_and_long():
    assert _truncate(None) is None
    assert _truncate("") is None
    long = "x" * 600
    out = _truncate(long)
    assert out.endswith("…")
    assert len(out) <= 501


def test_date_strips_time():
    assert _date("2024-05-01T12:34:56") == "2024-05-01"
    assert _date("2024-05-01") == "2024-05-01"
    assert _date(None) is None


def test_shape_resource_picks_expected_fields():
    r = _shape_resource(
        {
            "id": "r1",
            "name": "data.csv",
            "format": "CSV",
            "url": "https://example/data.csv",
            "size": 123,
            "description": "hello",
            "revision_id": "should-be-dropped",
        }
    )
    assert r["id"] == "r1"
    assert r["format"] == "CSV"
    assert "revision_id" not in r


def test_shape_dataset_strips_internals_and_shapes_tags():
    d = _shape_dataset(
        {
            "name": "slug",
            "title": "Title",
            "notes": "hi",
            "organization": {"name": "cbs", "title": "CBS"},
            "tags": [{"display_name": "Economie", "name": "economie"}],
            "license_title": "CC-0",
            "num_resources": 2,
            "metadata_created": "2024-01-01T00:00:00",
            "metadata_modified": "2024-06-01T12:00:00",
            "creator_user_id": "strip",
            "revision_id": "strip",
            "state": "active",
            "type": "dataset",
            "resources": [{"id": "r", "name": "f", "format": "CSV", "url": "u"}],
        }
    )
    assert d["organization"] == "CBS"
    assert d["tags"] == ["Economie"]
    assert d["metadata_created"] == "2024-01-01"
    assert "creator_user_id" not in d
    assert "revision_id" not in d
    assert len(d["resources"]) == 1


def test_shape_organization_with_datasets():
    o = _shape_organization(
        {
            "name": "cbs",
            "title": "CBS",
            "description": "stats",
            "package_count": 3,
            "packages": [{"name": "x", "title": "X"}],
        },
        include_datasets=True,
    )
    assert o["datasets"] == [{"name": "x", "title": "X"}]


@pytest.mark.integration
async def test_live_search():
    async with CKANClient() as c:
        r = await c.search_packages("woningen", rows=1)
    assert r["count"] > 0
