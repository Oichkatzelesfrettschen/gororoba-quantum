# Plan closures: review record

Subject: five records under `docs/state/plans/`: `tuna-walsh-context`, `tuna-box-kite-depth-ladder`,
`ascella-associator-character-case`, `rocq-proof-change-replay` and `main-run-concurrency`. Tier T2. Both readers read the
first commit of the branch with one brief of five claims.

| Reader | Conditions | Verdict |
|---|---|---|
| agy, Neon low | sandboxed, tree unchanged | fix |
| opencode, Savant 1.4 free, high | read-only | fix |

| # | Reader | Finding | Disposition |
|---|---|---|---|
| 1 | both | The ladder receipt says the walks read opposite to omega; both X readouts have the sign of omega = -1 | Survives. Fixed: the receipt gives both values and says that the falsifier does not fire |
| 2 | Savant | The smallest edge reads 0.91556, which "at least 0.916" overstates | Survives. Fixed: at least 0.915 |
| 3 | Savant | The Y readouts of the walks (+0.2396 and +0.0489) would trip the acceptance text read literally | Survives in part. The case generator states the falsifier on <X_c> and predicts 0 in Y (`scripts/box_kite_cases.py`, "walks"). The receipt names the X readout and reports the Y deviation |
| 4 | both | The Ascella receipt cites 1.997074 beside a README that says 1.99732 | Survives as a mix-up of two jobs. Job e2bf833e reads 1.99732 and job 1277fa1d reads 1.997074; the receipt names both and cites both analyses |
| 5 | both | Three commit prefixes of the concurrency note are wrong in the last digit | Survives. Fixed: c0079a54, 1504d574, 4bba9155 |
| 6 | Savant | The cancelled runs have no record in the tree | Partial. The note names the GitHub Actions run list and the zero job count read there on 2026-12-22; the plan holds the command |
