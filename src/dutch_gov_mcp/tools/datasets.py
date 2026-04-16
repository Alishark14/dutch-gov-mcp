from __future__ import annotations

from typing import Any

from fastmcp import FastMCP

from dutch_gov_mcp.clients.ckan import CKANClient

_DESC_MAX = 500
_STRIP_DATASET_FIELDS = {
    "creator_user_id",
    "revision_id",
    "state",
    "type",
    "relationships_as_object",
    "relationships_as_subject",
    "isopen",
    "owner_org",
    "private",
    "author",
    "author_email",
    "maintainer",
    "maintainer_email",
    "extras",
    "groups",
}
_STRIP_RESOURCE_FIELDS = {
    "revision_id",
    "state",
    "package_id",
    "position",
    "resource_type",
    "cache_url",
    "cache_last_updated",
    "url_type",
    "datastore_active",
    "hash",
}


def _truncate(text: Any) -> str | None:
    if not text:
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


def _tag_names(tags: list[dict] | None) -> list[str]:
    if not tags:
        return []
    return [t.get("display_name") or t.get("name") for t in tags if t]


def _shape_resource(r: dict) -> dict:
    return {
        "id": r.get("id"),
        "name": r.get("name"),
        "description": _truncate(r.get("description")),
        "format": r.get("format"),
        "url": r.get("url"),
        "size": r.get("size"),
        "mimetype": r.get("mimetype"),
        "last_modified": _date(r.get("last_modified") or r.get("created")),
    }


def _shape_dataset(d: dict, include_resources: bool = True) -> dict:
    out = {
        "name": d.get("name"),
        "title": d.get("title"),
        "description": _truncate(d.get("notes")),
        "organization": (d.get("organization") or {}).get("title") if d.get("organization") else None,
        "organization_name": (d.get("organization") or {}).get("name") if d.get("organization") else None,
        "tags": _tag_names(d.get("tags")),
        "license": d.get("license_title") or d.get("license_id"),
        "num_resources": d.get("num_resources"),
        "metadata_created": _date(d.get("metadata_created")),
        "metadata_modified": _date(d.get("metadata_modified")),
        "url": d.get("url"),
    }
    if include_resources:
        out["resources"] = [_shape_resource(r) for r in d.get("resources", []) or []]
    return {k: v for k, v in out.items() if v is not None}


def _shape_organization(o: dict, include_datasets: bool = False) -> dict:
    out = {
        "name": o.get("name"),
        "title": o.get("title"),
        "description": _truncate(o.get("description")),
        "image_url": o.get("image_display_url") or o.get("image_url"),
        "package_count": o.get("package_count"),
        "created": _date(o.get("created")),
    }
    if include_datasets and o.get("packages"):
        out["datasets"] = [
            {"name": p.get("name"), "title": p.get("title")}
            for p in o["packages"]
        ]
    return {k: v for k, v in out.items() if v is not None}


def register_tools(mcp: FastMCP, client: CKANClient) -> None:
    @mcp.tool()
    async def search_datasets(
        query: str,
        max_results: int = 10,
        offset: int = 0,
        filter: str | None = None,
    ) -> dict:
        """Search Dutch government datasets on data.overheid.nl.

        Args:
            query: Search keywords (Dutch or English).
            max_results: Number of results to return (1-100).
            offset: Pagination offset.
            filter: Optional Solr filter query (e.g. "tags:economie", "organization:cbs").
        """
        rows = max(1, min(max_results, 100))
        result = await client.search_packages(query, rows=rows, start=offset, filter_query=filter)
        return {
            "count": result.get("count", 0),
            "results": [_shape_dataset(d, include_resources=False) for d in result.get("results", [])],
        }

    @mcp.tool()
    async def get_dataset(dataset_id: str) -> dict:
        """Get detailed metadata for a specific dataset.

        Args:
            dataset_id: Dataset ID or slug/name.
        """
        d = await client.show_package(dataset_id)
        return _shape_dataset(d, include_resources=True)

    @mcp.tool()
    async def list_resources(dataset_id: str) -> list[dict]:
        """List all files and resources in a dataset.

        Args:
            dataset_id: Dataset ID or slug/name.
        """
        d = await client.show_package(dataset_id)
        return [_shape_resource(r) for r in d.get("resources", []) or []]

    @mcp.tool()
    async def get_resource(resource_id: str) -> dict:
        """Get details about a specific file/resource.

        Args:
            resource_id: Resource ID.
        """
        r = await client.show_resource(resource_id)
        return _shape_resource(r)

    @mcp.tool()
    async def list_organizations(include_details: bool = False) -> list:
        """List organizations that publish data on data.overheid.nl.

        Args:
            include_details: Include full org details (description, image, package count).
        """
        result = await client.list_organizations(all_fields=include_details)
        if not include_details:
            return result
        return [_shape_organization(o) for o in result]

    @mcp.tool()
    async def get_organization(
        organization_id: str,
        include_datasets: bool = False,
    ) -> dict:
        """Get details about a specific publishing organization.

        Args:
            organization_id: Organization ID or slug.
            include_datasets: Include list of organization's datasets.
        """
        o = await client.show_organization(organization_id, include_datasets=include_datasets)
        return _shape_organization(o, include_datasets=include_datasets)

    @mcp.tool()
    async def list_tags(query: str | None = None) -> list[str]:
        """List available tags, optionally filtered by a search term.

        Args:
            query: Optional prefix/substring to filter tags.
        """
        return await client.list_tags(query=query)
