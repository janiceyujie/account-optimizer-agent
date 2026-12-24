"""Local MCP server (stdio) exposing the calculators as tools. See ADR-0003.

Every tool response carries the rule values used, with tax year and source, and the
estimate-only disclaimer, because MCP clients may show it without our agent in between.
"""

from decimal import Decimal
from typing import Annotated, Any

from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from pydantic import Field

from account_optimizer.calculators.plan_401k import Profile401k, remaining_401k_room
from account_optimizer.rules import available_tax_years, load_rules
from account_optimizer.serialization import to_jsonable

server = MCPServer(
    name="account-optimizer",
    instructions=(
        "Contribution room calculators for people working in the US (for example on an "
        "H-1B visa). All amounts are computed by tested code from official IRS rules. "
        "Do not recompute or adjust the numbers; explain them, cite the sources in "
        "rules_used, and include the disclaimer. Results are estimates only."
    ),
)

Amount = Annotated[Decimal, Field(ge=0, description="US dollars, as a number or a string")]


@server.tool(name="remaining_401k_room")
def remaining_401k_room_tool(
    age_at_year_end: Annotated[
        int, Field(description="The user's age on December 31 of the tax year")
    ],
    ytd_elective_deferrals: Annotated[
        Amount,
        Field(
            description=(
                "Pre-tax plus Roth 401(k) deferrals so far this year, catch-up included, "
                "summed across every employer this year"
            )
        ),
    ],
    ytd_employer_contributions: Annotated[
        Amount, Field(description="Employer contributions (such as match) to this plan so far")
    ] = Decimal(0),
    ytd_after_tax_contributions: Annotated[
        Amount, Field(description="After-tax (non-Roth) contributions to this plan so far")
    ] = Decimal(0),
    prior_year_fica_wages_from_plan_employer: Annotated[
        Amount | None,
        Field(
            description=(
                "Last calendar year's FICA wages from the employer sponsoring this plan, used "
                "to decide whether catch-up contributions must be Roth. Omit if unknown."
            )
        ),
    ] = None,
    tax_year: Annotated[
        int | None, Field(description="Tax year; omit for the latest year with rule data")
    ] = None,
) -> dict[str, Any]:
    """How much more a person can contribute to a 401(k) this year.

    Returns remaining elective deferrals (pre-tax and/or Roth, including age-based
    catch-up), remaining 415(c) room, room for employer and after-tax (mega backdoor Roth)
    contributions if deferrals are maxed, whether catch-up must be Roth, the calculation
    steps, the rule values used with their sources, notes and a disclaimer.
    """
    year = tax_year if tax_year is not None else max(available_tax_years())
    profile = Profile401k(
        age_at_year_end=age_at_year_end,
        ytd_elective_deferrals=ytd_elective_deferrals,
        ytd_employer_contributions=ytd_employer_contributions,
        ytd_after_tax_contributions=ytd_after_tax_contributions,
        prior_year_fica_wages_from_plan_employer=prior_year_fica_wages_from_plan_employer,
    )
    try:
        rules = load_rules(year)
        result = remaining_401k_room(profile, rules)
    except ValueError as exc:  # includes RuleDataError
        # ToolError keeps the message visible to the client; other exceptions are hidden.
        raise ToolError(str(exc)) from exc
    jsonable: dict[str, Any] = to_jsonable(result)
    return jsonable


def main() -> None:
    """Run the server over stdio for local clients such as Claude Code or Claude Desktop."""
    server.run("stdio")


if __name__ == "__main__":
    main()
