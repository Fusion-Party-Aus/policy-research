#!/usr/bin/env python3
"""Reconcile the Strathtulloh catchment proxy with the corrected access result.

Use the proposed shop's own reach, divided by an assumed household size.
The resulting household equivalents measure walking access.

Usage: python scripts/catchment_sensitivity.py
"""
from __future__ import annotations

import json
import os

import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "outputs")


def main() -> None:
    hypothesis = json.load(open(os.path.join(OUT, "hypothetical_summary.json")))
    population = hypothesis["strathtulloh_model_b_population"]
    residents_after = hypothesis["residents_access_any_after_800m"]
    shop_residents = hypothesis["residents_access_proposed_shop_800m"]
    households = shop_residents / 2.5

    sens = pd.read_csv(os.path.join(OUT, "feasibility_sensitivity.csv"))
    rows = []
    example = pd.read_csv(os.path.join(OUT, "feasibility_coverage.csv")).iloc[0]
    for label, value in [
        ("Fully staffed cash break-even", example.households_at_cash_break_even),
        ("Fully staffed economic break-even", example.households_at_economic_break_even),
    ]:
        rows.append({
            "measure": label,
            "households": value,
            "difference_from_catchment_pct": (value / households - 1) * 100,
        })

    cash_share = float((sens.households_at_cash_break_even <= households).mean())
    econ_share = float((sens.households_at_economic_break_even <= households).mean())
    out = {
        "strathtulloh_population_B": population,
        "after_share_800m": residents_after / population,
        "residents_with_access_after": residents_after,
        "persons_per_household": 2.5,
        "residents_access_proposed_shop": shop_residents,
        "proposed_shop_household_equivalents": households,
        "sensitivity_scenarios": int(len(sens)),
        "cash_break_even_grid_share": cash_share,
        "economic_break_even_grid_share": econ_share,
        "break_even_comparison": rows,
        "note": "The grid is a set of assumptions, not a probability distribution. "
                "Walking reach does not measure customers or sales.",
    }
    with open(os.path.join(OUT, "feasibility_catchment.json"), "w") as fh:
        json.dump(out, fh, indent=2)
    pd.DataFrame(rows).to_csv(os.path.join(OUT, "feasibility_catchment.csv"), index=False)
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
