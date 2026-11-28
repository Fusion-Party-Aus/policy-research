# Second adversarial review: financial model correction

> **Research — not adopted Fusion policy**

Review date: 27 November 2026. Scope: the commercial feasibility model, the household-requirement metric, owner-occupied capital accounting, working capital, labour cost, the VicSmart intervention and the causal confidence of H3 and H7.

## 1. The error

The first model computed the household requirement as:

```
households = scenario revenue / (household spend × capture rate)
```

This answers "how many households are implied by the assumed turnover". It does **not** answer "how many households are needed to break even". The break-even revenue was computed correctly, but the household column was tied to scenario revenue, not break-even revenue.

The effect was material:

| Metric | First model | Corrected |
| --- | ---: | ---: |
| 80 m² leased, households at scenario revenue | 1,584 (mislabeled "required") | 1,584 (correctly labeled scenario) |
| 80 m² leased, households at corrected legacy cash break-even | 1,584 (wrong) | **1,310** |
| 80 m² leased, households at refined cash break-even | not reported | **1,661** |
| 80 m² leased, households at economic break-even | not reported | **1,942** |

The first report concluded that the Strathtulloh catchment (~1,610 households at the time) was "at or below the threshold for the smallest viable format". The corrected accessibility baseline reduces the catchment proxy to about 1,430 households. The corrected legacy figure, 1,310, is **below** that catchment. That changes the interpretation from "not viable" to "cash-viable under the original assumptions", but with a thinner margin than the earlier draft suggested.

## 2. Root cause

1. **Two revenue concepts, one column name.** The model had `revenue` (scenario) and `break_even_revenue`, but the household metric used `revenue` for both. The label "required households" concealed the error.
2. **No reconciliation test.** The first model had no assertion that profit is zero at break-even, or that the household metric is derived from the break-even revenue. A single identity test would have caught it.
3. **Owner-occupied accounting was incomplete.** The notional rent was charged on land and building only, while fit-out and working capital were omitted from the capital base. Payback then used total capex, mixing a cash payback with an incomplete capital charge.
4. **No working capital.** Opening stock and a cash buffer were absent, so capital employed and the capital charge were understated.
5. **Optimistic labour.** $62,000 per FTE did not reflect casual loading, weekend penalties, superannuation, leave or workers' compensation.
6. **No owner remuneration.** An owner-operated store could appear profitable while paying the owner nothing for full-time work.

## 3. Corrections made

- Three household metrics: scenario revenue, cash break-even, economic break-even.
- Total capital employed = capex + working capital; capital charge applied to the total.
- Owner-occupied capital charge at 6%; leased at 12% on fit-out and working capital.
- Opening stock (3 weeks COGS) and cash buffer (4 weeks cash costs) included.
- Shrinkage/waste at 2.5% of revenue.
- Loaded labour at $78,000 per FTE, with a $70,000–88,000 range.
- Owner remuneration at $75,000 for owner-operated stores, included in economic break-even.
- Economic profit reported after owner remuneration and capital charge.
- 375-scenario sensitivity across capture, spend, gross margin and establishment cost.
- 23 automated assertions, including break-even reconciliation, tenure-specific capital charges and a staffing-coverage check.

## 4. What the corrected numbers mean

The formula correction alone (legacy cost assumptions) produces the figure the human review identified: **1,310 households** for the 80 m² leased store. Against a 1,430-household catchment proxy, that is an 8% margin. Under those assumptions, the store is marginally viable at the catchment.

The refinements change the answer:

- Shrinkage (2.5%) reduces the net margin from 30% to 27.5%.
- Award-loaded labour adds about $28,000 a year versus the old $62,000/FTE assumption.
- Together they raise cash break-even to **1,661 households** — 3% above the catchment.
- Owner remuneration ($75,000) and the capital charge ($34,746) add about $110,000 to the annual hurdle, raising economic break-even to **1,942 households** — 21% above the catchment.

So the corrected conclusion is not "viable" or "not viable". It is:

> The site can cover cash operating costs at full maturity if it achieves the assumed basket and capture. It cannot also pay a market owner salary and a commercial return on capital. The margin between cash and economic break-even is the owner's unpaid labour and the cost of capital.

That is a more defensible reading of a marginal small retailer than either the original "below threshold" claim or a simple "1,310 < 1,430, therefore viable" reading.

