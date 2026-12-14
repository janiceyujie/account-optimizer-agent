# ADR-0004: Every rule value lives in the yearly rule file, never in code

- Status: Accepted
- Date: 2026-12-14
- Stage: Stage 1

## Context
The first 401(k) calculator hardcoded the catch-up eligibility ages (50, and 60 to 63) as Python constants, while dollar limits lived in `rules/2026.yaml`. The ages are set by statute and not indexed to inflation, so they looked like constants. But they are still rules: they had no source, did not appear in the result's `rules_used`, and a law change would have needed code that branches on the tax year.

## Options considered
1. Hardcode statutory values that rarely change: no repetition, but no source in tool responses, and a law change forces `if tax_year >= ...` logic into calculators.
2. Put every rule value in the yearly file (`rules/<year>.yaml`): values that do not change are repeated each year, but each file is a complete, sourced snapshot of that year's rules.
3. A separate `rules/statutory.yaml` with effective-from years: no repetition, but the loader must resolve which value applies to which year.

## Decision
Option 2. Any number that comes from law or IRS guidance (limits, thresholds, ages, percentages, phase-out ranges) goes in the yearly rule file with an official source, even if it has not changed in decades. Calculators read it from the `RuleSet` and list it in `rules_used`.

## Rationale
- A value that can differ by year belongs in data keyed by year; otherwise calculators accumulate year conditions.
- Every value that affects a result must be citable in the tool response (ADR-0003), including values that decide "not eligible".
- The repetition is a few lines copied with the rest of the file each year.

## Trade-offs and risks
Values are repeated across yearly files. When a law changes one of them, the new year's file must be updated by hand; the yearly copy-forward review is where that happens.

Numbers that are not rules stay in code: unit conversions, validation bounds on input (such as a plausible age range), and math constants.

## When to revisit
If many statutory values accumulate and copying them forward becomes error-prone, consider option 3.

## The 30-second version
"If a number comes from the tax code, it lives in that year's rule file with its source, even if it never changes. Code holds logic, data holds law, so a law change is a data change and every number in an answer can be cited."
