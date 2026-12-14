"""Tests for the 401(k) remaining-room calculator, using fictional profiles and 2026 limits."""

from dataclasses import replace
from decimal import Decimal

import pytest

from account_optimizer.calculators.plan_401k import (
    DISCLAIMER,
    Profile401k,
    remaining_401k_room,
)
from account_optimizer.rules import RuleSet, load_rules


@pytest.fixture(scope="module")
def rules() -> RuleSet:
    return load_rules(2026)


def D(value: int | str) -> Decimal:
    return Decimal(value)


def test_under_50_with_nothing_contributed_gets_the_base_limit(rules: RuleSet) -> None:
    result = remaining_401k_room(Profile401k(30, D(0)), rules)

    assert result.tax_year == 2026
    assert result.elective_deferral_limit == D(24500)
    assert result.remaining_elective_deferrals == D(24500)
    assert result.excess_elective_deferrals == D(0)
    assert result.remaining_annual_additions == D(72000)
    assert result.remaining_after_tax_room_if_deferrals_maxed == D(72000 - 24500)


def test_partial_year_with_employer_match(rules: RuleSet) -> None:
    profile = Profile401k(
        age_at_year_end=35,
        ytd_elective_deferrals=D(15000),
        ytd_employer_contributions=D(6000),
    )
    result = remaining_401k_room(profile, rules)

    assert result.remaining_elective_deferrals == D(9500)
    assert result.remaining_annual_additions == D(72000 - 15000 - 6000)
    # After deferring the last 9,500: 72,000 - 24,500 - 6,000 = 41,500.
    assert result.remaining_after_tax_room_if_deferrals_maxed == D(41500)


def test_after_tax_contributions_reduce_415c_room(rules: RuleSet) -> None:
    profile = Profile401k(40, D(24500), D(10000), D(30000))
    result = remaining_401k_room(profile, rules)

    assert result.remaining_elective_deferrals == D(0)
    assert result.remaining_annual_additions == D(7500)
    assert result.remaining_after_tax_room_if_deferrals_maxed == D(7500)


@pytest.mark.parametrize(
    ("age", "expected_limit"),
    [
        (49, 24500),
        (50, 24500 + 8000),
        (59, 24500 + 8000),
        (60, 24500 + 11250),
        (63, 24500 + 11250),
        (64, 24500 + 8000),
    ],
)
def test_catch_up_by_age(rules: RuleSet, age: int, expected_limit: int) -> None:
    result = remaining_401k_room(Profile401k(age, D(0)), rules)

    assert result.elective_deferral_limit == D(expected_limit)
    assert result.remaining_elective_deferrals == D(expected_limit)


def test_catch_up_deferrals_do_not_use_415c_room(rules: RuleSet) -> None:
    # Age 55, deferred the full 32,500 including 8,000 catch-up.
    result = remaining_401k_room(Profile401k(55, D(32500)), rules)

    assert result.remaining_elective_deferrals == D(0)
    assert result.remaining_annual_additions == D(72000 - 24500)


def test_excess_deferrals_are_reported_not_negative(rules: RuleSet) -> None:
    result = remaining_401k_room(Profile401k(30, D(26000)), rules)

    assert result.remaining_elective_deferrals == D(0)
    assert result.excess_elective_deferrals == D(1500)
    assert any("more than the limit" in note for note in result.notes)


def test_415c_room_never_goes_negative(rules: RuleSet) -> None:
    result = remaining_401k_room(Profile401k(30, D(24500), D(30000), D(30000)), rules)

    assert result.remaining_annual_additions == D(0)
    assert result.remaining_after_tax_room_if_deferrals_maxed == D(0)


