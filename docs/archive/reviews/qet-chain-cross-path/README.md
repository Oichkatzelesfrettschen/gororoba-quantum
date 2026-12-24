# Review record: comparison of the QET chain record across numeric paths (gororoba-quantum PR 1398)

Tier T3 from `workspace/review_tier.py`. Raw reports stay in ignored files.

| Pass | Reader | Model | Commit read | Outcome |
|---|---|---|---|---|
| pair, first | agy | gemini-4-neon-low | 2914269f9 | 5 findings; branch-tracking entries of the shared git config changed during the run, the tree did not |
| pair, second | opencode | opencode-go/subq-savant-1.4-free#high | 2914269f9 | 10 findings; its shell was denied |
| later | NVIDIA | nvidia-api/auto, answered by nemotron-3.5-lightning-30b-a3b | 60082c244, public brief | confirms the claims, no new finding; two larger models gave no report |
| later | grok | grok-4.7 high | 60082c244 | 4 findings |
| later | vibe | mistral-5-0-flash | 60082c244 | 4 findings |
| full pass | agy | gemini-4-neon-high | 4f7f04e3f | 7 findings; the config of the shared clone gained branch-tracking entries during the run, the tree did not change |
| full pass | opencode | opencode-go/deepseek-v4.1-flash#high, paid | 97f4b53d1 | 5 findings; its shell was denied |
| last local | Advisor | advisor tool | d0f54261d | no logic error in the last fixes; 2 findings and three figures of the pull-request text |
| hosted | Codex | one round | 636a70690 | 2 findings, both fixed |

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
| H1 | agy high | an empty or partial `environment` reads as another path and drops the byte rule on the path that wrote the record; a forced core in `caps` passes | Fixed: `check_environment` refuses a missing field, another type, an empty library list and a forced kernel; ten test cases. A well-formed block that names another path still selects the bounded rule, and the README says that this rule is weaker |
| H2 | agy high | a critical summary accepts a pair outside its 28 curve pairs, and a stored minimum is held to itself | Fixed: the pair belongs to the pairs of its summary, and its margin meets the minimum of this path |
| H3 | agy high | decisions() leaves out the ratio of the two critical exponents | Fixed: both edges of the band of five ratios; validate reads the same band |
| H4 | agy high | validate() checks neither `ff_closed_E_B` nor `ff_identity_A` | Fixed: both below 1e-12; the record holds at most 4.3e-15 |
| H5 | agy high | the bound of the ordered fall is of first order and reads A_ab where the closed form reads <Y Y> | Fixed: the fall, the closed forms and the fits read <Y Y>, the fall takes its largest corner and a logarithm its exact error; bounds come from the record of this path. Two tests |
| H6 | agy high | README and design note name 1e-14 alone as the source of the fit bounds | Fixed: both name the relative tolerance of 1e-9 |
| H7 | agy high | "every integer stays equal" contradicts the tied pairs; the order of prediction and run is shown by commits alone | Fixed in both texts |
| P1 | opencode | an empty target list or a library entry of other types still reads as another path | Fixed: `check_environment` reads the elements; four more test cases |
| P2 | opencode | the README counts 71 decisions, and the ratio rule makes 81 | Fixed |
| P3 | opencode | the share of the relative term is below 99 % for the long window | Fixed: the README states no figure |
| P4 | opencode | the relative part of a bound read the stored value | Fixed: both parts and the decisions read the record of this path |
| P5 | opencode | the error of A is h times that of <Y Y>, and the code took h = 1 | Fixed |
| C1 | Advisor | `check_environment` compares the library count of the record with that of this host, so a host with another count refuses a good record | Fixed: the block is held to its own form, with a test |
| C2 | Advisor | no run on this machine's own path since the last fixes | Run natively on the AVX2 host: the bounded rule passes |
| X1 | Codex, hosted | the 16 margins of the named pairs run serially, each with its own SVD | Fixed: the distinct pairs, 8 of 16 on the retained record, run through `parallel.py` on one BLAS thread each; a test counts one call for each pair. 1.18 s before, 0.51 s after on six workers |
| X2 | Codex, hosted | an empty library list, which a macOS host with Accelerate writes, is refused | Fixed: it stands when the block's machine is `arm64` or this host lists none; an x86_64 or aarch64 block without a library is still refused on a host that lists one. The same rule covers an empty target list. Six test cases |
