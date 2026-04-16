from __future__ import annotations

import httpx

CATALOG_URL = "https://opendata.cbs.nl/ODataCatalog/"
DATA_URL = "https://datasets.cbs.nl/odata/v1/CBS/"
USER_AGENT = "dutch-gov-mcp/0.3.0"


class CBSError(RuntimeError):
    pass


class CBSClient:
    def __init__(
        self,
        catalog_url: str = CATALOG_URL,
        data_url: str = DATA_URL,
        timeout: float = 30.0,
    ):
        self._catalog_url = catalog_url.rstrip("/") + "/"
        self._data_url = data_url.rstrip("/") + "/"
        self._client = httpx.AsyncClient(
            timeout=timeout,
            headers={"User-Agent": USER_AGENT, "Accept": "application/json"},
        )

    async def aclose(self) -> None:
        await self._client.aclose()

    async def __aenter__(self) -> "CBSClient":
        return self

    async def __aexit__(self, *_: object) -> None:
        await self.aclose()

    async def _get(self, url: str, params: dict | None = None) -> dict:
        resp = await self._client.get(url, params=params)
        if resp.status_code >= 400:
            raise CBSError(f"CBS GET {url} failed: {resp.status_code} {resp.text[:200]}")
        return resp.json()

    async def search_datasets(self, query: str, max_results: int = 10) -> list[dict]:
        q = query.replace("'", "''")
        filter_expr = f"substringof('{q}', Title) or substringof('{q}', ShortDescription)"
        params = {"$filter": filter_expr, "$top": max_results, "$format": "json"}
        body = await self._get(self._catalog_url + "Tables", params=params)
        return body.get("value", [])

    async def get_dataset(self, dataset_id: str) -> dict | None:
        did = dataset_id.replace("'", "''")
        params = {"$filter": f"Identifier eq '{did}'", "$format": "json"}
        body = await self._get(self._catalog_url + "Tables", params=params)
        values = body.get("value", [])
        return values[0] if values else None

    async def get_properties(self, dataset_id: str) -> dict:
        return await self._get(self._data_url + f"{dataset_id}/Properties")

    async def get_dimensions(self, dataset_id: str) -> list[dict]:
        body = await self._get(self._data_url + f"{dataset_id}/Dimensions")
        return body.get("value", [])

    async def get_codes(self, codes_url: str, top: int = 5) -> list[dict]:
        body = await self._get(codes_url, params={"$top": top})
        return body.get("value", [])

    async def query_observations(
        self,
        dataset_id: str,
        select: str | None = None,
        filter: str | None = None,
        top: int = 100,
        skip: int = 0,
    ) -> dict:
        params: dict = {"$top": top, "$skip": skip, "$count": "true"}
        if select:
            params["$select"] = select
        if filter:
            params["$filter"] = filter
        return await self._get(self._data_url + f"{dataset_id}/Observations", params=params)

    async def list_themes(self) -> list[dict]:
        body = await self._get(self._catalog_url + "Themes", params={"$format": "json"})
        return body.get("value", [])
