# What the frozen pipeline reproduces

The local baseline was five commits ahead of the remote research branch. The remote tip predates the amenity corrections and figures. Both revisions are preserved in the baseline record. The audit uses the local revision named in the brief.

The first independent pass aggregated 32,274 address records and 3,844 hypothetical rows using Python's standard library. It did not import study code. Coordinates alone are not unique identifiers. The matching check uses the multiset of coordinate pairs, node, weight and existing distance. The tests distinguish after-coverage, new coverage and shop-specific reach.

The second pass independently recreated population joins from ABS and Vicmap, and shortest paths from the frozen GraphML using SciPy. It reproduced all five sets of address weights and found zero access classification disagreements at 200, 400, 800, 1,000 and 1,600 metres for the four independently routed classes. The graph reader came from OSMnx. The coordinate transformation, nearest point search and sparse routing are separate implementations. The corrected inventory was shared input, so this result does not independently validate store identity or completeness.

## Replay boundaries

A fresh Git export was run with the frozen raw source files and a new Python 3.11.17 environment installed from the 39 recorded versions. An earlier replay in the existing environment gave the same numerical results. Inventory, corrections, access, hypothetical, finances, validations and figure generation ran successfully. The primary numerical files were byte-identical at the original revision. The inventory QA timestamp changed to the time of execution even though the raw data did not. The online amenity page checks were not part of this frozen replay, so the validation files retained in that export were archival copies. Figure QA was run against regenerated figures.

A clean checkout alone cannot reproduce the study. Raw inputs are ignored by Git. The baseline OSM fetch wrote `walk_graph.graphml` with `retain_all=False`, while the analysis used `walk_graph_all.graphml`. The pipeline gives no Overture SQL despite the data README referring to it. Vicmap is queried live, and the graph and POI snapshot dates are separate. Reacquisition cannot be assumed to return the same data. The freshly dated receipt obscures this distinction.

Before an external release, deposit or provide controlled access to the permitted frozen inputs by hash. For each input record the upstream version, exact query, time, CRS, licence and retrieval receipt. Keep address point data under an appropriate disclosure policy. Archive the precise graph acquisition/filter configuration and POI query. Rebuild in a fresh pinned environment before calling the acquisition pipeline reproducible.

The [baseline manifest](replication/baseline.json) contains a byte-level inventory. The [environment list](replication/pre-audit-environment.txt) records observed versions. The [replication README](replication/README.md) gives executable instructions.

The audited re-run uses the same frozen geography and topology, with two evidence-backed inventory changes. The separately routed [audited output](replication/network-audited.json) matches the regenerated thresholds. The original and audited aggregate receipts are both retained.
