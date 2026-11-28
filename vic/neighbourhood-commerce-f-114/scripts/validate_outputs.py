#!/usr/bin/env python3
"""Validate the study outputs and write a machine-readable receipt."""
from __future__ import annotations

import json
import math
import os

import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "outputs")


def main() -> None:
    checks = []

    area = pd.read_csv(os.path.join(OUT, "access_by_suburb.csv"))
    checks.append({"check": "access_by_suburb_has_8_suburbs", "pass": len(area) == 8, "value": len(area)})
    required = [f"{m}_grocery_core_share_{t}m" for m in "ABCDE" for t in (200, 400, 800, 1000, 1600)]
    checks.append({"check": "access_columns_present", "pass": all(c in area for c in required),
                   "value": sum(c in area for c in required)})
    checks.append({"check": "no_missing_grocery_values", "pass": bool(area[required].notna().all().all()),
                   "value": int(area[required].isna().sum().sum())})

    qa = json.load(open(os.path.join(OUT, "qa_access.json")))
    pop_b = qa["population_totals"]["B"]
    checks.append({"check": "population_B_matches_area", "pass": abs(pop_b - area.popB.sum()) < 1.0,
                   "value": round(pop_b, 2)})

    inv = pd.read_csv(os.path.join(OUT, "amenity_inventory.csv"))
    iqa = json.load(open(os.path.join(OUT, "inventory_qa.json")))
    study = inv[inv.in_study == True]  # noqa: E712
    checks.append({"check": "inventory_study_count_matches", "pass": len(study) == iqa["study_records"],
                   "value": len(study)})
    checks.append({"check": "inventory_contains_brookfield", "pass": bool(
        (study.name.str.contains("Brookfield Convenience", case=False, na=False)).any()), "value": True})
    checks.append({"check": "inventory_contains_wilson", "pass": bool(
        (study.name.str.contains("Wilson Cafe", case=False, na=False)).any()), "value": True})

    osm = pd.read_csv(os.path.join(OUT, "osm_completeness.csv"))
    checks.append({"check": "osm_recall_below_50pct", "pass": bool((osm.osm_recall < 0.5).all()),
                   "value": round(float(osm.osm_recall.max()), 3)})

    hyp = json.load(open(os.path.join(OUT, "hypothetical_summary.json")))
    best = hyp["best_candidate"]
    checks.append({"check": "hypothetical_gain_positive", "pass": best["additional_residents_800m"] > 0,
                   "value": round(best["additional_residents_800m"], 1)})

    feas = pd.read_csv(os.path.join(OUT, "feasibility_scenarios.csv"))
    checks.append({"check": "feasibility_30_scenarios", "pass": len(feas) == 30, "value": len(feas)})
    sens = pd.read_csv(os.path.join(OUT, "feasibility_sensitivity.csv"))
    checks.append({"check": "sensitivity_375", "pass": len(sens) == 375, "value": len(sens)})
    cov = pd.read_csv(os.path.join(OUT, "feasibility_coverage.csv"))
    checks.append({"check": "coverage_scenario_present", "pass": len(cov) == 1, "value": len(cov)})
    ft = json.load(open(os.path.join(OUT, "feasibility_tests.json")))
    checks.append({"check": "financial_tests_pass", "pass": bool(ft["all_pass"]), "value": ft["n_checks"]})

    val = pd.read_csv(os.path.join(OUT, "amenity_validation.csv"))
    corrected = pd.read_csv(os.path.join(OUT, "amenity_inventory_corrected.csv"))
    expected_ids = corrected.loc[
        corrected.in_study & corrected.primary_eligible & corrected.lat.notna()
        & corrected.use_class.isin(["supermarket", "standalone_convenience",
                                     "petrol_convenience", "specialist_grocery"]), "record_id"]
    checks.append({"check": "validation_covers_grocery",
                   "pass": set(val.record_id) == set(expected_ids) and val.record_id.is_unique,
                   "value": len(val)})

    catchment = json.load(open(os.path.join(OUT, "feasibility_catchment.json")))
    addresses = pd.read_csv(os.path.join(OUT, "hypothetical_address_access.csv"))
    shop = float(addresses.loc[addresses.d_proposed_shop <= 800, "wB"].sum())
    after = float(addresses.loc[addresses.d_after <= 800, "wB"].sum())
    households = catchment["proposed_shop_household_equivalents"]
    checks.append({"check": "shop_reach_and_after_union_reconcile",
                   "pass": math.isclose(shop / catchment["persons_per_household"], households)
                           and math.isclose(after, catchment["residents_with_access_after"]),
                   "value": round(households, 1)})
    checks.append({"check": "staffed_grid_reconciles",
                   "pass": sens.coverage_gap_hours_per_week.eq(0).all() and all(
                       math.isclose(float((sens[f"households_at_{kind}_break_even"] <= households).mean()),
                                    catchment[f"{kind}_break_even_grid_share"])
                       for kind in ("cash", "economic")),
                   "value": catchment["cash_break_even_grid_share"]})

    for c in checks:
        c["pass"] = bool(c["pass"])
        if isinstance(c["value"], (bool,)) or str(type(c["value"])) == "<class 'numpy.bool_'>":
            c["value"] = bool(c["value"])
    ok = all(c["pass"] for c in checks)
    receipt = {"all_pass": ok, "n_checks": len(checks), "checks": checks}
    with open(os.path.join(OUT, "validation.json"), "w") as fh:
        json.dump(receipt, fh, indent=2, default=bool)
    print(json.dumps(receipt, indent=2))
    if not ok:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
