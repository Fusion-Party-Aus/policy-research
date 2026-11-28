# What would an 80 m² shop need to sell?

Exploratory F-114 research, updated 28 November 2026. Use these results to identify which assumptions need evidence.

The fully staffed leased example requires roughly $927,000 in annual sales to meet its modelled operating cost. It needs roughly $1.06 million to meet the modelled capital charge as well. At the assumed basket of $11, those are about 234 and 268 transactions per trading day. We have not measured customer demand at the proposed location.

| Example assumption | Value |
| --- | ---: |
| Paid coverage, 12 hours per day for seven days with 1.1 staff on average | 92.4 hours per week |
| Modelled annual rent at $380/m² | $30,400 |
| Loaded annual staffing cost at $78,000 per FTE | $189,663 |
| Other annual operating costs | $34,800 |
| Gross margin less assumed losses | 27.5% of sales |
| Fit-out and establishment capital | $244,950 |

At the example point, about 2,892 modelled residents are within an 800-metre walk of the hypothetical shop. Another 656 reach only existing shops. The proposed-shop reach represents about 900–1,160 households under the 2021 local and original household-size assumptions. The remaining uncertainty extends beyond household size. Not all are customers, and some customers may travel further.

The previous 1,434-household comparison counted residents who could reach any retailer after the addition. Its 375-scenario grid also omitted 24 hours of weekly staff coverage. Correcting the denominator, roster and inventory finance leaves 15 cash break-even cases and four economic break-even cases at 1,157 household equivalents. The grid varies annual top-up spending, capture, margin and establishment costs. It does not assign probabilities to these inputs. At the base $1,800 and 25% assumptions, inner walking demand contributes about $521,000 in sales. The model would require other sales or different cost and margin assumptions to meet its hurdles.

Opening 12 hours daily is a modelling choice. A different roster changes costs and may change sales. The scenario assumes a loaded award rate, aggregate costs and a stable trading year. It lacks an actual lease, hourly roster, basket and demand evidence, financing schedule, equipment replacement and working-capital stress test. The owner case combines occupancy and operation and does not demonstrate a wage or return an operator could earn.

[Commercial audit](audit/commercial-audit.md) explains the assumptions, accounting distinctions and evidence gaps. [Independent calculation](audit/replication/commercial.py) solves break-even separately from the main model. [Scenario grid](outputs/feasibility_sensitivity.csv) and [catchment reconciliation](outputs/feasibility_catchment.json) record the current outputs. Earlier versions remain in Git and the [correction history](corrections.md).
