"""Tests for loading and validating yearly rule files."""

from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest

from account_optimizer.rules import RuleDataError, available_tax_years, load_rules, parse_rules

IRS_URL = "https://www.irs.gov/example"


def _file(**overrides: Any) -> dict[str, Any]:
    rule: dict[str, Any] = {
        "value": 100,
        "unit": "USD",
        "source": IRS_URL,
        "description": "Example",
    }
    rule.update(overrides)
    return {"tax_year": 2026, "rules": {"example": rule}}


def test_2026_rule_file_loads_with_expected_401k_values() -> None:
    rules = load_rules(2026)

    expected = {
        "401k_elective_deferral_limit": 24500,
        "401k_catch_up_limit_age_50": 8000,
        "401k_catch_up_limit_age_60_to_63": 11250,
        "401k_catch_up_min_age": 50,
        "401k_catch_up_higher_limit_min_age": 60,
        "401k_catch_up_higher_limit_max_age": 63,
        "roth_catch_up_wage_threshold": 150000,
        "401k_annual_additions_limit": 72000,
        "401k_compensation_limit": 360000,
        "ira_contribution_limit": 7500,
        "ira_catch_up_limit_age_50": 1100,
    }
    for key, value in expected.items():
        assert rules.get(key).value == Decimal(value), key


def test_every_2026_rule_has_year_and_official_source() -> None:
    rules = load_rules(2026)

    for rule in rules.values.values():
        assert rule.tax_year == 2026
        assert rule.source.startswith("https://www.irs.gov/")


def test_missing_year_file_raises(tmp_path: Path) -> None:
    with pytest.raises(RuleDataError, match="No rule file"):
        load_rules(1999, rules_dir=tmp_path)


def test_unknown_rule_key_raises() -> None:
    with pytest.raises(RuleDataError, match="No rule 'nope'"):
        parse_rules(_file(), 2026).get("nope")


def test_decimal_string_value_is_exact() -> None:
    rules = parse_rules(_file(value="0.1"), 2026)
    assert rules.get("example").value == Decimal("0.1")


@pytest.mark.parametrize(
    ("data", "message"),
    [
        ([], "must be a mapping"),
        ({"tax_year": 2025, "rules": {}}, "tax_year"),
        ({"tax_year": 2026, "rules": {}}, "non-empty"),
        (_file(source="https://example.com/limits"), "not an official URL"),
        (_file(value=1.5), "integer or a decimal string"),
        (_file(value=True), "integer or a decimal string"),
    ],
)
def test_invalid_rule_files_are_rejected(data: Any, message: str) -> None:
    with pytest.raises(RuleDataError, match=message):
        parse_rules(data, 2026)


def test_missing_field_is_rejected() -> None:
    data = _file()
    del data["rules"]["example"]["source"]
    with pytest.raises(RuleDataError, match="missing 'source'"):
        parse_rules(data, 2026)


def test_available_tax_years_lists_yaml_files_by_year(tmp_path: Path) -> None:
    for name in ("2027.yaml", "2026.yaml", "notes.yaml", "2025.txt"):
        (tmp_path / name).write_text("")

    assert available_tax_years(tmp_path) == [2026, 2027]
