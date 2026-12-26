# Review of the Heron gate-frame crossover

The [design](../../../design/heron-offset-crossover.md) proposes a within-calibration experiment.
The local T3 round covers hardware design, statistical sizing and more than 300 changed lines.
The fixed input is `d5bb4a388676e7d67960c691d86619186750de25` against `43cc14d09`.
The acting Codex review precedes reconciliation with independent static reads by Gemini 4 Neon
high, Muse Ember 1.1 free and Mistral Medium 3.5 high. The Neon retry uses a fixed copy after a
timeout and a branch-tracking change. The independent reads cover the original six files.
Commit `ed29aeefd` contains the repairs, the ordered-shot analysis and its on-demand gate.
Those additions receive local replay and test coverage. Hosted review remains open.

## Brief

Read the six changed files and directly cited public evidence. Use static inspection only.
Check whether the identity and X draws preserve all 162 local operators at matched dense slots.
Look for a sign error, changed measurement or missing template. Check the packing bound against
a missing fork or physical contact. Challenge the finite randomization test with unequal exposure,
unbalanced assignments and integer tails. Check each coefficient, the cost transfer and causal
scope. Rank defects by consequence, cite the source and give each a remedy. Name the strongest
missing control and a cheap falsifier. Separate retained results, new implementation and proposals.
The parent runs the [test module](../../../../tests/gororoba_quantum/test_heron_crossover.py).

## Reconciliation

| Finding | Disposition and evidence |
|---|---|
| Codex and Muse identify a gap between rates and the integer tail. | Survives. The [analysis module](../../../../gororoba_quantum/heron_crossover.py) checks cell balance, transitions, integer successes and complete equal exposures. Injecting eight extra D+ counts per tile gives −96. Exchanging half the blocks returns the tail to one. The future case still binds realized assignments and requires exactly 32 primary blocks. |
| Muse and Neon identify label ambiguity and missing binding tests. | Survives. Sampling-node matrices pin I and X before propagation. The actual draws match the probe sizes. The two-box CZ test checks both net dressing layers independently. A swapped input, changed delay or terminal X fails its corresponding check. |
| Neon and Muse identify unchecked mappings and fork drift. | Survives. The [replay](../../../../scripts/heron_offset_crossover.py) checks one job, unique program coverage, original and template names, classical names and measurement order. Both sides must have the six-vertex fork. The operator and graph tests answer distinct questions. |
| Neon questions fixed exclusions and missing calibration values. | Survives. The retained policy supplies the exclusion set. Missing SX, readout and directional CZ values exclude the affected site or edge. |
| Muse questions the collection dates. | Refuted. The [case readout](../../../../results/live/2026-11-30T074018.802086Z/readout.json) names the two later acquisition directories in jobs 2 and 3. The case directory preserves the earlier plan. All 32 raw selector means equal the corresponding collection values. |
| Neon and Mistral question frame scatter, cross-sign sharing and the visibility sum. | Survives. The design requires site correspondence across signs and both A contrasts. Consecutive batches in the retained gate arm show 2.45 times the per-tile variance of interleaved batches. Drift or storage order can contribute. The shot-only bound excludes such variation. |
| Codex, Muse and Mistral question carryover and the eight-pair power estimate. | Boundary. The sharp null concerns the joint assignment. The design adds a first-period diagnostic. The paired t model measures sensitivity to the old scatter. It cannot size the mixed job by itself. |
| All readers distinguish ideal operators from physical pulses. Neon proposes a sparse boxed arm. | Boundary. D and T agree in ordered native slots before service processing. The final scheduler audit remains mandatory. A boxed sparse arm could separate single-qubit synthesis from pulse density in D − S. The present secondary contrast combines both. |
| The old snapshot and old timing may overstate feasible width and understate billing. | Boundary. The mixed runner, fresh layouts, score floor, frame-aware power and sub-job price remain [planned](../../../state/plans/open/heron-offset-crossover.json). A matched noisy simulation can challenge a gate-count explanation of visibility loss. Device attribution still needs a controlled acquisition. |

## Qualification

