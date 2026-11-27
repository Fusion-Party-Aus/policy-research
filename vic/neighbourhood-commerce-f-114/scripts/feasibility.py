#!/usr/bin/env python3
"""Planning-grade financial model for a small neighbourhood shop.

This is a transparent scenario model, not a valuation, forecast or investment
recommendation. Every assumption is an input and is reported with the output.

Usage: python scripts/feasibility.py
"""
from __future__ import annotations

import json
import os

import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "outputs")
os.makedirs(OUT, exist_ok=True)

FORMATS = [
    # name, m2, transactions/day, basket $, gross margin, FTE, rent $/m2/yr, fitout $/m2
    ("50 m2 micro-store", 50, 120, 9.0, 0.30, 1.2, 420, 1800),
    ("80 m2 convenience", 80, 180, 11.0, 0.30, 1.8, 380, 1600),
    ("120 m2 neighbourhood grocery", 120, 260, 14.0, 0.27, 2.6, 340, 1500),
    ("150 m2 convenience + cafe", 150, 320, 16.0, 0.32, 3.5, 360, 1700),
    ("240 m2 larger convenience", 240, 420, 18.0, 0.28, 4.5, 320, 1400),
]

BASE = {
    "days": 360,
    "wage_per_fte": 62000,
    "other_fixed": 28000,          # insurance, POS, marketing, accounting, waste
    "other_per_m2": 85,            # utilities, repairs, cleaning
    "fitout_equipment": 60000,     # shelving, fridges, POS, security
    "planning_professional": 25000,
    "contingency": 0.15,
    "stock_weeks": 3,
    "working_capital_rate": 0.08,
    "land_m2": 400,
    "land_cost_m2": 450,
    "build_cost_m2": 3000,
    "opportunity_rate": 0.05,
    "household_topup_spend_year": 1800,
    "capture_rate": 0.25,
}


def model(m2, tx_day, basket, gm, fte, rent_m2, fitout_m2, tenure="leased", mult=1.0):
    revenue = tx_day * basket * BASE["days"] * mult
    cogs = revenue * (1 - gm)
    gross = revenue - cogs
    rent = m2 * rent_m2 if tenure == "leased" else 0
    labour = fte * BASE["wage_per_fte"]
    other = BASE["other_fixed"] + m2 * BASE["other_per_m2"]
    ebitda = gross - rent - labour - other

    fitout = m2 * fitout_m2 + BASE["fitout_equipment"]
    professional = BASE["planning_professional"]
    capex = (fitout + professional) * (1 + BASE["contingency"])
    stock = cogs / 52 * BASE["stock_weeks"]
    working_capital = stock * BASE["working_capital_rate"]

    if tenure == "owner":
        land = BASE["land_m2"] * BASE["land_cost_m2"]
        build = m2 * BASE["build_cost_m2"]
        capex += land + build
        # Opportunity cost of land and build capital instead of rent.
        rent = (land + build) * BASE["opportunity_rate"]

    fixed = rent + labour + other
    break_even = fixed / gm if gm > 0 else None
    required_hh = revenue / (BASE["household_topup_spend_year"] * BASE["capture_rate"])
    payback = capex / ebitda if ebitda > 0 else None

    return {
        "tenure": tenure,
        "revenue": revenue,
        "gross_profit": gross,
        "rent_or_capital_charge": rent,
        "labour": labour,
        "other_fixed": other,
        "ebitda": ebitda,
        "ebitda_margin": ebitda / revenue if revenue else None,
        "break_even_revenue": break_even,
        "headroom_pct": (revenue / break_even - 1) if break_even else None,
        "required_households": required_hh,
        "capex": capex,
        "payback_years": payback,
    }


def main() -> None:
    rows = []
    for name, m2, tx, basket, gm, fte, rent, fitout in FORMATS:
        for tenure in ("leased", "owner"):
            for label, mult in (("low", 0.7), ("base", 1.0), ("high", 1.3)):
                r = model(m2, tx, basket, gm, fte, rent, fitout, tenure, mult)
                r.update({"format": name, "m2": m2, "scenario": label})
                rows.append(r)
    df = pd.DataFrame(rows)
    cols = ["format", "m2", "tenure", "scenario", "revenue", "gross_profit",
            "rent_or_capital_charge", "labour", "other_fixed", "ebitda", "ebitda_margin",
            "break_even_revenue", "headroom_pct", "required_households", "capex", "payback_years"]
    df = df[cols]
    df.to_csv(os.path.join(OUT, "feasibility_scenarios.csv"), index=False)

    summary = {
        "assumptions": BASE,
        "note": "Planning-grade scenario model; not a valuation or forecast.",
        "base_case_leased": df[(df.scenario == "base") & (df.tenure == "leased")][
            ["format", "revenue", "ebitda", "ebitda_margin", "break_even_revenue",
             "required_households", "capex", "payback_years"]
        ].round(2).to_dict(orient="records"),
    }
    with open(os.path.join(OUT, "feasibility_summary.json"), "w") as fh:
        json.dump(summary, fh, indent=2)

    print(df[df.scenario == "base"].round(2).to_string(index=False))


if __name__ == "__main__":
    main()
