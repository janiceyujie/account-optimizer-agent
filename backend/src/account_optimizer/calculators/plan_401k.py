"""How much more can go into a 401(k) this year.

Pure function: takes a profile and a loaded :class:`RuleSet`, returns the result, the
calculation steps and the rule values used. No I/O.
"""

from dataclasses import dataclass
from decimal import Decimal

from account_optimizer.rules import RuleSet, RuleValue

DISCLAIMER = "Estimate only, not financial, tax or legal advice. Check the official sources."

ZERO = Decimal(0)


@dataclass(frozen=True)
class Profile401k:
    """What the user has put in so far this calendar year.

    ``ytd_elective_deferrals`` is pre-tax plus Roth 401(k) deferrals, catch-up included, summed
    across every employer this year: the 402(g) limit is per person, not per plan.
    ``ytd_employer_contributions`` and ``ytd_after_tax_contributions`` are for the current
    employer's plan, because the 415(c) limit applies per employer.
    ``prior_year_fica_wages_from_plan_employer`` is last calendar year's FICA wages
    (section 3121(a)) from the employer sponsoring this plan, used for the SECURE 2.0 Roth
    catch-up rule; ``None`` if unknown.
    """

    age_at_year_end: int
    ytd_elective_deferrals: Decimal
    ytd_employer_contributions: Decimal = ZERO
    ytd_after_tax_contributions: Decimal = ZERO
    prior_year_fica_wages_from_plan_employer: Decimal | None = None


@dataclass(frozen=True)
class CalculationStep:
    description: str
    amount: Decimal


@dataclass(frozen=True)
class Remaining401kRoom:
    tax_year: int
    elective_deferral_limit: Decimal
    """402(g) limit plus any catch-up the user is eligible for."""
    remaining_elective_deferrals: Decimal
    """How much more the user can defer (pre-tax and/or Roth) this year."""
    excess_elective_deferrals: Decimal
    """Amount already deferred above the limit; zero in the normal case."""
    catch_up_must_be_roth: bool | None
    """True if catch-up deferrals must be Roth (SECURE 2.0), False if not, None if the user
    has no catch-up or last year's wages from the plan employer are unknown."""
    remaining_annual_additions: Decimal
    """Room left under the 415(c) limit for this employer's plan, excluding catch-up."""
    remaining_after_tax_room_if_deferrals_maxed: Decimal
    """415(c) room still left after the user defers the rest of the base 402(g) limit:
    the space for employer contributions and after-tax (mega backdoor Roth) contributions."""
    steps: tuple[CalculationStep, ...]
    rules_used: tuple[RuleValue, ...]
    notes: tuple[str, ...]
    disclaimer: str = DISCLAIMER


