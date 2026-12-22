# Tuna-17 drive-context case: review record

Subject: `docs/evidence/qi-tuna17-interleaved-rounds/circuit_repeats.py` and its record, the draft case
`docs/notes/quantum_inspire/tuna17-drive-context-bracket-case-draft.md`, and the qualified texts of the crosstalk arm.
Tier T3. Both readers read commit 4a1e3aa5a with one brief of six claims.

| Reader | Conditions | Verdict |
|---|---|---|
| agy, Neon low | sandboxed; replayed the script. The tree check reported a change of the shared git configuration: another branch's tracking entries were removed during the run, and the reviewed tree is unchanged | fix |
| opencode, Savant 1.4 free, high | read-only shell without Python; recomputed by hand from the record | fix |

## Findings

| # | Reader | Finding | Disposition |
|---|---|---|---|
| 1 | both | The sizing compared contrasts normalized by the readout span with a scatter in raw P(1), 6 to 11 percent too large | Survives. Fixed in `raw_contrast`: contrast, repeat difference and scatter share raw P(1) |
| 2 | agy | `sizing.rows[].retained` carried the opposite sign to the case's contrast on the ladder conditions | Survives. Fixed by the same function; the case names `sizing.rows` as the source of the sign |
| 3 | Savant | For [class, all, class] the chronological difference has the opposite sign to class minus all-17 | Survives as wording. Fixed: each adjacent difference is class minus all-17 whichever ran first |
| 4 | Savant | A batch whose single job runs first or last carries a linear drift into the contrast | Survives. Fixed: the test fits the effect and one drift term, with 6 degrees of freedom and critical value 4.597 |
| 5 | Savant | The prediction Q at least 4 is guaranteed by the retained repeat | Partial. The repeat spans 78 s and the jobs of a batch 8 to 16 s, so Q near 1 stays possible. Fixed: the record gives the Q of each scatter model (1, 15.4, 94.4) and the case names what each value says |
| 6 | Savant | The random-walk variance of a bracketed contrast is 0.75 of a step and the mean over batches 0.875 | Refuted: with independent steps a and b, x2 - (x1 + x3)/2 = (a - b)/2 has variance step / 2, so the mean over half bracketed batches is 0.75. The docstring now states the derivation |
| 7 | Savant | The 13 flags at 128 pulses are 12 class contrasts and one pair contrast | Survives. Fixed in the case |
| 8 | Savant | The claim statement still asserts a context dependence while its boundary says unresolved | Survives. Fixed in `docs/state/research_state.json`: the statement calls it the registered label |
| 9 | both | The all-17 circuit changes the neighbors' state at readout together with their drive | Boundary: the case states it under the decision rule |
| 10 | agy | A pilot on the 256-pulse condition alone costs 16 batches and about 177 s | Survives. The case runs that condition first and lets it be approved alone |
| 11 | Savant | A batch of five circuits would hold two contrasts and two repeats | Boundary: the runner holds a hardware batch to three circuits |
| 12 | Savant | Batches of three equal circuits at fewer shots would measure the scatter alone | Boundary: they carry no contrast; the bracketed batch measures the scatter as well |

After findings 1 and 4 the flags with power 0.8 fall from 7 to 5 of 27 under the random walk and stay at 1 of 27 under
independent offsets.
