from __future__ import annotations

from fastmcp import FastMCP

from dutch_gov_mcp.clients.kvk import (
    KVKClient,
    KVKError,
    KVKNotFoundError,
    KVKRateLimitError,
)

_LEGAL_FORM = {
    "BV": "Besloten Vennootschap (Private Limited)",
    "NV": "Naamloze Vennootschap (Public Limited)",
}
_INSOLVENCY = {
    None: "None",
    "": "None",
    "FAIL": "Bankruptcy",
    "SSAN": "Debt restructuring",
    "SURS": "Suspension of payments",
}
_ACTIVITY_TYPE = {
    "Primaire": "Primary",
    "Secundaire": "Secondary",
}


def _format_date(yyyymmdd: str | None) -> str | None:
    if not yyyymmdd or len(str(yyyymmdd)) != 8:
        return yyyymmdd
    s = str(yyyymmdd)
    return f"{s[0:4]}-{s[4:6]}-{s[6:8]}"


def _shape_company(kvk_number: str, data: dict) -> dict:
    activities = [
        {
            "sbi_code": a.get("sbiCode"),
            "type": _ACTIVITY_TYPE.get(a.get("soortActiviteit"), a.get("soortActiviteit")),
        }
        for a in data.get("activiteiten", []) or []
    ]
    legal_code = data.get("rechtsvormCode")
    return {
        "kvk_number": kvk_number,
        "active": data.get("actief") == "J",
        "legal_form": _LEGAL_FORM.get(legal_code, legal_code),
        "legal_form_code": legal_code,
        "start_date": _format_date(data.get("datumAanvang")),
        "postal_region": data.get("postcodeRegio"),
        "member_state": data.get("lidstaat"),
        "insolvency_status": _INSOLVENCY.get(data.get("insolventieCode"), data.get("insolventieCode")),
        "activities": activities,
    }


def register_tools(mcp: FastMCP, client: KVKClient) -> None:
    @mcp.tool()
    async def lookup_company(kvk_number: str) -> dict:
        """Look up a Dutch company by KVK number (Chamber of Commerce registry).

        Only covers BV (private limited) and NV (public limited) companies in the
        free open dataset. Postal codes are truncated to the first 2 digits.

        Args:
            kvk_number: 8-digit KVK registration number.
        """
        try:
            data = await client.get_company(kvk_number)
        except KVKNotFoundError:
            return {
                "kvk_number": kvk_number,
                "error": "not_found",
                "message": "No BV/NV company with this KVK number in the free dataset.",
            }
        except KVKRateLimitError as e:
            return {"error": "rate_limited", "message": str(e)}
        except KVKError as e:
            return {"error": "kvk_error", "message": str(e)}
        return _shape_company(kvk_number, data)

    @mcp.tool()
    async def lookup_company_finances(kvk_number: str) -> dict:
        """Look up publicly filed financial statement metadata for a Dutch company.

        Only covers BV and NV companies in the free open dataset.

        Args:
            kvk_number: 8-digit KVK registration number.
        """
        try:
            data = await client.get_financial_statements(kvk_number)
        except KVKNotFoundError:
            return {
                "kvk_number": kvk_number,
                "error": "not_found",
                "message": "No filed statements found for this KVK number in the free dataset.",
            }
        except KVKRateLimitError as e:
            return {"error": "rate_limited", "message": str(e)}
        except KVKError as e:
            return {"error": "kvk_error", "message": str(e)}
        return {"kvk_number": kvk_number, "statements": data}
