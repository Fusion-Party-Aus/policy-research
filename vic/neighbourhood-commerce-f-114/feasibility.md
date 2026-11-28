# Commercial feasibility of a small neighbourhood shop (corrected)

> **Research — not adopted Fusion policy.** This is a planning-grade scenario model, not a valuation, forecast, investment recommendation or advice to any operator.

## 1. Correction notice

The first version of this model calculated the household requirement as:

```
households = scenario revenue / (household spend × capture rate)
```

That is the number of households needed to **generate the assumed revenue**. It is not the number needed to **break even**. The break-even calculation used the correct revenue formula, but the household column used scenario revenue, so every published household requirement was too low.

The corrected model reports three separate metrics:

| Metric | Formula | What it answers |
| --- | --- | --- |
| Households at scenario revenue | `revenue / (spend × capture)` | How large a catchment the assumed turnover implies |
| Households at cash break-even | `cash break-even revenue / (spend × capture)` | How large a catchment covers cash operating costs |
| Households at economic break-even | `economic break-even revenue / (spend × capture)` | How large a catchment covers cash costs **plus** owner remuneration and a capital charge |

The formula-corrected **80 m² leased** figure under the original cost assumptions is **1,310 households** — versus about **1,431** households in the hypothetical Strathtulloh catchment proxy (`outputs/feasibility_catchment.json`). The proxy is the modelled population within 800 m after the addition divided by 2.5 persons per household; it is not a store-specific trade area. That is the number a reader should use if the original assumptions are retained.

The additional refinements requested by review — award-loaded labour, shrinkage, working capital, owner remuneration and a capital charge — raise the requirement. They are reported separately so the driver of each result is visible.

## 2. What changed beyond the formula

### 2.1 Owner-occupied capital charge

The old model treated owner-occupied tenure as rent-free and then charged an opportunity cost on land and building only. That understated the capital employed and double-counted in the payback calculation. The corrected model:

- includes land, building, fit-out, professional costs and working capital in **capital employed**;
- applies a **6%** capital charge to total capital employed for owner-occupied stores;
- applies a **12%** capital charge to fit-out and working capital for leased stores;
- reports **economic profit** after the capital charge and owner remuneration.

Payback is reported on total capex only and is not treated as a return on capital.

### 2.2 Opening stock and working capital

Working capital now includes:

- **opening stock**: three weeks of cost of goods sold;
- **cash buffer**: four weeks of cash fixed costs.

Both are included in capital employed and attract the capital charge. The old model omitted them.

### 2.3 Shrinkage and waste

A **2.5% of revenue** shrinkage/waste rate is deducted from gross profit. The net margin used for break-even is therefore `gross margin − 2.5%`, not the gross margin alone.

### 2.4 Staffing, penalty rates and owner remuneration

Labour is costed at **$78,000 per FTE loaded**, not $62,000. The load covers:

- base retail award wage;
- casual loading;
- weekend and public-holiday penalties;
- superannuation;
- leave and workers' compensation.

For owner-operated stores, one FTE is owner labour and is remunerated at **$75,000**; the remaining FTE is hired. Owner remuneration is included in economic break-even but not in cash break-even, because it is a drawings/return item rather than a cash wage paid to a third party.

### 2.5 Staffing coverage

FTE by format is set to cover trading hours, not just peak service: 1.6 (50 m²), 1.8 (80 m²), 2.6 (120 m²), 3.5 (150 m² + café) and 4.5 (240 m²). These are coverage assumptions, not a roster.

## 3. Assumptions

