#!/usr/bin/env python3
"""Apply the documented amenity corrections to the raw inventory.

The raw inventory is produced mechanically by ``build_inventory.py``. This
script applies only the corrections recorded in ``data/amenity_corrections.csv``
and writes a separate corrected inventory plus an audit log. Nothing is silently
deleted: excluded and merged records remain in the corrected file with
``primary_eligible = False`` and a reason.

Usage: python scripts/apply_corrections.py
"""
from __future__ import annotations

import os
import re
import unicodedata

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "outputs")
CORRECTIONS = os.path.join(ROOT, "data", "amenity_corrections.csv")


def norm(value: object) -> str:
    if not isinstance(value, str):
        return ""
    value = value.replace("’", "'").replace("‘", "'")
    value = value.replace("'", " ")
    value = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode()
    value = value.lower().replace("&", " and ")
    value = re.sub(r"[^a-z0-9 ]+", " ", value)
    return re.sub(r"\s+", " ", value).strip()


def distance_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    dy = (lat1 - lat2) * 111_320
    dx = (lon1 - lon2) * 111_320 * np.cos(np.radians((lat1 + lat2) / 2))
    return float(np.hypot(dx, dy))


def find_match(inv: pd.DataFrame, row: pd.Series) -> int | None:
    """Return the row index of the single best correction match."""
    name = norm(row.match_name)
    d = [
        distance_m(lat, lon, row.match_lat, row.match_lon)
        for lat, lon in zip(inv.lat, inv.lon)
    ]
    candidates = []
    for idx, dist in zip(inv.index, d):
        if dist > float(row.tolerance_m):
            continue
        if name:
            candidate_name = norm(inv.at[idx, "name"])
            if candidate_name != name and not candidate_name.startswith(name + " "):
                continue
        candidates.append((dist, idx))
    if not candidates:
        return None
    candidates.sort()
    return candidates[0][1]


def main() -> None:
    inv = pd.read_csv(os.path.join(OUT, "amenity_inventory.csv"))
    inv["raw_use_class"] = inv["use_class"]
    inv["primary_eligible"] = True
    inv["access_alternative"] = False
    inv["identity_status"] = "resolved"
    inv["correction_ids"] = ""
    inv["correction_note"] = ""
    inv["merged_into"] = ""

    corrections = pd.read_csv(CORRECTIONS)
    log_rows = []

    for _, row in corrections.iterrows():
        idx = find_match(inv, row)
        if idx is None:
            log_rows.append({
                "correction_id": row.correction_id,
                "action": row.action,
                "matched": False,
                "record_id": "",
                "name": row.match_name,
                "note": "No match within tolerance; correction not applied.",
            })
            print(f"WARNING: {row.correction_id} did not match {row.match_name!r}")
            continue

        before = {
            "record_id": inv.at[idx, "record_id"],
            "name": inv.at[idx, "name"],
            "use_class": inv.at[idx, "use_class"],
            "suburb": inv.at[idx, "suburb"],
        }
        inv.at[idx, "correction_ids"] = (
            f"{inv.at[idx, 'correction_ids']};{row.correction_id}".strip(";")
        )
        inv.at[idx, "correction_note"] = (
            f"{inv.at[idx, 'correction_note']};{row.reason}".strip(";")
        )

        if row.action == "exclude":
            inv.at[idx, "primary_eligible"] = False
            inv.at[idx, "identity_status"] = "excluded"
        elif row.action == "reclassify":
            inv.at[idx, "use_class"] = row.new_use_class
            inv.at[idx, "identity_status"] = "reclassified"
        elif row.action == "merge":
            target = find_match(
                inv,
                pd.Series({
                    "match_name": row.merge_target_name,
                    "match_lat": row.merge_target_lat,
                    "match_lon": row.merge_target_lon,
                    "tolerance_m": 60,
                }),
            )
            if target is None:
                print(f"WARNING: {row.correction_id} merge target not found")
                continue
            if target == idx:
                print(f"WARNING: {row.correction_id} source and target are the same row")
                continue
            source_sources = set(str(inv.at[idx, "sources"]).split("+"))
            target_sources = set(str(inv.at[target, "sources"]).split("+"))
            merged = "+".join(sorted(s for s in source_sources | target_sources if s))
            inv.at[target, "sources"] = merged
            inv.at[target, "in_osm"] = "osm" in source_sources | target_sources
            inv.at[target, "in_overture"] = "overture" in source_sources | target_sources
            inv.at[target, "n_records"] = int(inv.at[target, "n_records"]) + int(inv.at[idx, "n_records"])
            inv.at[idx, "primary_eligible"] = False
            inv.at[idx, "identity_status"] = "merged"
            inv.at[idx, "merged_into"] = inv.at[target, "record_id"]
            if str(row.get("access_alternative", "no")).lower() == "yes":
                # The two source points may represent the same entrance
                # differently. Keep the alternate coordinate for the network
                # distance calculation only, never for the business count.
                inv.at[idx, "access_alternative"] = True
            inv.at[target, "correction_ids"] = (
                f"{inv.at[target, 'correction_ids']};{row.correction_id}".strip(";")
            )
            inv.at[target, "correction_note"] = (
                f"{inv.at[target, 'correction_note']};merged {before['name']} ({before['record_id']})".strip(";")
            )
        elif row.action == "flag":
            inv.at[idx, "identity_status"] = row.flag
        else:
            raise ValueError(f"Unknown action {row.action!r}")

        after = {
            "record_id": inv.at[idx, "record_id"],
            "name": inv.at[idx, "name"],
            "use_class": inv.at[idx, "use_class"],
            "suburb": inv.at[idx, "suburb"],
        }
        log_rows.append({
            "correction_id": row.correction_id,
            "action": row.action,
            "matched": True,
            "record_id": before["record_id"],
            "name": before["name"],
            "before_use_class": before["use_class"],
            "after_use_class": after["use_class"],
            "primary_eligible": bool(inv.at[idx, "primary_eligible"]),
            "identity_status": inv.at[idx, "identity_status"],
            "reason": row.reason,
            "evidence": row.evidence,
            "confidence": row.confidence,
        })

    inv.to_csv(os.path.join(OUT, "amenity_inventory_corrected.csv"), index=False)
    log = pd.DataFrame(log_rows)
    log.to_csv(os.path.join(OUT, "correction_log.csv"), index=False)

    primary = inv[inv.primary_eligible]
    print("\nCorrections applied:")
    print(log[["correction_id", "action", "name", "before_use_class",
               "after_use_class", "primary_eligible", "identity_status"]].to_string(index=False))
    print("\nStudy grocery counts before / after:")
    classes = ["supermarket", "standalone_convenience", "petrol_convenience", "specialist_grocery"]
    before_counts = inv[inv.in_study].raw_use_class.value_counts().reindex(classes, fill_value=0)
    after_counts = primary[primary.in_study].use_class.value_counts().reindex(classes, fill_value=0)
    print(pd.DataFrame({"raw": before_counts, "primary": after_counts}).to_string())
    print(f"\nRaw records: {len(inv)}; primary-eligible: {len(primary)}")
    print(f"Flagged identities: {(inv.identity_status != 'resolved').sum()}")


if __name__ == "__main__":
    main()
