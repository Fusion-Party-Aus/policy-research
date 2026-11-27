# Commercial feasibility of a small neighbourhood shop

> **Research — not adopted Fusion policy.** This is a planning-grade scenario model, not a valuation, forecast, investment recommendation or advice to any operator.

## 1. What the model does

The model builds a monthly-equivalent annual profit and loss for five store formats under leased and owner-occupied tenure. It reports revenue, gross profit, rent or capital charge, labour, other fixed costs, EBITDA, break-even revenue, headroom, the number of households required at a stated capture rate, capital cost and payback.

It is deliberately simple. The purpose is to test whether the observed absence of small shops is consistent with commercial arithmetic, not to produce a bankable business case.

## 2. Assumptions

| Input | Base | Range tested / note |
| --- | ---: | --- |
| Trading days | 360 | 350–365 |
| Transactions per day, 50 m² | 120 | ±30% |
| Transactions per day, 80 m² | 180 | ±30% |
| Transactions per day, 120 m² | 260 | ±30% |
| Transactions per day, 150 m² + café | 320 | ±30% |
| Transactions per day, 240 m² | 420 | ±30% |
| Average basket, 50 m² | $9 | $8–10 |
| Average basket, 80 m² | $11 | $10–13 |
| Average basket, 120 m² | $14 | $12–16 |
| Average basket, 150 m² + café | $16 | $14–18 |
| Average basket, 240 m² | $18 | $16–20 |
| Gross margin, convenience | 30% | 27–33% |
| Gross margin, grocery | 27% | 24–30% |
| Gross margin, convenience + café | 32% | 28–36% |
| Rent, leased | $320–420/m²/yr | $250–550 |
| Fit-out | $1,400–1,800/m² | $900–2,500 |
| Equipment | $60,000 | $40,000–90,000 |
| Planning and professional fees | $25,000 | $15,000–50,000 |
| Contingency | 15% | 10–25% |
| Labour | $62,000 per FTE incl. on-costs | $55,000–70,000 |
| Other fixed | $28,000 + $85/m² | insurance, POS, marketing, waste, utilities, repairs |
| Stock | 3 weeks of COGS | 2–4 weeks |
| Working capital cost | 8% | 6–10% |
| Owner-occupied land | 400 m² at $450/m² | $300–700/m² |
| Owner-occupied construction | $3,000/m² | $2,500–3,500/m² |
| Opportunity cost of capital | 5% | 4–6% |
| Household top-up spend | $1,800/yr | $1,200–2,400 |
| Capture rate | 25% | 15–35% |

The household-required calculation is `revenue / ($1,800 × 25%)`. It is a **catchment-size equivalent**, not a prediction that one in four households will shop there.

## 3. Base-case results (leased)

| Format | Revenue | Gross profit | Rent | Labour | Other | EBITDA | Margin | Break-even revenue | Households required | Capex | Payback |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 50 m² micro-store | $388,800 | $116,640 | $21,000 | $74,400 | $32,250 | –$11,010 | –2.8% | $425,500 | 864 | $201,250 | n/a |
| 80 m² convenience | $712,800 | $213,840 | $30,400 | $111,600 | $34,800 | $37,040 | 5.2% | $589,333 | 1,584 | $244,950 | 6.6 yrs |
| 120 m² grocery | $1,310,400 | $353,808 | $40,800 | $161,200 | $38,200 | $113,608 | 8.7% | $889,630 | 2,912 | $304,750 | 2.7 yrs |
| 150 m² + café | $1,843,200 | $589,824 | $54,000 | $217,000 | $40,750 | $278,074 | 15.1% | $974,219 | 4,096 | $391,000 | 1.4 yrs |
| 240 m² larger | $2,721,600 | $762,048 | $76,800 | $279,000 | $48,400 | $357,848 | 13.1% | $1,443,571 | 6,048 | $484,150 | 1.4 yrs |

Owner-occupied tenure lowers the annual rent charge but adds land and construction to capital. At base case, the 80 m² store improves from $37k to $67k EBITDA but payback lengthens from 6.6 to 9.9 years. The 50 m² micro-store remains marginal ($10k EBITDA, 53-year payback).

## 4. What the model implies

1. **The smallest format does not work at base-case turnover.** A 50 m² store at 120 transactions a day and a $9 basket loses money before any owner's drawings. It needs either higher basket, lower rent (e.g. a converted garage or a subsidised site) or unpaid family labour.
2. **The 80 m² format is the first plausible leased model**, but its margin is thin (5%) and its break-even catchment is about 1,580 households.
3. **Formats above 120 m² need 2,900–6,000 households.** That is a suburb-scale catchment, not a neighbourhood-scale one. It explains why estates get one supermarket and few small shops.
4. **The café combination is the most robust format** because it raises basket and margin. But it is a food-and-drink premises, not a convenience shop, and it has different planning and fit-out requirements.
5. **Planning reform alone does not close the gap.** Even with a permit, the 50 m² format loses money and the 80 m² format is marginal. A site-cost or demand intervention is needed at the margin.

## 5. Sensitivity

The scenarios in [outputs/feasibility_scenarios.csv](../outputs/feasibility_scenarios.csv) run low/base/high turnover (±30%) for each format and tenure. The qualitative ranking is stable: 50 m² negative, 80 m² marginal, 120 m²+ positive at base. The 80 m² store moves from loss to profit within the low–high range, so its viability is genuinely uncertain.

The assumptions that matter most are:

- **Basket and transactions** — a 10% change in either moves EBITDA more than a 10% change in rent.
- **Labour** — the model assumes 1.8 FTE for 80 m². Unpaid owner labour or family labour can make the difference between loss and survival. This is common in milk bars and is not captured in the model.
- **Rent** — a converted dwelling or a community-owned site at near-zero rent changes the result materially.
- **Shrinkage and waste** — not modelled; convenience retail can lose 2–4% of revenue.

## 6. What would make the model wrong

- If actual baskets in Melton are materially higher than $11–14, the small formats are more viable.
- If operators use unpaid family labour, the 50–80 m² formats can survive on revenue that would not support hired staff.
- If rents for small suburban shopfronts are below $300/m², the 80 m² format improves.
- If the catchment is larger than 800 m because people drive to a local shop, the household requirement is easier to meet — but then it is not a walking-access intervention.

## 7. Reproduce

```bash
python scripts/feasibility.py
```

Outputs: `outputs/feasibility_scenarios.csv`, `outputs/feasibility_summary.json`.
