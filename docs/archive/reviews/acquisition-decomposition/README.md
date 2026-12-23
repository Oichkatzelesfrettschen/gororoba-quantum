# Review record: claims and count-level decomposition for 25 acquisitions (gororoba-quantum PR 1406)

Tier T3 from `workspace/review_tier.py`. Raw reports stay in ignored files. The ruling of 2026-12-03 that the Garnet
Grover-plane run stays without a claim ([record](../research-state-claim-links/README.md)) is superseded by the owner's
request of 2026-12-23 to claim every acquisition.

| Pass | Reader | Model | Commit read | Outcome |
|---|---|---|---|---|
| pair, first | agy | gemini-4-neon-high | 6ff536bb2 | 6 findings; it recomputed the figures of every claim from the raw files |

## Findings and dispositions

| # | Reader | Finding | Disposition |
|---|---|---|---|
| A1 | agy | sentinels were read from mode 8 on, and the case file names modes 4 to 11: 12 leakage rates and 32 contrasts wrong | Fixed in 1e6cd0f2d: the modes come from the case file, and the build stops when a count differs from the retained report. No figure of a claim statement was among them except the sentence on rising sentinel fractions, now stated by predecessor |
| A2 | agy | the Ry emulator is no noiseless twin, as a note of 2026-10-17 measured | Fixed in 1e6cd0f2d: a claim of its own, exploratory, citing the note |
| A3 | agy | wrong estimators pass the self-test and the tests | Fixed in 1e6cd0f2d: hand-computed fixtures for each estimator; the mutants of the report fail, and five of them were rebuilt and rerun apart from the author |
| A4 | agy | the Grover claim lacks the gate that replays its decision | Fixed in 1e6cd0f2d |
| A5 | agy | three sentences above their evidence | Fixed in 1e6cd0f2d |
| A6 | agy | wording on the commit dates, evidence of the hardware runs, two guards | Fixed in 1e6cd0f2d |
