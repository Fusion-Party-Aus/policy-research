#!/usr/bin/env python3
"""Reconcile the Strathtulloh catchment proxy with the corrected access result.

The commercial model's catchment proxy is the modelled population within 800 m
after the hypothetical addition, divided by 2.5 persons per household. This
script recomputes it from the accessibility outputs and reports how many of the
375 sensitivity scenarios clear each break-even at that catchment.

Usage: python scripts/catchment_sensitivity.py
"""
from __future__ import annotations

import json
import os

import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "outputs")


def main() -> None:
    summary = json.load(open(os.path.join(OUT, "hypothetical_summary.json")))["best_candidate"]
    access = pd.read_csv(os.path.join(OUT, "access_by_suburb.csv"))
    strat = access[access.suburb == "STRATHTULLOH"].iloc[0]
    population = float(strat.popB)
    after_share = float(summary["after_share_800m"])
    residents_after = population * after_share
    households = residents_after / 2.5

    sens = pd.read_csv(os.path.join(OUT, "feasibility_sensitivity.csv"))
    rows = []
    for label, value in [
        ("Legacy cash break-even", 1310),
        ("Refined cash break-even", 1661),
        ("Economic break-even", 1942),
        ("Coverage-consistent cash break-even", 2060),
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
        "after_share_800m": after_share,
        "residents_with_access_after": residents_after,
        "persons_per_household": 2.5,
        "catchment_proxy_households": households,
        "sensitivity_scenarios": int(len(sens)),
        "cash_viable_share_at_catchment": cash_share,
        "economic_viable_share_at_catchment": econ_share,
        "break_even_comparison": rows,
        "note": "The catchment proxy is modelled 800 m after-coverage, not a store-specific trade area.",
    }
    with open(os.path.join(OUT, "feasibility_catchment.json"), "w") as fh:
        json.dump(out, fh, indent=2)
    pd.DataFrame(rows).to_csv(os.path.join(OUT, "feasibility_catchment.csv"), index=False)
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
