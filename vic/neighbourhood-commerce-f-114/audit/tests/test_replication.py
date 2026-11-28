import csv
import importlib.util
import json
import math
from pathlib import Path
import unittest

AUDIT = Path(__file__).resolve().parents[1]


def load(name):
    spec = importlib.util.spec_from_file_location(name, AUDIT / 'replication' / (name + '.py'))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class AuditTests(unittest.TestCase):
    def test_break_even_revalues_inventory_at_its_own_turnover(self):
        commercial = load('commercial')
        cash, economic = commercial.break_even(.30, 250000, 245000, .12)
        self.assertAlmostEqual(cash * .275, 250000)
        capital = 245000 + 4 * 250000 / 52 + economic * .70 * 3 / 52
        self.assertAlmostEqual(economic * .275 - 250000 - .12 * capital, 0)

    def test_paying_for_opening_hours_cannot_improve_profit(self):
        commercial = load('commercial')
        full = commercial.grid(1157, True)
        gap = commercial.grid(1157, False)
        self.assertLess(full['cash'], gap['cash'])
        self.assertLess(full['economic'], gap['economic'])

    def test_accessibility_union_must_not_be_used_as_shop_catchment(self):
        catchment = self.catchment_module()
        counts = catchment.coverage_counts(
            baseline=[100, 150, 900, 901], proposed=[900, 200, 500, math.inf],
            weights=[2, 3, 5, 7], threshold=800)
        self.assertEqual(counts, dict(baseline=5, after_any=10, proposed_only=8,
                                     newly_served=5, already_served_reached=3))

    def test_high_influence_false_destination_and_duplicate_stay_out(self):
        with (AUDIT.parent / 'outputs/amenity_inventory_corrected.csv').open(newline='') as f:
            records = {row['record_id']: row for row in csv.DictReader(f)}
        dwelling = records['cd878c35a58c']
        duplicate = records['4297ea5d8e52']
        self.assertEqual(dwelling['primary_eligible'], 'False')
        self.assertEqual(dwelling['access_alternative'], 'False')
        self.assertEqual(duplicate['merged_into'], 'a9e170a6a2eb')
        self.assertEqual(duplicate['access_alternative'], 'False')

    def test_independent_reroute_matches_audited_thresholds(self):
        network = json.loads((AUDIT / 'replication/network-audited.json').read_text())
        for category in ('grocery_core', 'supermarket', 'standalone_convenience', 'distributed_grocery'):
            self.assertTrue(all(v == 0 for v in network[category]['differences_by_threshold'].values()))
        corrected = load('reconcile').audit(AUDIT.parent / 'outputs')
        self.assertAlmostEqual(corrected['proposed_household_equivalents'],
                               network['candidate']['results']['30']['800']['store_population'] / 2.5)
        self.assertEqual(corrected['scenario_counts'], {'cash': 15, 'economic': 4, 'total': 375})

    @staticmethod
    def catchment_module():
        path = AUDIT.parent / 'scripts' / 'hypothetical.py'
        spec = importlib.util.spec_from_file_location('hypothetical', path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module


if __name__ == '__main__':
    unittest.main()
