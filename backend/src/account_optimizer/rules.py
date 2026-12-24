"""Load yearly rule values from ``rules/<year>.yaml``.

Each value carries its tax year and an official source URL. Loading happens here, outside the
calculators, so the calculators stay pure: they receive an already-loaded :class:`RuleSet`.
"""

from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path
from typing import Any

import yaml

# backend/src/account_optimizer/rules.py -> repo root is four levels up.
DEFAULT_RULES_DIR = Path(__file__).resolve().parents[3] / "rules"

OFFICIAL_SOURCE_PREFIXES = (
    "https://www.irs.gov/",
    "https://www.ssa.gov/",
    "https://www.uscis.gov/",
)


class RuleDataError(ValueError):
    """A rule file is missing, malformed or lacks a year or an official source."""


@dataclass(frozen=True)
class RuleValue:
    """One rule value with the tax year it applies to and where it comes from.

    ``tax_year`` comes from the rule file's top-level ``tax_year``, not from each entry.
    """

    key: str
    value: Decimal
    unit: str
    tax_year: int
    source: str
    description: str
    irc_section: str | None = None


@dataclass(frozen=True)
class RuleSet:
    """All rule values for one tax year."""

    tax_year: int
    values: dict[str, RuleValue]

    def get(self, key: str) -> RuleValue:
        try:
            return self.values[key]
        except KeyError:
            raise RuleDataError(f"No rule {key!r} for tax year {self.tax_year}") from None


def available_tax_years(rules_dir: Path = DEFAULT_RULES_DIR) -> list[int]:
    """Tax years that have a rule file, oldest first."""
    return sorted(int(path.stem) for path in rules_dir.glob("*.yaml") if path.stem.isdigit())


def load_rules(tax_year: int, rules_dir: Path = DEFAULT_RULES_DIR) -> RuleSet:
    """Read and validate ``<rules_dir>/<tax_year>.yaml``."""
    path = rules_dir / f"{tax_year}.yaml"
    if not path.is_file():
        raise RuleDataError(f"No rule file for tax year {tax_year}: {path}")
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    return parse_rules(data, tax_year)


def parse_rules(data: Any, tax_year: int) -> RuleSet:
    """Validate parsed YAML and build a :class:`RuleSet`."""
    if not isinstance(data, dict):
        raise RuleDataError("Rule file must be a mapping")
    if data.get("tax_year") != tax_year:
        raise RuleDataError(f"Rule file tax_year {data.get('tax_year')!r} != {tax_year}")
    raw_rules = data.get("rules")
    if not isinstance(raw_rules, dict) or not raw_rules:
        raise RuleDataError("Rule file must have a non-empty 'rules' mapping")

    values = {key: _parse_value(key, raw, tax_year) for key, raw in raw_rules.items()}
    return RuleSet(tax_year=tax_year, values=values)


def _parse_value(key: str, raw: Any, tax_year: int) -> RuleValue:
    if not isinstance(raw, dict):
        raise RuleDataError(f"Rule {key!r} must be a mapping")
    for field in ("value", "unit", "source", "description"):
        if field not in raw:
            raise RuleDataError(f"Rule {key!r} is missing {field!r}")
    source = str(raw["source"])
    if not source.startswith(OFFICIAL_SOURCE_PREFIXES):
        raise RuleDataError(f"Rule {key!r} source is not an official URL: {source}")
    value = raw["value"]
    if isinstance(value, bool) or not isinstance(value, int | str):
        # Floats are rejected so amounts never pass through binary floating point.
        raise RuleDataError(f"Rule {key!r} value must be an integer or a decimal string")
    irc_section = raw.get("irc_section")
    return RuleValue(
        key=key,
        value=Decimal(value),
        unit=str(raw["unit"]),
        tax_year=tax_year,
        source=source,
        description=str(raw["description"]).strip(),
        irc_section=None if irc_section is None else str(irc_section),
    )
