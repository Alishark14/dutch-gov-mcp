from __future__ import annotations

import httpx

DEFAULT_BASE_URL = "https://data.overheid.nl/data/api/3/action/"
USER_AGENT = "dutch-gov-mcp/0.3.0"


class CKANError(RuntimeError):
    pass


class CKANClient:
    def __init__(self, base_url: str = DEFAULT_BASE_URL, timeout: float = 30.0):
        self._base_url = base_url.rstrip("/") + "/"
        self._client = httpx.AsyncClient(
            timeout=timeout,
            headers={"User-Agent": USER_AGENT, "Accept": "application/json"},
        )

    async def aclose(self) -> None:
        await self._client.aclose()

    async def __aenter__(self) -> "CKANClient":
        return self

    async def __aexit__(self, *_: object) -> None:
        await self.aclose()

    async def _action(self, action: str, payload: dict) -> dict | list:
        url = self._base_url + action
        resp = await self._client.post(url, json={k: v for k, v in payload.items() if v is not None})
        resp.raise_for_status()
        body = resp.json()
        if not body.get("success"):
            err = body.get("error", {})
            raise CKANError(f"CKAN action '{action}' failed: {err}")
        return body["result"]

    async def search_packages(
        self,
        query: str,
        rows: int = 10,
        start: int = 0,
        filter_query: str | None = None,
    ) -> dict:
        return await self._action(
            "package_search",
            {"q": query, "rows": rows, "start": start, "fq": filter_query},
        )

    async def show_package(self, package_id: str) -> dict:
        return await self._action("package_show", {"id": package_id})

    async def show_resource(self, resource_id: str) -> dict:
        return await self._action("resource_show", {"id": resource_id})

    async def list_organizations(self, all_fields: bool = False) -> list:
        return await self._action("organization_list", {"all_fields": all_fields})

    async def show_organization(self, org_id: str, include_datasets: bool = False) -> dict:
        return await self._action(
            "organization_show",
            {"id": org_id, "include_datasets": include_datasets},
        )

    async def list_tags(self, query: str | None = None) -> list:
        return await self._action("tag_list", {"query": query})