### 4.1 Staffing coverage

The 1.8 FTE assumption for the 80 m² store is 68.4 paid hours a week. The model's trading assumption is 12 hours a day, 7 days, with 1.1 staff on average — 92.4 hours. The gap is 24 hours a week, or 0.63 FTE.

If that gap is paid at the award-loaded rate, cash break-even rises to **2,060 households** and economic break-even to **2,344**. The 1,310 and 1,661 figures therefore assume the gap is absorbed by unpaid owner/manager overtime or shorter trading hours. A leased store cannot rely on an owner's unpaid labour. This is the most important remaining sensitivity in the model.

## 5. Sensitivity

Across 375 scenarios for the 80 m² leased store:

- cash break-even 753–5,077 households (median 1,757);
- economic break-even 858–6,158 households (median 2,111);
- economic profit negative in every scenario (–$89,031 to –$2,561);
- at about 1,430 households, 31.2% of scenarios are cash-viable and 18.7% economically viable.

This is not a robustly viable format. It is a format whose viability depends on assumptions the study does not observe: actual rent, basket, labour mix and capture. The honest policy conclusion is that a planning reform can remove a barrier, but it cannot manufacture a viable business case in a thin catchment.

## 6. VicSmart reconciliation

The first intervention list proposed a "10-day VicSmart route for small shops". That is inconsistent with the statutory finding:

- Clause 71.06-1 makes an application VicSmart only if a permit is required **only** under the provisions specified as VicSmart, and not under any other provision.
- A new convenience shop needs a use permit under cl 32.08-2, which is not a VicSmart provision.
- A combined use-and-buildings application is therefore not VicSmart. A separate buildings-only application might qualify after the use is approved, but that adds a second process.

The intervention has been corrected to a **code-assessable or deemed-approval route**, with pre-approved designs and a model permit pathway. VicSmart is no longer presented as the fix for a new shop.

## 7. Causal confidence moderated

**H3 (subdivision design).** The spatial pattern is consistent with a missing site network, but no cadastral audit of small commercial lots was completed. The hypothesis is now **partially supported, medium confidence**, not "strongly supported". The report says "plausibly the absence of a site network", not "the cause".

**H7 (measurement artefact).** OSM recall is quantified at 16.3% overall, 12.5% contemporary and 17.1% established. That is strong evidence against an OSM-only analysis. But Overture is not ground truth, and no field audit was done. H7 is now **"not supported as the sole explanation; residual uncertainty"**, medium-high confidence, rather than "rejected".

The public summary and briefing already used cautious language; they have been checked again and retain the distinction between observed pattern, plausible mechanism and demonstrated causation.

## 8. What would still change the conclusion

- Actual rent below $300/m², or a subsidised/community site: lowers both break-evens materially.
- Actual basket above $13 or capture above 30%: makes the 80 m² format cash-positive and closer to economic viability.
- Unpaid family labour: can make the store survive on cash flow while returning nothing for the owner's time.
- A larger catchment (1,900+ households) or a café combination: changes the format economics more than a planning reform.
- A field audit finding unclassified corner stores in contemporary estates: would weaken the format contrast.

## 9. Sign-off conditions

Before publication or merge, a human reviewer should:

1. Re-run `scripts/feasibility.py` and `scripts/test_feasibility.py`; confirm 23/23 assertions pass.
2. Check the 80 m² row: legacy 1,310, cash 1,661, economic 1,942; coverage-consistent cash 2,060 and economic 2,344.
3. Confirm the catchment figure (about 1,430 households) and the 2.5 persons-per-household assumption.
4. Decide whether the $78,000 loaded FTE and $75,000 owner remuneration are appropriate for the policy question.
5. Confirm the VicSmart correction and the moderated H3/H7 language.
6. Treat the result as a scenario, not a forecast or a valuation.

## 10. Residual weaknesses

- The model is deterministic; it does not simulate distributions or correlation between inputs.
- Rent, basket and capture are not observed for these sites.
- The 2.5 persons-per-household conversion from residents to households is an assumption; the address data could support a direct household count.
- The capital charge rates (6% owner, 12% leased) are judgement calls, not market evidence.
- The owner remuneration is a single national figure, not a local market wage.
- No tax, depreciation, GST or financing structure is modelled.
- The model does not distinguish a new-build shop from a conversion, which have different capex and approval paths.
