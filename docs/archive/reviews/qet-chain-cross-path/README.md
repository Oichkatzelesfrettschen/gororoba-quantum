# Review record: comparison of the QET chain record across numeric paths (gororoba-quantum PR 1398)

Tier T3 from `workspace/review_tier.py`. Raw reports stay in ignored files.

| Pass | Reader | Model | Commit read | Outcome |
|---|---|---|---|---|
| pair, first | agy | gemini-4-neon-low | 2914269f9 | 5 findings; branch-tracking entries of the shared git config changed during the run, the tree did not |
| pair, second | opencode | opencode-go/subq-savant-1.4-free#high | 2914269f9 | 10 findings; its shell was denied |
| later | NVIDIA | nvidia-api/auto, answered by nemotron-3.5-lightning-30b-a3b | 60082c244, public brief | confirms the claims, no new finding; two larger models gave no report |
| later | grok | grok-4.7 high | 60082c244 | 4 findings |
| later | vibe | mistral-5-0-flash | 60082c244 | 4 findings |

## Findings and dispositions

| # | Reader | Finding | Disposition |
|---|---|---|---|
| A1 | agy | the minimum pair of the recomputed record is never checked | Fixed in 60082c244: both records' pairs are read, and a pair outside the chain is refused |
| A2, S2 | agy, opencode | the path identity omits libm, glibc and the CPU model, and a cap that selects the native core skips the byte rule | Caps: fixed in 60082c244, the realized core and targets decide. libm and CPU model: boundary. A difference they cause meets the byte rule and fails, so no wrong record passes |
| A3, S7 | agy, opencode | ENERGY covers inputs and one-term fields; the docstring claims that every bound is propagated from 1e-14 | Fixed in 60082c244: 47 inputs are exact, and the docstring and README separate propagated bounds from fixed tolerances |
| A4, S4 | agy, opencode | widening a tolerance survives the tests; the key test is parametrized over the keys it tests | Fixed in 60082c244: each constant times 10 fails a test; the key list is literal; two more decision cases |
| S1 | opencode | the record holds a stale script digest | Refuted: sha256sum of the script equals the digest in record.json; that reader had no shell |
| S3 | opencode | the bound of E_B_closed omits the error of C_b | Fixed in 60082c244: the docstring derives that the omitted term stays below RELATIVE of the value, and the code requires C_b > 0.01 |
| S5, S10 | opencode | two README sentences on the runs | Fixed in 60082c244 |
| S6 | opencode | a tie carries two errors against one bound | Refuted: ENERGY is a tolerance on the difference; the observed margins agree far inside it |
| S8 | opencode | no rule for NaN | Fixed in 60082c244 by a test: a NaN fails every comparison and is refused |
| S9 | opencode | fit_bounds selects points by a weaker predicate than the fit | Boundary: a different selection changes the point count, which the guard refuses |
| V1 | vibe | `--check` compares no field of the `environment` block, whose orientation flags the README cites | Fixed in 11990f62e: compared on the path that wrote them; "Limits" names them as uncompared elsewhere |
| V2 | vibe | the product state at k = 0 is exactly zero and was held to a rounding limit | Fixed in 11990f62e: exact |
| V3 | vibe | decisions() clears the extremes of a plateau, and the docstring says every value | Fixed in 11990f62e: the docstring says so |
| V4 | vibe | 445 and 447 changed fields, native and X86_V3 targets for the Haswell run | Fixed in 11990f62e: the README reconciles the two runs |
| G1 | grok | a stored identity residual of 5e-11 exceeds the threshold of the producer and passes | Fixed in 11990f62e: the stored record passes the producer's `validate` first |
| G2 | grok | the prediction says every bound follows from 1e-14 | The prediction keeps its committed bytes; the README states the deviation |
| G3, G4 | grok | the pair rule carries a relative term; two sentences overshoot | Fixed in 11990f62e |