def test_result_carries_rules_with_year_and_source(rules: RuleSet) -> None:
    result = remaining_401k_room(Profile401k(61, D(0)), rules)

    keys = [rule.key for rule in result.rules_used]
    assert keys == [
        "401k_elective_deferral_limit",
        "401k_catch_up_higher_limit_min_age",
        "401k_catch_up_higher_limit_max_age",
        "401k_catch_up_limit_age_60_to_63",
        "roth_catch_up_wage_threshold",
        "401k_annual_additions_limit",
    ]
    for rule in result.rules_used:
        assert rule.tax_year == 2026
        assert rule.source.startswith("https://www.irs.gov/")
    assert result.disclaimer == DISCLAIMER
    assert result.steps


def test_no_catch_up_rule_used_under_50(rules: RuleSet) -> None:
    result = remaining_401k_room(Profile401k(30, D(0)), rules)

    keys = [rule.key for rule in result.rules_used]
    assert keys == [
        "401k_elective_deferral_limit",
        "401k_catch_up_min_age",
        "401k_annual_additions_limit",
    ]
    assert not any("Catch-up" in note for note in result.notes)


def test_age_50_catch_up_cites_its_age_rule(rules: RuleSet) -> None:
    result = remaining_401k_room(Profile401k(55, D(0)), rules)

    keys = [rule.key for rule in result.rules_used]
    assert keys[:3] == [
        "401k_elective_deferral_limit",
        "401k_catch_up_min_age",
        "401k_catch_up_limit_age_50",
    ]


def _with_value(rules: RuleSet, key: str, value: int) -> RuleSet:
    values = dict(rules.values)
    values[key] = replace(values[key], value=D(value))
    return replace(rules, values=values)


def test_catch_up_ages_come_from_rule_data(rules: RuleSet) -> None:
    # A hypothetical law change: catch-up starts at 55. No code change should be needed.
    changed = _with_value(rules, "401k_catch_up_min_age", 55)

    assert remaining_401k_room(Profile401k(54, D(0)), changed).elective_deferral_limit == D(24500)
    assert remaining_401k_room(Profile401k(55, D(0)), changed).elective_deferral_limit == D(32500)


@pytest.mark.parametrize(
    ("wages", "expected"),
    [
        (D(150000), False),  # threshold is "exceed", so exactly 150,000 is not over
        (D(150001), True),
        (D(80000), False),
    ],
)
def test_roth_catch_up_depends_on_prior_year_wages(
    rules: RuleSet, wages: Decimal, expected: bool
) -> None:
    profile = Profile401k(55, D(0), prior_year_fica_wages_from_plan_employer=wages)
    result = remaining_401k_room(profile, rules)

    assert result.catch_up_must_be_roth is expected
    # The Roth rule changes the type of the catch-up, not its amount.
    assert result.elective_deferral_limit == D(32500)


def test_roth_catch_up_unknown_without_wages(rules: RuleSet) -> None:
    result = remaining_401k_room(Profile401k(55, D(0)), rules)

    assert result.catch_up_must_be_roth is None
    assert any("$150,000" in note and "2025" in note for note in result.notes)


def test_roth_catch_up_not_applicable_under_50(rules: RuleSet) -> None:
    profile = Profile401k(30, D(0), prior_year_fica_wages_from_plan_employer=D(300000))
    result = remaining_401k_room(profile, rules)

    assert result.catch_up_must_be_roth is None
    assert "roth_catch_up_wage_threshold" not in [r.key for r in result.rules_used]


@pytest.mark.parametrize(
    "profile",
    [
        Profile401k(0, D(0)),
        Profile401k(130, D(0)),
        Profile401k(30, D(-1)),
        Profile401k(30, D(0), ytd_employer_contributions=D(-1)),
        Profile401k(30, D(0), ytd_after_tax_contributions=D(-1)),
        Profile401k(30, D("NaN")),
        Profile401k(55, D(0), prior_year_fica_wages_from_plan_employer=D(-1)),
    ],
)
def test_invalid_profiles_are_rejected(rules: RuleSet, profile: Profile401k) -> None:
    with pytest.raises(ValueError):
        remaining_401k_room(profile, rules)