def remaining_401k_room(profile: Profile401k, rules: RuleSet) -> Remaining401kRoom:
    """Compute how much more the user can contribute to a 401(k) in ``rules.tax_year``."""
    _validate(profile)

    base_rule = rules.get("401k_elective_deferral_limit")
    additions_rule = rules.get("401k_annual_additions_limit")
    rules_used: list[RuleValue] = [base_rule]
    steps: list[CalculationStep] = []
    notes: list[str] = []

    base_limit = base_rule.value
    steps.append(CalculationStep("402(g) elective deferral limit", base_limit))

    age = profile.age_at_year_end
    min_age_rule = rules.get("401k_catch_up_min_age")
    higher_min_rule = rules.get("401k_catch_up_higher_limit_min_age")
    higher_max_rule = rules.get("401k_catch_up_higher_limit_max_age")
    catch_up = ZERO
    if higher_min_rule.value <= age <= higher_max_rule.value:
        catch_up_rule = rules.get("401k_catch_up_limit_age_60_to_63")
        catch_up = catch_up_rule.value
        rules_used.extend([higher_min_rule, higher_max_rule, catch_up_rule])
        steps.append(
            CalculationStep(
                f"Catch-up for age {age} (ages {higher_min_rule.value}-{higher_max_rule.value})",
                catch_up,
            )
        )
    elif age >= min_age_rule.value:
        catch_up_rule = rules.get("401k_catch_up_limit_age_50")
        catch_up = catch_up_rule.value
        rules_used.extend([min_age_rule, catch_up_rule])
        steps.append(
            CalculationStep(f"Catch-up for age {age} (age {min_age_rule.value}+)", catch_up)
        )
    else:
        # The age threshold decided "no catch-up", so it is still a rule that was used.
        rules_used.append(min_age_rule)

    catch_up_must_be_roth: bool | None = None
    if catch_up:
        notes.append("Catch-up contributions apply only if your plan allows them.")
        roth_rule = rules.get("roth_catch_up_wage_threshold")
        rules_used.append(roth_rule)
        wages = profile.prior_year_fica_wages_from_plan_employer
        if wages is None:
            notes.append(
                f"Under SECURE 2.0, if your FICA wages for {rules.tax_year - 1} from the "
                f"employer sponsoring this plan were over ${roth_rule.value:,}, your catch-up "
                "contributions must be Roth. Provide that amount to check."
            )
        else:
            catch_up_must_be_roth = wages > roth_rule.value
            steps.append(
                CalculationStep("Roth catch-up wage threshold (prior-year wages)", roth_rule.value)
            )
            steps.append(
                CalculationStep(
                    f"Your {rules.tax_year - 1} FICA wages from this plan's employer", wages
                )
            )
            if catch_up_must_be_roth:
                notes.append(
                    "Your prior-year wages from this employer are over the threshold, so your "
                    "catch-up contributions must be Roth (SECURE 2.0)."
                )
            else:
                notes.append(
                    "Your prior-year wages from this employer are not over the threshold, so "
                    "your catch-up contributions can be pre-tax or Roth."
                )

    deferral_limit = base_limit + catch_up
    steps.append(CalculationStep("Your elective deferral limit", deferral_limit))

    ytd = profile.ytd_elective_deferrals
    steps.append(CalculationStep("Minus deferrals so far this year", -ytd))
    remaining_deferrals = max(ZERO, deferral_limit - ytd)
    excess = max(ZERO, ytd - deferral_limit)
    steps.append(CalculationStep("Remaining elective deferrals", remaining_deferrals))
    if excess:
        notes.append(
            "You have deferred more than the limit. Ask your plan to return the excess "
            "deferrals and earnings; the IRS deadline is generally April 15 of next year."
        )

    # 415(c): employee deferrals count, catch-up deferrals do not.
    rules_used.append(additions_rule)
    deferrals_counted = min(ytd, base_limit)
    additions_so_far = (
        deferrals_counted + profile.ytd_employer_contributions + profile.ytd_after_tax_contributions
    )
    steps.append(CalculationStep("415(c) annual additions limit", additions_rule.value))
    steps.append(
        CalculationStep(
            "Minus deferrals (excluding catch-up), employer and after-tax contributions so far",
            -additions_so_far,
        )
    )
    remaining_additions = max(ZERO, additions_rule.value - additions_so_far)
    steps.append(CalculationStep("Remaining 415(c) room", remaining_additions))

    remaining_base_deferrals = max(ZERO, base_limit - ytd)
    after_tax_room = max(ZERO, remaining_additions - remaining_base_deferrals)
    steps.append(
        CalculationStep("Minus base deferrals you can still make", -remaining_base_deferrals)
    )
    steps.append(
        CalculationStep(
            "415(c) room for employer and after-tax contributions if you max deferrals",
            after_tax_room,
        )
    )

    notes.append(
        "The 402(g) deferral limit is per person across all employers this year. The 415(c) "
        "limit is per employer, so this assumes this year's deferrals went to the current "
        "employer's plan."
    )
    notes.append(
        "Future employer contributions (such as a match) also use 415(c) room. After-tax "
        "contributions are possible only if your plan offers them. Annual additions are "
        "also capped at 100% of your compensation, which is not checked here."
    )

    return Remaining401kRoom(
        tax_year=rules.tax_year,
        elective_deferral_limit=deferral_limit,
        remaining_elective_deferrals=remaining_deferrals,
        excess_elective_deferrals=excess,
        catch_up_must_be_roth=catch_up_must_be_roth,
        remaining_annual_additions=remaining_additions,
        remaining_after_tax_room_if_deferrals_maxed=after_tax_room,
        steps=tuple(steps),
        rules_used=tuple(rules_used),
        notes=tuple(notes),
    )


def _validate(profile: Profile401k) -> None:
    if not 0 < profile.age_at_year_end < 130:
        raise ValueError(f"age_at_year_end must be between 1 and 129: {profile.age_at_year_end}")
    for name in (
        "ytd_elective_deferrals",
        "ytd_employer_contributions",
        "ytd_after_tax_contributions",
        "prior_year_fica_wages_from_plan_employer",
    ):
        amount: Decimal | None = getattr(profile, name)
        if amount is not None and (not amount.is_finite() or amount < 0):
            raise ValueError(f"{name} must be a non-negative amount: {amount}")
