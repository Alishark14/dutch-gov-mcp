from __future__ import annotations

import pytest

from dutch_gov_mcp.clients.kvk import KVKClient, KVKError, _validate
from dutch_gov_mcp.tools.kvk import _format_date, _shape_company


def test_validate_accepts_8_digits():
    assert _validate("69599084") == "69599084"


def test_validate_rejects_bad_input():
    with pytest.raises(KVKError):
        _validate("123")
    with pytest.raises(KVKError):
        _validate("abcdefgh")
    with pytest.raises(KVKError):
        _validate("123456789")


def test_format_date():
    assert _format_date("20240115") == "2024-01-15"
    assert _format_date(None) is None
    assert _format_date("bad") == "bad"


def test_shape_company_translates_fields():
    out = _shape_company(
        "12345678",
        {
            "datumAanvang": "20240115",
            "actief": "J",
            "insolventieCode": "FAIL",
            "rechtsvormCode": "BV",
            "postcodeRegio": "10",
            "lidstaat": "NL",
            "activiteiten": [
                {"sbiCode": "62010", "soortActiviteit": "Primaire"},
                {"sbiCode": "70221", "soortActiviteit": "Secundaire"},
            ],
        },
    )
    assert out["kvk_number"] == "12345678"
    assert out["active"] is True
    assert out["legal_form"].startswith("Besloten")
    assert out["start_date"] == "2024-01-15"
    assert out["insolvency_status"] == "Bankruptcy"
    assert out["activities"] == [
        {"sbi_code": "62010", "type": "Primary"},
        {"sbi_code": "70221", "type": "Secondary"},
    ]


def test_shape_company_inactive_no_insolvency():
    out = _shape_company(
        "12345678",
        {"actief": "N", "insolventieCode": None, "rechtsvormCode": "NV"},
    )
    assert out["active"] is False
    assert out["insolvency_status"] == "None"
    assert out["legal_form"].startswith("Naamloze")


def test_client_instantiates():
    c = KVKClient()
    assert c._base_url.endswith("/")


@pytest.mark.integration
async def test_live_kvk_known_not_found():
    async with KVKClient() as c:
        from dutch_gov_mcp.clients.kvk import KVKNotFoundError

        with pytest.raises(KVKNotFoundError):
            await c.get_company("00000000")
