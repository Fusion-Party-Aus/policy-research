#!/usr/bin/env python3
"""Financial model for a small neighbourhood shop (F-114, corrected).

Corrections in this version
---------------------------
1. Households required are reported separately for:
   - the scenario revenue;
   - cash break-even revenue;
   - economic break-even revenue (after owner remuneration and capital charge).
   The original script divided *scenario revenue* by household spend, which
   understated the break-even household requirement.
2. Owner-occupied tenure uses a capital charge on total capital employed
   (land, building, fit-out and working capital), not a notional rent on land
   and building only.
3. Opening stock and a cash buffer are included in working capital.
4. Shrinkage/waste is deducted from gross profit.
5. Staffing is costed at a penalty-loaded Australian retail rate, and owner
   labour is remunerated explicitly for owner-operated stores.
6. Economic profit is reported after owner remuneration and capital charge.

This remains a planning-grade scenario model, not a valuation or forecast.

Usage: python scripts/feasibility.py
"""
from __future__ import annotations

import json
import os

import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "outputs")
os.makedirs(OUT, exist_ok=True)

# name, m2, transactions/day, basket $, gross margin, total FTE, rent $/m2/yr, fit-out $/m2
FORMATS = [
    ("50 m2 micro-store", 50, 120, 9.0, 0.30, 1.6, 420, 1800),
    ("80 m2 convenience", 80, 180, 11.0, 0.30, 1.8, 380, 1600),
    ("120 m2 neighbourhood grocery", 120, 260, 14.0, 0.27, 2.6, 340, 1500),
    ("150 m2 convenience + cafe", 150, 320, 16.0, 0.32, 3.5, 360, 1700),
    ("240 m2 larger convenience", 240, 420, 18.0, 0.28, 4.5, 320, 1400),
]

# Opening hours and average staff on duty, used to test whether the FTE
# assumption actually covers the trading week.
COVERAGE = {
    "50 m2 micro-store": (11, 1.0),
    "80 m2 convenience": (12, 1.1),
    "120 m2 neighbourhood grocery": (13, 1.3),
    "150 m2 convenience + cafe": (13, 1.8),
    "240 m2 larger convenience": (14, 2.2),
}

BASE = {
    "days": 360,
    # Penalty-loaded retail rate: base award, casual loading, weekend/public
    # holiday penalties, superannuation and leave/workers compensation.
    "loaded_fte_cost": 78000,
    "loaded_fte_range": [70000, 88000],
    "owner_remuneration": 75000,
    "shrinkage_rate": 0.025,
    "other_fixed": 28000,
    "other_per_m2": 85,
    "fitout_equipment": 60000,
    "planning_professional": 25000,
    "contingency": 0.15,
    "opening_stock_weeks": 3,
    "cash_buffer_weeks": 4,
    "capital_charge_leased": 0.12,
    "capital_charge_owner": 0.06,
    "land_m2": 400,
    "land_cost_m2": 450,
    "build_cost_m2": 3000,
    "household_topup_spend_year": 1800,
    "capture_rate": 0.25,
    # Legacy assumptions, retained only to reconcile the corrected formula with
    # the original published figure.
    "legacy_fte_cost": 62000,
}


