#!/usr/bin/env python3
"""Automated reconciliation and formula-correctness tests for the F-114 model."""
from __future__ import annotations

import json
import math
import os

import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "outputs")


def close(a, b, tol=1.0):
    return abs(float(a) - float(b)) <= tol


def main() -> None:
    df = pd.read_csv(os.path.join(OUT, "feasibility_scenarios.csv"))
    sens = pd.read_csv(os.path.join(OUT, "feasibility_sensitivity.csv"))
    checks = []

    def add(name, ok, detail=""):
        checks.append({"check": name, "pass": bool(ok), "detail": detail})

    add("scenario_rows_30", len(df) == 30, len(df))
    add("sensitivity_rows_375", len(sens) == 375, len(sens))

    key = ["revenue", "cash_fixed_costs", "ebitda", "capex", "working_capital",
           "capital_employed", "capital_charge", "economic_fixed_costs", "economic_profit",
           "cash_break_even_revenue", "economic_break_even_revenue",
           "households_at_scenario_revenue", "households_at_cash_break_even",
           "households_at_economic_break_even", "legacy_households_at_break_even"]
    add("no_missing_key_values", df[key].notna().all().all(), int(df[key].isna().sum().sum()))

    # 1. Corrected formula: the 80 m2 leased legacy figure is ~1,310.
    row = df[(df.format == "80 m2 convenience") & (df.tenure == "leased") & (df.scenario == "base")].iloc[0]
    add("legacy_80m2_households_1310", close(row.legacy_households_at_break_even, 1310, 5),
        round(row.legacy_households_at_break_even, 1))

    # 2. Household identities.
    bad = []
    for _, r in df.iterrows():
        if not close(r.households_at_scenario_revenue, r.revenue / (r.household_spend * r.capture_rate), 1):
            bad.append("scenario")
        if not close(r.households_at_cash_break_even, r.cash_break_even_revenue / (r.household_spend * r.capture_rate), 1):
            bad.append("cash")
        if not close(r.households_at_economic_break_even, r.economic_break_even_revenue / (r.household_spend * r.capture_rate), 1):
            bad.append("economic")
    add("household_identities", not bad, len(bad))

    # 3. At cash break-even, EBITDA is zero.
    errs = [abs(r.cash_break_even_revenue * r.net_margin - r.cash_fixed_costs) for _, r in df.iterrows()]
    add("cash_break_even_zero_ebitda", max(errs) < 1.0, round(max(errs), 6))

    # 4. At economic break-even, economic profit is zero.
    errs = []
    for r in df.itertuples():
        revenue = r.economic_break_even_revenue
        capital = r.capex + r.cash_buffer + revenue * (1 - r.gross_margin) * 3 / 52
        rate = .12 if r.tenure == "leased" else .06
        errs.append(abs(revenue * r.net_margin - r.cash_fixed_costs
                        - r.owner_remuneration - rate * capital))
    add("economic_break_even_zero_profit", max(errs) < 1.0, round(max(errs), 6))

    # 5. Capital employed reconciles.
    errs = [abs(r.capital_employed - (r.capex + r.working_capital)) for _, r in df.iterrows()]
    add("capital_employed_reconciles", max(errs) < 0.01, round(max(errs), 6))

    # 6. Working capital reconciles.
    errs = [abs(r.working_capital - (r.opening_stock + r.cash_buffer)) for _, r in df.iterrows()]
    add("working_capital_reconciles", max(errs) < 0.01, round(max(errs), 6))

    # 7. Tenure-specific capital charge and rent.
    owner = df[df.tenure == "owner"]
    leased = df[df.tenure == "leased"]
    add("owner_no_rent", (owner.rent_or_land_build == 0).all(), float(owner.rent_or_land_build.max()))
    add("leased_no_owner_rem", (leased.owner_remuneration == 0).all(), float(leased.owner_remuneration.max()))
    add("owner_charge_6pct", all(close(r.capital_charge, r.capital_employed * 0.06, 0.01) for _, r in owner.iterrows()), "6%")
    add("leased_charge_12pct", all(close(r.capital_charge, r.capital_employed * 0.12, 0.01) for _, r in leased.iterrows()), "12%")

    # 8. Economic break-even is never below cash break-even.
    add("economic_ge_cash", (df.economic_break_even_revenue >= df.cash_break_even_revenue - 1).all(),
        float((df.economic_break_even_revenue - df.cash_break_even_revenue).min()))

    # 9. Payback is only reported when EBITDA is positive.
    add("payback_only_when_profitable", df[df.ebitda <= 0].payback_years.isna().all(),
        int(df[df.ebitda <= 0].payback_years.notna().sum()))

    # 10. Shrinkage and net margin identity.
    errs = [abs(r.net_margin - (r.gross_margin - 0.025)) for _, r in df.iterrows()]
    add("net_margin_identity", max(errs) < 1e-9, round(max(errs), 12))

    # 11. No negative revenue or capital.
    add("non_negative_core", (df.revenue > 0).all() and (df.capital_employed > 0).all(), "ok")

    # 12. Coverage consistency.
    cov = pd.read_csv(os.path.join(OUT, "feasibility_coverage.csv")).iloc[0]
    base80 = df[(df.format == "80 m2 convenience") & (df.tenure == "leased") & (df.scenario == "base")].iloc[0]
    add("base_80_has_coverage_gap", base80.coverage_gap_fte > 0, round(base80.coverage_gap_fte, 3))
    add("coverage_scenario_closes_gap", close(cov.coverage_gap_fte, 0, 0.01), round(cov.coverage_gap_fte, 3))
    add("coverage_cash_be_above_base", cov.households_at_cash_break_even > base80.households_at_cash_break_even,
        round(cov.households_at_cash_break_even, 1))
    add("coverage_gap_hours_identity", close(base80.coverage_gap_hours_per_week, base80.coverage_gap_fte * 38, 0.01),
        round(base80.coverage_gap_hours_per_week, 1))

    # 13. Sensitivity: cash break-even falls as capture or spend rises.
    g = sens.groupby("capture_rate").households_at_cash_break_even.mean()
    add("capture_monotonic", g.is_monotonic_decreasing, g.round(0).to_dict())
    g2 = sens.groupby("household_spend").households_at_cash_break_even.mean()
    add("spend_monotonic", g2.is_monotonic_decreasing, g2.round(0).to_dict())

    ok = all(c["pass"] for c in checks)
    receipt = {"all_pass": ok, "n_checks": len(checks), "checks": checks}
    with open(os.path.join(OUT, "feasibility_tests.json"), "w") as fh:
        json.dump(receipt, fh, indent=2, default=bool)
    print(json.dumps(receipt, indent=2))
    if not ok:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
