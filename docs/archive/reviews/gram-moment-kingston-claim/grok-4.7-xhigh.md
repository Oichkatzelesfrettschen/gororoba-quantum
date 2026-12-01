I'll review the Gram-moment claim against the preregistered rules and the collect record, read-only. First the workspace guide and this checkout's `AGENTS.md`, then the diff.

The guides are loaded. Next I take the branch diff and the claim, case, and collect files those three statements name.

The branch adds one claim object. I will check its numbers against the case rules and `collect.json`.

The stored summary averages replica values, so the first-moment range has to be recomputed from the block laws. I am checking the hashes and those reductions against the rules.

The pooled Gram-moment counts hold. The rule labels on the means do not, once a replica is the unit, and the boundary omits two limits the correction states.

The change is commit `b2188a121`, one object in `docs/state/research_state.json`. Hashes were checked with Python `sha256`; the rules were recomputed from `collect.json` with `pathion_gram_moment.aligned` and a 95 percent Student t on 14 replicas (`scipy.stats.t`, df 13). `scripts/research_state.py` was not run.

## The three review claims

1. **Unresolved.** The classification, the counts, the pooled moments, and "no replica void" match the file at the stated rounding. The labels "(rule 2)", "(rule 3)", and "(rule 4)" fail if those clauses bind each replica. `CASE.md:41-51` requires a replica count only in rule 1 and a replica void only in rule 5.
2. **Holds.** All three digests match. Computed.
3. **Fails.** The correction states a commit mismatch and a summary that lacks per-block first moments. The boundary names neither, and it misnames the void region.

## Findings

**1. Rules 2 to 4 fail on individual replicas. Measured; the quantifier is a hypothesis.**

`CASE.md:45-50` sets the misaligned mean in [0.235, 0.265], the aligned mean at least 0.45, and every first-moment block in [0.45, 0.55]. `CASE.md:43-44` is the only rule that says "pooled" and then adds a replica count. Replica means from `measured_statistics.summary_per_replica`:

| Replica | Misaligned mean of 40 blocks | Aligned mean of 24 blocks | First-moment mean |
|---|---|---|---|
| 8 | 0.227426 | 0.430562 | 0.443100 |
| 14 | 0.252829 | 0.449366 | 0.476814 |

Replica 8 also has 13 of 16 first-moment blocks outside [0.45, 0.55], minimum 0.430419. Replica 14's first-moment blocks stay inside that interval. The shot-pooled figures, which the statement quotes, sit inside every band: the 40-block null is 0.250533, the 24-block signal is 0.474542, and the 16 pooled first-moment blocks run from 0.484375 to 0.502432. The statement at `research_state.json:17469` attaches those pooled figures to rules 2, 3, and 4. The sentence that would make the pooled reading the registered endpoint is absent. The check that settles it is a reading of `CASE.md:41` against `CASE.md:45-50`, or one added sentence that names the estimand.

**2. "Inside the void band" contradicts rule 5. Proved.**

`CASE.md:51` voids a replica whose first-moment mean leaves 0.5 ± 0.10, the outside of [0.40, 0.60]. Replica 8 reads 0.443100, a distance 0.0569 from 0.5, so the void rule keeps it. `research_state.json:17473` calls that reading "inside the void band" in the same claim whose statement says no replica is void. The number 0.443 is the 1-based eighth row of `summary_per_replica`.

**3. The boundary omits limits the correction states. Record.**

`CASE-correction.md:10-12` states that commit `882f78998` is the only commit holding the module bytes the digest covers, that `record.json:122-125` names `fc1a3ff40` with `sources_modified: true`, and that the summary which ran records no per-block first moments. The boundary quotes the 40-block correction and the crossing thresholds. It leaves the commit and the missing summary fields out. The absence is in the file: `summary` and `summary_per_replica` contain `first_moment_mean` and `first_moment_spread`, and no `*_p1` key. The stated range is a later reduction of the stored laws. The same boundary also leaves out the case conditions at `CASE.md:34-37` (qubits 0-4 and 16 excluded, 8192 shots, repetition delay 20 µs). The raw metadata `rep_delay` is `2e-05`, so the delay that ran is the one the case names.

**4. "Above 0.22" is a tighter threshold than the formula. Computed.**

`CASE-correction.md:6` sets the null crossing at `r = sqrt(3/2) - 1 = 0.22`. The exact root is 0.224745. At r = 0.22, `(1.22)^2 / 4 = 0.3721`, below 3/8 = 0.375. `research_state.json:17473` says a readout error above 0.22 would cross. Values from 0.22 up to 0.224745 stay below 3/8. At selector depolarization 1/2 the aligned value equals 3/8, and `pathion_gram_moment.py:191` counts a block only when `value > 3/8`, so the count fails at 1/2. The boundary says "above 1/2".

