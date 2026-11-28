"""Reconstruct a fully staffed leased-store example and trade-area sensitivity."""
import itertools
import json
from pathlib import Path


def break_even(gross_margin, fixed, establishment, cost_of_capital,
               inventory_weeks=3, reserve_weeks=4, shrink=.025):
    """Solve for turnover at zero surplus, with inventory growing with turnover."""
    contribution = gross_margin - shrink
    inventory_per_dollar = (1 - gross_margin) * inventory_weeks / 52
    fixed_capital = establishment + fixed * reserve_weeks / 52
    economic_contribution = contribution - cost_of_capital * inventory_per_dollar
    if contribution <= 0 or economic_contribution <= 0:
        raise ValueError('No positive break-even turnover')
    return (fixed / contribution,
            (fixed + cost_of_capital * fixed_capital) / economic_contribution)


def grid(households, full_roster):
    fixed = 380 * 80 + 28_000 + 85 * 80
    roster = 12 * 7 * 1.1 / 38 if full_roster else 1.8
    fixed += roster * 78_000
    passing = [0, 0]
    cases = itertools.product(
        (.15, .20, .25, .30, .35), (1200, 1500, 1800, 2100, 2400),
        (.25, .27, .30, .32, .35), (.8, 1, 1.3))
    for capture, budget, margin, cost_multiplier in cases:
        capex = (80 * 1600 + 60_000 + 25_000) * 1.15 * cost_multiplier
        hurdles = break_even(margin, fixed, capex, .12)
        revenue = households * budget * capture
        for i, hurdle in enumerate(hurdles):
            passing[i] += revenue >= hurdle
    return dict(cash=passing[0], economic=passing[1], total=375)


def main():
    network = json.loads(Path(__file__).with_name('network-audited.json').read_text())
    households = network['candidate']['results']['30']['800']['store_population'] / 2.5
    fixed = 80 * 380 + 28_000 + 80 * 85 + (12 * 7 * 1.1 / 38) * 78_000
    establishment = (80 * 1600 + 60_000 + 25_000) * 1.15
    cash, economic = break_even(.30, fixed, establishment, .12)
    revenue = 180 * 11 * 360
    sales_from_local = households * 1800 * .25
    local_census_size = 3.2
    local_size_households = households * 2.5 / local_census_size
    result = dict(candidate_household_equivalents=households,
                  local_2021_household_size_sensitivity=dict(
                      household_size=local_census_size,
                      candidate_household_equivalents=local_size_households,
                      full_roster_grid=grid(local_size_households, True)),
                  full_roster_grid=grid(households, True),
                  unfilled_roster_grid=grid(households, False),
                  base_example=dict(scenario_revenue=revenue, fixed_opex=fixed,
                      establishment_capital=establishment, cash_break_even_revenue=cash,
                      economic_break_even_revenue=economic, local_revenue_at_assumed_capture=sales_from_local,
                      cash_shortfall_revenue=cash - sales_from_local,
                      economic_shortfall_revenue=economic - sales_from_local,
                      cash_transactions_per_day=cash / (11 * 360),
                      economic_transactions_per_day=economic / (11 * 360)))
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
