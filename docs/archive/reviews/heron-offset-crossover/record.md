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
| The old snapshot and old timing may overstate feasible width and understate billing. | Boundary. The mixed runner, fresh layouts, score floor, frame-aware power and sub-job price remain [planned](../../../state/plans/heron-offset-crossover.json). A matched noisy simulation can challenge a gate-count explanation of visibility loss. Device attribution still needs a controlled acquisition. |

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