The pinned CPython 3.14.7 environment runs the following checks on the local implementation.
The [replay instructions](../../../design/heron-offset-crossover.md#offline-replay) give the environment
and direct command. The on-demand gate passes on CPU. The six test files give 64 passes.
Pinned Ruff and mypy pass on all three touched Python files.

```sh
sh ci/pr_checks.sh gates --gates core-heron-offset-crossover
"$PYTHON" -W error -m pytest -q \
  tests/gororoba_quantum/test_heron_crossover.py \
  tests/gororoba_quantum/test_pathion_complex_kernel_map.py \
  tests/gororoba_quantum/test_composite_placement.py \
  tests/gororoba_quantum/test_heron_multiprogramming_contracts.py \
  tests/ci/test_manifest.py tests/ci/test_gate_derivations.py
```

The hosted integration suite and IBM execution remain outside the local result.

## Acquisition challenge and simultaneous controls

The independent Neon high scope review reads a fixed export of `4cc576948`. The initial
worktree check detects concurrent branch tracking changes. The isolated repeat completes.
The brief challenges the value of the device question, the half-best placement limit,
physical order, shot allocation, visibility and cost. The acting review and Neon agree
that an offset alone fails to identify mitigation. The live screen rules out twelve tiles.
The [revised decision](../../../design/heron-offset-crossover.md#acquisition-decision-from-the-december-12-screen)
keeps the stop and separates a simultaneous assignment from the original proposal.

| Reader | Finding | Disposition |
|---|---|---|
| Neon | The apparent improvement fits attenuation in part. | The complex-only contraction predicts −0.005137. The coherent simulation also separates odd response from residual loss. |
| Neon | Fixed tiles invite false device-level inference. | The block test concerns a sharp joint null on tested tiles. A heterogeneous population with mean zero satisfies a different null. The proposed false-positive percentage depends on an assumed population. |
| Neon | Randomizations can explain excess group variance. | The stored order alone cannot identify the source. More frames at fewer shots merits a measured overhead comparison. |
| Neon | Padding alters ordinary XX and circuit order remains unspecified. | The four-cell comparison drops ordinary XX. The physical schedule, reset effects, signal criterion and timing still require qualification. |

The implementation brief on `8aa84de6f` challenges the placement gate, order invariance,
integer arithmetic, provenance and the statistical model. The separate Neon implementation
call returns a quota error. The scope review stands independently. The acting review
records the following checks before reconciliation.

| Reader | Finding | Disposition |
|---|---|---|
| Acting | Opposite monitor weights can mix schedules at fixed sign. | A planted D− and T− pair passes the old validator. The new validator requires a same-schedule sign pair. A regression test reproduces the failure and passes after repair. |
| Acting | An inactive phase injection satisfies sign symmetry. | The replay also requires real separation and complex response at the positive endpoint. |
| Mistral Medium 3.5 high | Joint response can arise from memory or neighboring tiles. | The design restricts the claim to the joint assignment. An identity-only sham and a reset sensitivity check belong in any successor case. |
| Mistral | A different floor may recover placements. | The retained policy fixes half best. The table also reports the bound before the cut. Lowering it changes the design. |
| Mistral | Physical timing and tile correlations can invalidate inference. | A column assigns one circuit. Label balance survives reordered circuits. The bootstrap resamples whole multivariate groups but treats cells independently. It supplies conditional sensitivity only. |
| Mistral | A factor of seven may be missing from the overflow bound. | Refuted. Seven labels a cell. The signed coefficients have magnitude one. The bound covers all 1,200 entries before any partial sum. |
| Muse | A predecessor can change outcomes after reordering. | The test now enumerates all 24 orders. Relabeling fixed counts preserves the score. Adding one count after T+ produces both signs across those orders. |
| Muse | Independent cell draws and centering erase covariance and heterogeneity. | The six- and twelve-tile figures apply only to the bootstrap model. Neither figure qualifies the ten-tile alternative. |
| Muse | Candidate generation might omit footprints. | The runner calls `packing.candidate_replicas`, which enumerates non-induced VF2 mappings and scores each admissible mapping. The live bound applies to that specific pattern, policy and calibration. |
| Muse | Opposite monitor weights admit mismatched signs. | The same counterexample as the acting review fails after the fix. Register-to-fork binding and final delays remain hardware prerequisites. |
| Muse | A reordered QRNG value list may pass. | Refuted. `qrng_seeds.read_record` calls `anu_qrng.admit`, which checks the raw digest and compares the parsed list to the retained values. |

The [screen output](placement-screen.json) retains the operational flags, calibration times,
score threshold, cardinalities and physical witnesses. The runner enumerates each screen at
read time. The output omits the full IBM Target and rejected mappings. A later read can
test a new calibration. It cannot reconstruct every rejected candidate at this one.

The CPU gates on `4461d61bd` pass in 63.7 seconds for the operator and coherent replay
and 11.1 seconds for the historical sensitivity check. The six test files above give 67
passes. The expanded 24-order control passes in the 14-test crossover module.

### Sonnet check of the proposed repairs

Claude Sonnet 5.5 high receives the implementation brief and the monitor and simulation
patch against the same export. The screen SHA256 is
`e733262907df1db1eb87598142355059828d703ff1cf257daaeaaf4416670e71`.

| Finding | Disposition |
|---|---|
| The floor determines the stop. | The design makes the calibration and cut explicit. A looser floor tests a different admission rule. The analysis scripts expose no submission route. |
| Misjoined arrays and synthetic exposures cannot certify real data. | The offline test supplies synthetic counts. The case requirements now specify circuit binding and actual shot counts. The permutation check assumes correct joins. |
| The monitor repair succeeds. Candidate finiteness needs a negative test. | A trailing NaN score now exercises rejection. |
| The null count is a point estimate. | The fixed replay threshold checks that seed. Conditional validity comes from exchangeability under the sharp null. The reported lower bounds concern only injected alternatives. |
| The contraction interpretation needs a derivation. | The sums minus real contrasts give 0.547188 − 0.018173 and 0.383018 − 0.003532. The conditional calculation identifies no physical cause. |
| Frame words remain outside the replay. | The allocation reserves indices 32 through 47 for a separate exploratory frame check. The retained replay uses deterministic I and X. Source admission checks the draw. |
| Partial injection or swapped labels can preserve symmetry. | The simulation counts one extra RZ per CZ. The frame probe validates matrices before propagation. The zero-error controls and recovered selector means check wire 5. The statevector gate covers the first tile of each member only. |

### Hosted review

The hosted round on `0b7683dba` finds a historical read in the routine placement
test and serial work across independent templates. The routine test now uses a
six-wire fixture. The on-demand replay verifies the eight retained inputs and
dispatches template preparation through the ordered process pool. All 14 routine
tests pass with the audit marker excluded. The three-worker replay output matches
the earlier JSON byte for byte, including all 162 comparisons and the phase sweep.