**5. "Visibility about 0.9" collapses three ratios and an undefined one. Computed.**

`N_hat / N` from the pooled summary is 7.178606/8 = 0.897326, 10.775007/12 = 0.897917, and 3.773472/4 = 0.943368. The invertible operand has `N_hat = -0.085798` and no ratio. The 95 percent t intervals of the three ratios overlap ([0.840, 0.955], [0.854, 0.942], [0.869, 1.018]), so an operand difference is unresolved.

**6. The cited collect is not strict JSON. Proved.**

`collect.json:85967` stores `gm_e1pe17_aligned_mean` as the token `NaN`, and the same token appears on each replica row. `json.loads` with a `parse_constant` that raises reports `NaN`. Python's default loader accepts it. Current `pathion_gram_moment.py:195-196` omits the key when the aligned set is empty, which is the difference the correction's commit sentence records. This commit does not write that file.

## What matches

Computed: the three evidence digests equal the claim at `research_state.json:17476-17485`.

Measured, from the same collect, one job `dc5lvouq4uuc73aagfr0`, status DONE, 81 PUBs, 663552 shots:

- Zero of 896 replica-blocks (64 blocks times 14 replicas) is on the wrong side of 3/8. Every replica count is 8, 12, 4, 0. The tightest aligned block is replica 8, `gm_e1pe26_x2_p2` = 0.418213, gap 0.043213.
- Per-operand misaligned means 0.249602, 0.251657, 0.253276, 0.248659. "0.249 to 0.253" is the three-decimal rounding; the exact minimum is 0.000341 below 0.249. The rule's own 40-block mean is 0.250533, t interval [0.246386, 0.254680], which contains 1/4. The signed offset is +0.000533. The 0.015 bias clause in `CASE.md:46-47` stays quiet. The e26 interval excludes 1/4 by 5.9e-5.
- Aligned means 0.474729, 0.473927, 0.476013. "0.474 to 0.476" rounds 0.473927. The 24-block t interval [0.464433, 0.484652] contains the case model 0.484.
- First-moment mean 0.491956. Pooled blocks [0.484375, 0.502432], the stated [0.4844, 0.5024] at four decimals, and inside [0.45, 0.55]. `first_moment_spread` 0.028660 is the mean of the 14 replica spreads (`live_run.py:2958-2962` averages every summary key), a different estimand from that range.
- `N_hat` 7.178606, 10.775007, 3.773472, -0.085798, the stated 7.18, 10.78, 3.77, -0.09.
- Recomputed selector-00 probabilities from the stored laws differ from the collector's `p2` by at most 1.617e-6 over 896 values, the 6-decimal rounding in the measured laws.
- The 81st measured member is `gm_e1pe10_x0_p2_isolated`. The 80 scientific members are complete. The case asked for 80 members and 81 PUBs.

## Beyond the evidence

The pooled numbers are in `collect.json`. The step past them is calling those numbers rules 2, 3, and 4 while replicas 8 and 14 miss the mean floors, and calling 0.443100 a void-band reading. The settling check is the estimand sentence named above. A second step is "above 0.22" and "visibility about 0.9", settled by the arithmetic in findings 4 and 5.

## Conjectures

- Replica 8 is one placement that shifts the null, the signal, and the control down together and still classifies every block. Hypothesis. Falsifier: that placement's readout errors and T1 values sit in the middle of the other thirteen. Cheapest test: join the per-replica physical qubits in the PUB manifests to `placed_qubit_calibration` and compare readout error and T1.
- Replica 14 is a smaller signal dip, aligned mean 0.449366, with a normal null 0.252829 and a normal control 0.476814. Hypothesis. Falsifier: its aligned blocks are the deep or high-readout blocks, and a readout inversion lifts the mean through 0.45. Cheapest test: that placement's routed CZ counts and readout errors beside replica 8.
- A relaxation lift of the null above 1/4 is unresolved. The 40-block interval contains 1/4. Hypothesis, already bounded by that interval. A readout-inverted repeat of the 40-block mean is the next check; this review did not run it.

## Steelman

On the shot-pooled estimand, every registered decision holds. Rule 1 holds on 14 of 14 replicas, above its floor of 12, and on every block. The null interval contains 1/4, so the depolarizing-null clause does not fire. The single most useful repair is to name the estimand for rules 2 to 4, to replace "inside the void band" with the distance 0.0569 inside [0.40, 0.60], and to copy the correction's commit sentence into the boundary.