def model(m2, tx_day, basket, gm, fte, rent_m2, fitout_m2, tenure="leased", mult=1.0,
          capture=None, spend=None, gm_override=None, establishment_mult=1.0,
          coverage_fte=None):
    capture = BASE["capture_rate"] if capture is None else capture
    spend = BASE["household_topup_spend_year"] if spend is None else spend
    gm = gm if gm_override is None else gm_override

    revenue = tx_day * basket * BASE["days"] * mult
    gross_profit = revenue * gm
    shrinkage = revenue * BASE["shrinkage_rate"]
    net_gross = gross_profit - shrinkage
    net_margin = gm - BASE["shrinkage_rate"]

    rented = tenure == "leased"
    rent = m2 * rent_m2 if rented else 0.0
    owner_rem = 0.0 if rented else BASE["owner_remuneration"]
    # Owner-operated stores use one FTE of owner labour; the rest is hired.
    hired_fte = fte if rented else max(fte - 1.0, 0.0)
    hired_labour = hired_fte * BASE["loaded_fte_cost"]
    cov_fte = coverage_fte if coverage_fte is not None else fte
    coverage_gap_fte = max(cov_fte - fte, 0.0)
    coverage_gap_hours = coverage_gap_fte * 38
    other = BASE["other_fixed"] + m2 * BASE["other_per_m2"]

    cash_fixed = rent + hired_labour + other
    ebitda = net_gross - cash_fixed

    fitout = (m2 * fitout_m2 + BASE["fitout_equipment"] + BASE["planning_professional"])
    fitout *= (1 + BASE["contingency"]) * establishment_mult
    land_build = 0.0
    if not rented:
        land_build = BASE["land_m2"] * BASE["land_cost_m2"] + m2 * BASE["build_cost_m2"]
    capex = fitout + land_build

    cogs = revenue * (1 - gm)
    opening_stock = cogs / 52 * BASE["opening_stock_weeks"]
    cash_buffer = cash_fixed / 52 * BASE["cash_buffer_weeks"]
    working_capital = opening_stock + cash_buffer
    capital_employed = capex + working_capital

    charge_rate = BASE["capital_charge_leased"] if rented else BASE["capital_charge_owner"]
    capital_charge = capital_employed * charge_rate

    economic_fixed = cash_fixed + owner_rem + capital_charge
    economic_profit = net_gross - economic_fixed

    cash_break_even = cash_fixed / net_margin if net_margin > 0 else None
    stock_per_dollar = (1 - gm) * BASE["opening_stock_weeks"] / 52
    contribution_after_stock_charge = net_margin - charge_rate * stock_per_dollar
    fixed_at_break_even = cash_fixed + owner_rem + charge_rate * (capex + cash_buffer)
    economic_break_even = (fixed_at_break_even / contribution_after_stock_charge
                           if contribution_after_stock_charge > 0 else None)

    hh_scenario = revenue / (spend * capture)
    hh_cash = cash_break_even / (spend * capture) if cash_break_even else None
    hh_economic = economic_break_even / (spend * capture) if economic_break_even else None

    # Legacy reconciliation: original cost assumptions, corrected formula only.
    legacy_fixed = rent + fte * BASE["legacy_fte_cost"] + other
    legacy_break_even = legacy_fixed / gm if gm > 0 else None
    legacy_hh = legacy_break_even / (spend * capture) if legacy_break_even else None

    return {
        "tenure": tenure,
        "revenue": revenue,
        "gross_profit": gross_profit,
        "shrinkage": shrinkage,
        "net_gross_profit": net_gross,
        "net_margin": net_margin,
        "rent_or_land_build": rent,
        "hired_fte": hired_fte,
        "hired_labour": hired_labour,
        "coverage_fte_required": cov_fte,
        "coverage_gap_fte": coverage_gap_fte,
        "coverage_gap_hours_per_week": coverage_gap_hours,
        "owner_remuneration": owner_rem,
        "other_fixed": other,
        "cash_fixed_costs": cash_fixed,
        "ebitda": ebitda,
        "ebitda_margin": ebitda / revenue if revenue else None,
        "fitout_capex": fitout,
        "land_build_capex": land_build,
        "capex": capex,
        "opening_stock": opening_stock,
        "cash_buffer": cash_buffer,
        "working_capital": working_capital,
        "capital_employed": capital_employed,
        "capital_charge": capital_charge,
        "economic_fixed_costs": economic_fixed,
        "economic_profit": economic_profit,
        "economic_margin": economic_profit / revenue if revenue else None,
        "return_on_capital": economic_profit / capital_employed if capital_employed else None,
        "cash_break_even_revenue": cash_break_even,
        "economic_break_even_revenue": economic_break_even,
        "households_at_scenario_revenue": hh_scenario,
        "households_at_cash_break_even": hh_cash,
        "households_at_economic_break_even": hh_economic,
        "headroom_cash_pct": (revenue / cash_break_even - 1) if cash_break_even else None,
        "headroom_economic_pct": (revenue / economic_break_even - 1) if economic_break_even else None,
        "payback_years": capex / ebitda if ebitda and ebitda > 0 else None,
        "legacy_break_even_revenue": legacy_break_even,
        "legacy_households_at_break_even": legacy_hh,
        "capture_rate": capture,
        "household_spend": spend,
        "gross_margin": gm,
        "establishment_mult": establishment_mult,
    }


