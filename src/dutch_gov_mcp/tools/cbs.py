from __future__ import annotations

from typing import Any

from fastmcp import FastMCP

from dutch_gov_mcp.clients.cbs import CBSClient

_DESC_MAX = 800


def _truncate(text: Any) -> str | None:
    if text in (None, ""):
        return None
    s = str(text).strip()
    if len(s) > _DESC_MAX:
        return s[:_DESC_MAX].rstrip() + "…"
    return s


def _date(value: Any) -> str | None:
    if not value:
        return None
    s = str(value)
    return s[:10] if "T" in s else s


def _shape_dataset_summary(d: dict) -> dict:
    return {
        "Identifier": d.get("Identifier"),
        "Title": d.get("Title"),
        "ShortDescription": _truncate(d.get("ShortDescription")),
        "Frequency": d.get("Frequency"),
        "Period": d.get("Period"),
        "RecordCount": d.get("RecordCount"),
        "Modified": _date(d.get("Modified")),
        "Catalog": d.get("Catalog"),
    }


def _strip_odata(row: dict) -> dict:
    return {k: v for k, v in row.items() if not k.startswith("@odata.")}


def register_tools(mcp: FastMCP, client: CBSClient) -> None:
    @mcp.tool()
    async def search_cbs_datasets(query: str, max_results: int = 10) -> list[dict]:
        """Search CBS (Statistics Netherlands) for statistical datasets.

        Args:
            query: Search keywords (Dutch or English, e.g. "bevolking", "population", "GDP").
            max_results: Number of results (1-50).
        """
        top = max(1, min(max_results, 50))
        items = await client.search_datasets(query, max_results=top)
        return [_shape_dataset_summary(d) for d in items]

    @mcp.tool()
    async def get_cbs_dataset(dataset_id: str) -> dict:
        """Get detailed metadata for a CBS dataset.

        Args:
            dataset_id: CBS dataset identifier (e.g. "83765NED").
        """
        catalog = await client.get_dataset(dataset_id)
        if not catalog:
            return {"error": f"CBS dataset '{dataset_id}' not found"}
        try:
            props = await client.get_properties(dataset_id)
        except Exception:
            props = {}
        try:
            dims = await client.get_dimensions(dataset_id)
            dim_names = [d.get("Identifier") for d in dims]
        except Exception:
            dim_names = []

        out = {
            "Identifier": catalog.get("Identifier"),
            "Title": catalog.get("Title"),
            "ShortDescription": _truncate(catalog.get("ShortDescription")),
            "Summary": _truncate(catalog.get("Summary") or props.get("Summary")),
            "Description": _truncate(props.get("Description")),
            "Frequency": catalog.get("Frequency"),
            "Period": catalog.get("Period"),
            "TemporalCoverage": props.get("TemporalCoverage"),
            "Modified": _date(catalog.get("Modified")),
            "RecordCount": catalog.get("RecordCount") or props.get("ObservationCount"),
            "License": props.get("License"),
            "Publisher": (props.get("Publisher") or {}).get("Title") if isinstance(props.get("Publisher"), dict) else props.get("Publisher"),
            "Source": catalog.get("Source") or props.get("Source"),
            "Dimensions": dim_names,
        }
        return {k: v for k, v in out.items() if v is not None}

    @mcp.tool()
    async def get_cbs_dimensions(dataset_id: str) -> list[dict]:
        """Get dimension definitions for a CBS dataset.

        Dimensions describe what the columns mean and which values they can take.

        Args:
            dataset_id: CBS dataset identifier (e.g. "83765NED").
        """
        dims = await client.get_dimensions(dataset_id)
        out = []
        for d in dims:
            sample: list[dict] = []
            codes_url = d.get("CodesUrl")
            if codes_url:
                try:
                    raw = await client.get_codes(codes_url, top=5)
                    sample = [
                        {
                            "Identifier": c.get("Identifier"),
                            "Title": c.get("Title"),
                        }
                        for c in raw
                    ]
                except Exception:
                    sample = []
            out.append(
                {
                    "Identifier": d.get("Identifier"),
                    "Title": d.get("Title"),
                    "Description": _truncate(d.get("Description")),
                    "Kind": d.get("Kind"),
                    "sample_values": sample,
                }
            )
        return out

    @mcp.tool()
    async def query_cbs_data(
        dataset_id: str,
        select: str | None = None,
        filter: str | None = None,
        max_results: int = 100,
        offset: int = 0,
    ) -> dict:
        """Query statistical data from a CBS dataset. Returns observation rows.

        Args:
            dataset_id: CBS dataset identifier (e.g. "83765NED").
            select: Comma-separated columns to include (e.g. "Measure,Value,Perioden").
            filter: OData filter expression (e.g. "Perioden eq '2023JJ00'").
            max_results: Max rows to return (1-10000).
            offset: Skip N rows for pagination.
        """
        top = max(1, min(max_results, 10000))
        result = await client.query_observations(
            dataset_id, select=select, filter=filter, top=top, skip=offset
        )
        rows = [_strip_odata(r) for r in result.get("value", [])]
        total = result.get("@odata.count")
        out: dict = {"rows": rows, "returned": len(rows), "offset": offset}
        if total is not None:
            out["total"] = total
            if offset + len(rows) < total:
                out["more_available"] = True
                out["next_offset"] = offset + len(rows)
        elif "@odata.nextLink" in result:
            out["more_available"] = True
            out["next_offset"] = offset + len(rows)
        return out

    @mcp.tool()
    async def list_cbs_themes() -> list[dict]:
        """List CBS statistical themes (Arbeid, Bevolking, Economie, etc.)."""
        themes = await client.list_themes()
        return [
            {
                "ID": t.get("ID"),
                "Title": t.get("Title"),
                "ParentID": t.get("ParentID"),
                "Number": t.get("Number"),
                "Language": t.get("Language"),
            }
            for t in themes
        ]