| Input | Base | Range tested / note |
| --- | ---: | --- |
| Trading days | 360 | 350–365 |
| Transactions/day, 50 m² | 120 | ±30% |
| Transactions/day, 80 m² | 180 | ±30% |
| Transactions/day, 120 m² | 260 | ±30% |
| Transactions/day, 150 m² + café | 320 | ±30% |
| Transactions/day, 240 m² | 420 | ±30% |
| Basket, 50 m² | $9 | $8–10 |
| Basket, 80 m² | $11 | $10–13 |
| Basket, 120 m² | $14 | $12–16 |
| Basket, 150 m² + café | $16 | $14–18 |
| Basket, 240 m² | $18 | $16–20 |
| Gross margin | 27–32% | 25–35% in sensitivity |
| Shrinkage/waste | 2.5% of revenue | 2–4% |
| Loaded FTE cost | $78,000 | $70,000–88,000 |
| Owner remuneration | $75,000 | $60,000–90,000 |
| Rent, leased | $320–420/m²/yr | $250–550 |
| Fit-out | $1,400–1,800/m² | $900–2,500 |
| Equipment | $60,000 | $40,000–90,000 |
| Planning/professional | $25,000 | $15,000–50,000 |
| Contingency | 15% | 10–25% |
| Opening stock | 3 weeks COGS | 2–4 weeks |
| Cash buffer | 4 weeks cash costs | 2–6 weeks |
| Capital charge, leased | 12% | 10–15% |
| Capital charge, owner | 6% | 5–7% |
| Land | 400 m² at $450/m² | $300–700/m² |
| Construction | $3,000/m² | $2,500–3,500/m² |
| Household top-up spend | $1,800/yr | $1,200–2,400 |
| Capture rate | 25% | 15–35% |

## 4. Base-case results

| Format | Tenure | Revenue | EBITDA | Economic profit | HH at scenario revenue | HH at cash break-even | HH at economic break-even | Legacy corrected HH |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 50 m² micro-store | leased | $388,800 | –$71,130 | –$98,808 | 864 | 1,439 | 1,662 | 1,129 |
| 50 m² micro-store | owner | $388,800 | $27,870 | –$80,312 | 864 | 639 | 1,513 | 974 |
| 80 m² convenience | leased | $712,800 | –$9,580 | –$44,326 | 1,584 | **1,661** | **1,942** | **1,310** |
| 80 m² convenience | owner | $712,800 | $98,820 | –$18,253 | 1,584 | 785 | 1,731 | 1,084 |
| 120 m² grocery | leased | $1,310,400 | $39,248 | –$6,546 | 2,912 | 2,556 | 2,971 | 1,977 |
| 120 m² grocery | owner | $1,310,400 | $158,048 | $28,299 | 2,912 | 1,478 | 2,655 | 1,641 |
| 150 m² + café | leased | $1,843,200 | $175,994 | $117,002 | 4,096 | 2,770 | 3,215 | 2,165 |
| 150 m² + café | owner | $1,843,200 | $307,994 | $166,307 | 4,096 | 1,776 | 2,843 | 1,790 |
| 240 m² larger | leased | $2,721,600 | $217,808 | $141,748 | 6,048 | 4,150 | 4,813 | 3,208 |
| 240 m² larger | owner | $2,721,600 | $372,608 | $206,293 | 6,048 | 2,801 | 4,250 | 2,598 |

"Legacy corrected HH" is the original cost assumptions with only the formula fixed. It is retained for reconciliation, not as the primary result.

## 5. The 80 m² leased store and the Strathtulloh catchment proxy

| Measure | Households | Compared with about 1,434 catchment |
| --- | ---: | --- |
| Scenario revenue | 1,584 | 10% above |
| Cash break-even (legacy assumptions, corrected formula) | **1,310** | 9% below |
| Cash break-even (refined: shrinkage + award-loaded labour) | **1,661** | 16% above |
| Economic break-even (refined + owner remuneration + capital charge) | **1,942** | 35% above |

The formula correction alone changes the interpretation from "the store needs 1,584 households to generate its assumed revenue and 1,310 to cover the original cost base" to "the original cost base breaks even below the catchment". That is a real improvement in viability.

The refinements then move it back:

- Shrinkage and award-loaded labour add about **$29,000** to annual cash costs, so cash break-even rises to **1,661 households** — about 16% above the catchment.
- Owner remuneration and the capital charge add about **$35,000** more, so economic break-even rises to **1,942 households**.

