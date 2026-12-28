# Review record: claims and count-level decomposition for 25 acquisitions (gororoba-quantum PR 1406)

Tier T3 from `workspace/review_tier.py`. Raw reports stay in ignored files. The ruling of 2026-12-03 that the Garnet
Grover-plane run stays without a claim ([record](../research-state-claim-links/README.md)) is superseded by the owner's
request of 2026-12-23 to claim every acquisition.

| Pass | Reader | Model | Commit read | Outcome |
|---|---|---|---|---|
| pair, first | agy | gemini-4-neon-high | 6ff536bb2 | 6 findings; it recomputed the figures of every claim from the raw files |
| pair, second | opencode | opencode-go/deepseek-v4.1-flash#high, paid | a7a871994 | 7 findings; it recomputed the figures of all 13 claims |
| last local | Advisor | advisor tool | e74886555 | 4 points on dates and gates, all fixed; the class of the Grover claim stands |
| hosted | Codex | one round | de1f6a947 | 3 findings, all fixed |

## Findings and dispositions

| # | Reader | Finding | Disposition |
|---|---|---|---|
| A1 | agy | sentinels were read from mode 8 on, and the case file names modes 4 to 11: 12 leakage rates and 32 contrasts wrong | Fixed in 1e6cd0f2d: the modes come from the case file, and the build stops when a count differs from the retained report. No figure of a claim statement was among them except the sentence on rising sentinel fractions, now stated by predecessor |
| A2 | agy | the Ry emulator is no noiseless twin, as a note of 2026-10-17 measured | Fixed in 1e6cd0f2d: a claim of its own, exploratory, citing the note |
| A3 | agy | wrong estimators pass the self-test and the tests | Fixed in 1e6cd0f2d: hand-computed fixtures for each estimator; the mutants of the report fail, and five of them were rebuilt and rerun apart from the author |
| A4 | agy | the Grover claim lacks the gate that replays its decision | Fixed in 1e6cd0f2d |
| A5 | agy | three sentences above their evidence | Fixed in 1e6cd0f2d |
| A6 | agy | wording on the commit dates, evidence of the hardware runs, two guards | Fixed in 1e6cd0f2d |
| P1 | opencode | T, S, Y, reset and four half turns of the circuit simulator have no fixture | Fixed: a circuit with a certain outcome for every supported gate, and a test that none is missing |
| P2 | opencode | the shot-order result is corrected within one job | Fixed: README and claim state 0.0044 within the job and 0.053 over the 12 jobs |
| P3 | opencode | the pair-influence gate stands outside `prediction.json`, so the Grover decision would not be preregistered | Refuted: the written case states the rule from 2026-11-23 01:37 UTC, and the job was submitted at 16:26 UTC. The claim names the rule, the reading before the gates, and that commit history alone dates it |
| P4 | opencode | qubits 10 and 12 are data qubits and no selectors | Fixed |
| P5 | opencode | 2.447e-7 against "2.4e-7" is a rounding | Fixed |
| P6 | opencode | the selector positions assume 17 qubits | Fixed: a string of another length stops the build |
| P7 | opencode | the build compares a part of the retained report | Fixed: the README names the compared fields |
| C1 | Advisor | the date given for the last change of the decision module is wrong | Fixed: two later commits stand at 10:12 and 10:13 UTC, also before the submission; the text now cites the written case |
| C2 | Advisor | the Tuna-17 times are run labels | Fixed: the raw records give 06:29, 06:54 and 08:49 UTC |
| C3 | Advisor | the gate fixtures use every gate without separating them | Fixed: seven more circuits; every swap of two fixed gates and every reversed rotation axis now fails |
| C4 | Advisor | the two new gates had not run through the gate runner | Run: both pass |
| X1 | Codex, hosted | a second Quantum Inspire reader bypasses the receipt, job and histogram checks of `qi_records.py` | Fixed for all three providers: every run is read through `iqm_records`, `qd_records` or `qi_records`, and the own parsing is removed. All 25 runs and the three hardware twins validate; no number of the record moves, and eight file digests join it |
| X2 | Codex, hosted | the test of the retained record replays history in a workflow | Fixed: removed; the gate `core-acquisition-decomposition-self-test` holds it on demand |
| X3 | Codex, hosted | 192 served unitaries are computed serially (1.17 s and 0.50 s) | Fixed: they run through `parallel.py` |
| T1 | hosted tests | the record holds floats and has no binding to the runner image | Fixed: written in the image with the bytes this host writes, and bound |
| T2 | runner image | on an empty home directory the pool workers race to create perceval's data directory, and the warning ends the run | Fixed: the parent imports perceval before the pool starts |
