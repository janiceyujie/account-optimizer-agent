"""Tests for the MCP server, calling it in-process through the official MCP client."""

from typing import Any

import pytest
from mcp import Client

from account_optimizer.mcp_server.server import server

pytestmark = pytest.mark.anyio


@pytest.fixture
def anyio_backend() -> str:
    return "asyncio"


async def _call(arguments: dict[str, Any]) -> Any:
    async with Client(server) as client:
        return await client.call_tool("remaining_401k_room", arguments)


async def test_tool_is_listed_with_its_schema() -> None:
    async with Client(server) as client:
        tools = (await client.list_tools()).tools

    tool = next(t for t in tools if t.name == "remaining_401k_room")
    assert tool.description and "401(k)" in tool.description
    assert set(tool.input_schema["required"]) == {"age_at_year_end", "ytd_elective_deferrals"}


async def test_result_has_amounts_sources_and_disclaimer() -> None:
    result = await _call(
        {
            "age_at_year_end": 55,
            "ytd_elective_deferrals": 15000,
            "ytd_employer_contributions": "6000",
            "prior_year_fica_wages_from_plan_employer": 180000,
        }
    )

    assert not result.is_error
    data = result.structured_content
    assert data["tax_year"] == 2026
    # Amounts are decimal strings, not floats.
    assert data["remaining_elective_deferrals"] == "17500"
    assert data["remaining_after_tax_room_if_deferrals_maxed"] == "41500"
    assert data["catch_up_must_be_roth"] is True
    assert data["disclaimer"].startswith("Estimate only")
    assert data["steps"]
    for rule in data["rules_used"]:
        assert rule["tax_year"] == 2026
        assert rule["source"].startswith("https://www.irs.gov/")


async def test_defaults_to_latest_rule_year() -> None:
    result = await _call({"age_at_year_end": 30, "ytd_elective_deferrals": 0})

    assert result.structured_content["tax_year"] == 2026


async def test_negative_amount_is_rejected() -> None:
    result = await _call({"age_at_year_end": 30, "ytd_elective_deferrals": -1})

    assert result.is_error


async def test_invalid_age_error_message_reaches_client() -> None:
    result = await _call({"age_at_year_end": 0, "ytd_elective_deferrals": 0})

    assert result.is_error
    assert "age_at_year_end" in result.content[0].text


async def test_year_without_rules_says_so() -> None:
    result = await _call({"age_at_year_end": 30, "ytd_elective_deferrals": 0, "tax_year": 1999})

    assert result.is_error
    assert "No rule file for tax year 1999" in result.content[0].text