### 5.1 Staffing coverage check

The 1.8 FTE assumption for the 80 m² store is **68.4 paid hours a week**. The coverage assumption used in this model is 12 hours a day, 7 days, with 1.1 staff on average — about **92.4 hours a week**. The gap is **24 hours a week**, or 0.63 FTE.

That gap is real. It can be covered by:

- the owner working unpaid overtime (common in owner-operated stores);
- shorter trading hours;
- lower service levels at quiet times; or
- additional hired labour.

If the gap is staffed at the award-loaded rate, the 80 m² leased store's cash break-even rises to **2,060 households** and economic break-even to **2,344** (`outputs/feasibility_coverage.csv`). The 1,310 and 1,661 figures therefore assume the coverage gap is absorbed by unpaid owner/manager time or reduced hours. A leased store cannot rely on an owner's unpaid labour, so 2,060 is the more realistic cash threshold for that tenure.

This is the most important remaining sensitivity in the model. It also explains why many small stores are owner-operated: the business only works if someone donates the hours that the roster does not pay for.

The honest conclusion is therefore:

> At full maturity, the hypothetical Strathtulloh site is **above the original cash break-even but below the refined cash break-even**, and about a quarter below economic break-even. A leased 80 m² store can cover its original cash costs if it captures about one household in four within 800 m and holds the assumed basket; award-loaded labour and shrinkage remove that margin. It cannot also pay a market owner salary and a commercial return on capital without lower rent, higher margin, higher spend or a larger catchment.

That is different from both the original "below the smallest viable threshold" claim and the corrected-formula "viable" reading. The difference is driven by labour and capital assumptions, which the sensitivity table exposes.

## 6. Sensitivity

The 80 m² leased store is tested across:

- capture 15–35%;
- household top-up spend $1,200–2,400/year;
- gross margin 25–35%;
- establishment cost multiplier 0.8–1.3.

Across 375 scenarios:

- cash break-even ranges from **753 to 5,077 households** (median 1,757);
- economic break-even ranges from **858 to 6,158 households** (median 2,111);
- economic profit is negative in every scenario (range –$89,031 to –$2,561);
- at a catchment of about 1,434 households, **31.2%** of scenarios are cash-viable and **18.7%** are economically viable.

The scenario is therefore not robustly viable, but it is not uniformly hopeless. The outcome depends on assumptions that a real operator would know and this study does not: actual basket, actual rent, actual labour mix and actual capture.

## 7. Automated tests

`scripts/test_feasibility.py` runs 23 assertions, including:

- the legacy 80 m² figure is 1,310 ± 5;
- household identities for scenario, cash and economic break-even;
- EBITDA is zero at cash break-even and economic profit is zero at economic break-even;
- capital employed = capex + working capital;
- working capital = opening stock + cash buffer;
- owner stores have no rent and a 6% capital charge;
- leased stores have no owner remuneration and a 12% charge;
- economic break-even ≥ cash break-even;
- payback is reported only when EBITDA is positive;
- net margin = gross margin − shrinkage;
- sensitivity is monotonic in capture and spend.

All 23 pass. Receipt: `outputs/feasibility_tests.json`.

## 8. What would change the conclusion

- A rent below $300/m² or a subsidised/community site lowers cash and economic break-even materially.
- A basket above $13 or a capture rate above 30% makes the 80 m² format cash-positive and closer to economic viability.
- Unpaid family labour can make a store survive on cash flow that does not reward the owner's time; that is a distributional choice, not a viable business model.
- A larger catchment (1,900+ households) or a café combination changes the format economics more than a planning reform does.

## 9. Reproduce

```bash
python scripts/feasibility.py
python scripts/test_feasibility.py
```

Outputs: `outputs/feasibility_scenarios.csv`, `outputs/feasibility_sensitivity.csv`, `outputs/feasibility_coverage.csv`, `outputs/feasibility_summary.json`, `outputs/feasibility_tests.json`.