def main() -> None:
    rows = []
    for name, m2, tx, basket, gm, fte, rent, fitout in FORMATS:
        for tenure in ("leased", "owner"):
            for label, mult in (("low", 0.7), ("base", 1.0), ("high", 1.3)):
                r = model(m2, tx, basket, gm, fte, rent, fitout, tenure, mult,
                          coverage_fte=COVERAGE[name][0] * 7 * COVERAGE[name][1] / 38)
                r.update({"format": name, "m2": m2, "scenario": label})
                rows.append(r)
    df = pd.DataFrame(rows)

    cols = [
        "format", "m2", "tenure", "scenario", "revenue", "net_gross_profit", "net_margin",
        "rent_or_land_build", "hired_labour", "coverage_fte_required", "coverage_gap_fte", "coverage_gap_hours_per_week", "other_fixed", "cash_fixed_costs", "ebitda", "ebitda_margin", "owner_remuneration",
        "capex", "opening_stock", "cash_buffer", "working_capital", "capital_employed",
        "capital_charge", "economic_fixed_costs", "economic_profit", "economic_margin",
        "return_on_capital", "cash_break_even_revenue", "economic_break_even_revenue",
        "households_at_scenario_revenue", "households_at_cash_break_even",
        "households_at_economic_break_even", "headroom_cash_pct", "headroom_economic_pct",
        "payback_years", "legacy_break_even_revenue", "legacy_households_at_break_even",
        "capture_rate", "household_spend", "gross_margin", "establishment_mult",
    ]
    df = df[cols]
    df.to_csv(os.path.join(OUT, "feasibility_scenarios.csv"), index=False)

    # Staff the same full trading week in every sensitivity case.
    cov_fte = COVERAGE["80 m2 convenience"][0] * 7 * COVERAGE["80 m2 convenience"][1] / 38
    grid = []
    for capture in (0.15, 0.20, 0.25, 0.30, 0.35):
        for spend in (1200, 1500, 1800, 2100, 2400):
            for gm in (0.25, 0.27, 0.30, 0.32, 0.35):
                for est in (0.8, 1.0, 1.3):
                    r = model(80, 180, 11.0, 0.30, cov_fte, 380, 1600, "leased", 1.0,
                              capture=capture, spend=spend, gm_override=gm,
                              establishment_mult=est,
                              coverage_fte=cov_fte)
                    r.update({"format": "80 m2 convenience", "m2": 80, "tenure": "leased",
                              "scenario": "sensitivity"})
                    grid.append(r)
    pd.DataFrame(grid)[cols].to_csv(os.path.join(OUT, "feasibility_sensitivity.csv"), index=False)

    # Coverage-consistent version of the 80 m2 leased store: staff the full
    # trading week at the assumed average staffing level.
    cov = model(80, 180, 11.0, 0.30, cov_fte, 380, 1600, "leased", 1.0, coverage_fte=cov_fte)
    cov.update({"format": "80 m2 convenience", "m2": 80, "tenure": "leased", "scenario": "coverage_consistent"})
    pd.DataFrame([cov])[cols].to_csv(os.path.join(OUT, "feasibility_coverage.csv"), index=False)

    summary = {
        "assumptions": BASE,
        "formats": [f[0] for f in FORMATS],
        "note": "Planning-grade scenario model; not a valuation or forecast. Household requirements are shown for scenario revenue, cash break-even and economic break-even.",
        "base_case_leased": df[(df.scenario == "base") & (df.tenure == "leased")][
            ["format", "revenue", "ebitda", "economic_profit",
             "households_at_scenario_revenue", "households_at_cash_break_even",
             "households_at_economic_break_even", "legacy_households_at_break_even"]
        ].round(0).to_dict(orient="records"),
    }
    with open(os.path.join(OUT, "feasibility_summary.json"), "w") as fh:
        json.dump(summary, fh, indent=2)

    show = df[(df.scenario == "base")][
        ["format", "tenure", "revenue", "ebitda", "economic_profit",
         "households_at_scenario_revenue", "households_at_cash_break_even",
         "households_at_economic_break_even", "legacy_households_at_break_even"]
    ]
    print(show.round(0).to_string(index=False))


if __name__ == "__main__":
    main()
