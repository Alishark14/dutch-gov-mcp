from __future__ import annotations

import pytest

from dutch_gov_mcp.clients.cbs import CBSClient
from dutch_gov_mcp.tools.cbs import (
    _shape_dataset_summary,
    _strip_odata,
    _truncate,
)


def test_client_instantiates():
    c = CBSClient()
    assert c._catalog_url.endswith("/")
    assert c._data_url.endswith("/")


def test_truncate_long():
    out = _truncate("x" * 2000)
    assert out.endswith("…")
    assert len(out) <= 801


def test_strip_odata_keeps_data_cols():
    row = {
        "@odata.context": "ctx",
        "@odata.id": "id",
        "Measure": "M001",
        "Value": 42,
    }
    out = _strip_odata(row)
    assert out == {"Measure": "M001", "Value": 42}


def test_shape_dataset_summary_picks_id_and_title():
    d = _shape_dataset_summary(
        {
            "Identifier": "83765NED",
            "Title": "Kerncijfers",
            "ShortDescription": "short",
            "Frequency": "Yearly",
            "Period": "2017",
            "RecordCount": 100,
            "Modified": "2024-01-01T00:00:00",
            "Catalog": "CBS",
        }
    )
    assert d["Identifier"] == "83765NED"
    assert d["Modified"] == "2024-01-01"


@pytest.mark.integration
async def test_live_cbs_search():
    async with CBSClient() as c:
        results = await c.search_datasets("bevolking", max_results=1)
    assert results
    assert "Identifier" in results[0]
