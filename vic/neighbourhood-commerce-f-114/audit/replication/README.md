# Reproducing the audit

The comparison revision is `6d4e3744eee3d469173ea7794f793478be6420b9`. The fetched remote branch was its ancestor `6bdd8046b4997812cdac03ac9ad169ab6b48176a`. The audit branch began at the local revision supplied in the brief. The pre-existing edit to `interventions.md` is identified by hash and stays outside the audit commits.

`baseline.json` records the SHA-256 of frozen inputs and outputs. The reference interpreter was Python 3.11.17 on macOS arm64. `pre-audit-environment.txt` lists the existing environment's installed distributions. Keep the raw snapshot read-only and run a replay in a disposable directory. A Git archive contains the scripts and tracked outputs. It omits raw inputs.

Run from the study directory with the packages in the environment inventory:

1. `python audit/replication/reconcile.py /path/to/baseline/outputs` recalculates the original aggregates without using the research implementation.
2. `python audit/replication/population.py` reconstructs the five population weights from the raw files and compares them with the address records. It writes the SA2 reconciliation. Redirect stdout to `audit/replication/population.json`.
3. `python audit/replication/network.py` rebuilds the routing problem from the graph, address table and inventory. It writes retailer removals and alternative node scores. Redirect stdout to `audit/replication/network.json`.
4. `python audit/replication/commercial.py` reads the audited independent route result and solves the break-even calculation. Redirect stdout to `audit/replication/commercial-audited.json`.

The independent tests and the original scripts test different things. Replaying the original scripts demonstrates that the frozen inputs reproduce the committed outputs. The independent calculations can reveal arithmetic, routing and denominator errors. Neither establishes field validity.

Use a new environment with `uv venv --python 3.11.17 /path/to/venv` followed by `uv pip sync --python /path/to/venv/bin/python audit/replication/pre-audit-environment.txt`. This recreated all 39 package versions on macOS. Exact source data are still required.

The original `network.json`, `commercial.json` and `reconciled.json` describe the immutable comparison snapshot. To reproduce the audited versions, point the scripts at the current study outputs. Run `python audit/replication/network.py --suffix=-audited` and write stdout to `audit/replication/network-audited.json`. The original files remain useful for measuring the effect of the correction. Do not replace them with audited outputs.
