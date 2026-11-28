"""Recalculate published aggregates from frozen address and scenario rows."""
import argparse
import csv
import json
import math
from pathlib import Path
from collections import Counter, defaultdict

STUDY = Path(__file__).resolve().parents[2]


def read(path):
    with path.open(newline='', encoding='utf-8') as source:
        return list(csv.DictReader(source))


def count(rows, weight, distance=None, limit=None):
    return math.fsum(float(row[weight]) for row in rows
                     if distance is None or float(row[distance]) <= limit)


def audit(outputs):
    addresses = read(outputs / 'address_access.csv')
    proposed = read(outputs / 'hypothetical_address_access.csv')
    groups = defaultdict(list)
    for row in addresses:
        groups[row['era']].append(row)
    cohorts = {}
    for cohort, rows in sorted(groups.items()):
        cohorts[cohort] = {}
        for model in 'ABCDE':
            weight = 'w' + model
            population = count(rows, weight)
            cohorts[cohort][model] = {'population': population, **{
                category: count(rows, weight, 'd_' + category, 800) / population
                for category in ('grocery_core', 'supermarket', 'standalone_convenience',
                                 'distributed_grocery', 'grocery_incl_petrol')
            }}

    def identity(row, distance):
        return (row['lon'], row['lat'], row['node'], float(row['wB']), float(row[distance]))

    existing_rows = Counter(identity(r, 'd_grocery_core') for r in addresses
                            if r['suburb'] == 'STRATHTULLOH')
    proposed_rows = Counter(identity(r, 'd_before') for r in proposed)
    if existing_rows != proposed_rows:
        raise ValueError('Baseline and hypothetical address rows disagree')
    for row in proposed:
        if float(row['d_after']) > float(row['d_before']):
            raise ValueError('Adding a destination cannot worsen access')

    population = count(proposed, 'wB')
    hypothetical = {}
    for threshold in (400, 800):
        before = count(proposed, 'wB', 'd_before', threshold)
        after = count(proposed, 'wB', 'd_after', threshold)
        hypothetical[threshold] = dict(before=before / population, after=after / population,
                                       additional=after - before, after_population=after)

    after_union_households = hypothetical[800]['after_population'] / 2.5
    has_proposed_distance = 'd_proposed_shop' in proposed[0]
    households = (count(proposed, 'wB', 'd_proposed_shop', 800) / 2.5
                  if has_proposed_distance else after_union_households)
    scenarios = read(outputs / 'feasibility_sensitivity.csv')
    pass_counts = {kind: sum(float(r['households_at_' + kind + '_break_even']) <= households
                             for r in scenarios) for kind in ('cash', 'economic')}
    return dict(cohorts=cohorts, hypothetical=hypothetical,
                after_union_households=after_union_households,
                **({'proposed_household_equivalents': households} if has_proposed_distance else {}),
                scenario_counts={**pass_counts, 'total': len(scenarios)})


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('outputs', type=Path, nargs='?', default=STUDY / 'outputs')
    print(json.dumps(audit(parser.parse_args().outputs), indent=2))
