from __future__ import annotations

import re

import httpx

BASE_URL = "https://opendata.kvk.nl/api/v1/hvds/"
USER_AGENT = "dutch-gov-mcp/0.3.0"

_KVK_RE = re.compile(r"^\d{8}$")


class KVKError(RuntimeError):
    pass


class KVKNotFoundError(KVKError):
    pass


class KVKRateLimitError(KVKError):
    pass


def _validate(kvk_number: str) -> str:
    kvk = str(kvk_number).strip()
    if not _KVK_RE.match(kvk):
        raise KVKError(f"Invalid KVK number '{kvk_number}' — must be 8 digits")
    return kvk


class KVKClient:
    def __init__(
        self,
        base_url: str = BASE_URL,
        api_key: str | None = None,
        timeout: float = 30.0,
    ):
        self._base_url = base_url.rstrip("/") + "/"
        headers = {"User-Agent": USER_AGENT, "Accept": "application/json"}
        if api_key:
            headers["apikey"] = api_key
        self._client = httpx.AsyncClient(timeout=timeout, headers=headers)

    async def aclose(self) -> None:
        await self._client.aclose()

    async def __aenter__(self) -> "KVKClient":
        return self

    async def __aexit__(self, *_: object) -> None:
        await self.aclose()

    async def _get(self, path: str) -> dict | list:
        resp = await self._client.get(self._base_url + path)
        if resp.status_code == 404:
            raise KVKNotFoundError(f"KVK resource not found: {path}")
        if resp.status_code == 429:
            raise KVKRateLimitError(
                "KVK rate limit hit (100 requests per 5 minutes)"
            )
        if resp.status_code >= 400:
            raise KVKError(f"KVK GET {path} failed: {resp.status_code} {resp.text[:200]}")
        return resp.json()

    async def get_company(self, kvk_number: str) -> dict:
        kvk = _validate(kvk_number)
        return await self._get(f"basisbedrijfsgegevens/{kvk}")  # type: ignore[return-value]

    async def get_financial_statements(self, kvk_number: str) -> dict | list:
        kvk = _validate(kvk_number)
        return await self._get(f"jaarrekeningen/{kvk}")
