# Brief: deep dive on the pair-B selector-contrast deficit of the six-qubit complex kernel map

Read first: gororoba-quantum AGENTS.md. Work read-only: change no file except your report; never commit, push, stash, submit to a provider or start a cloud resource; spawn no subagents. This host runs no builds, Python batches or test suites (owner rule): read and reason; where a check needs computation, write the exact command (Python against the retained files, run from the repository root with GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096) and the output that would confirm or refute the claim; the orchestrator runs it on the compute host.

Repository: gororoba-quantum at origin/main (this checkout, docs/local is ignored). Material:
- gororoba_quantum/pathion_complex_kernel_map.py (the group), gororoba_quantum/pathion_kernel_map.py (the pinned real template, _pair_summary, the per-output estimator), gororoba_quantum/select_lcu.py (SELECT).
- The approved case and its readout: results/live/2026-11-29T183039.871579Z/CASE.md and CASE-approval.md.
- The runs: results/live/2026-11-29T184307.452373Z (ibm_fez, 7 replicas), 2026-11-29T184443.771480Z (ibm_kingston, 10), 2026-11-29T184621.210235Z (ibm_marrakesh, 8; replica 4 void). Each collect.json [1] holds measured (per-replica outcome laws over 64 outcomes y + 32 s), measured_statistics (summary, summary_per_replica, summary_interval), measured_summary_readout_corrected, replayed_statistics (the Aer replay under the calibration at execution). record.json holds the transpiled members, routed CZ counts and placements.
- Context: results/live/PATHION_KERNEL_MAP_FINDINGS.md (the retained real map at 155 to 167 CZ: visibility 0.09 to 0.12, an i^j-dependent loss, placements where visibility falls to zero).

## The observation

The six-qubit map reads, for each operand e_i + t e_j, the selector contrast c = P_plus(s=0) - P_minus(s=0), ideally N/16 with N the nullity over C. Pair A is e_1 + i e_3 (N_C 16) with its real twin e_1 + e_3 (N 0); pair B is e_1 +- i e_26 (N_C 12) with its real twin e_1 + e_26 (N 4). The complex circuit is the real template plus two virtual rz gates (S on data qubit h, the highest bit of i^j, after the oracle; S on the selector after its first H). Measured (pooled, non-void replicas):

| | fez | kingston | marrakesh |
|---|---|---|---|
| routed CZ, pair A complex / real | 136 / 117 | 130 / 130 | 130 / 130 |
| routed CZ, pair B complex / real | 149 / 149 | 155 / 155 | 155 / 155 |
| c(e_1 + i e_3), c(e_1 + e_3) | 0.378, +0.020 | 0.522, +0.021 | 0.431, -0.020 |
| c(e_1 + i e_26), c(e_1 - i e_26), c(e_1 + e_26) | 0.083, 0.080, 0.064 | 0.138, 0.133, 0.084 | 0.115, 0.113, 0.046 |
| twin estimator 16 c_C/(c_C+c_R), pair B | 9.08, 8.91 | 9.96, 9.83 | 11.40, 11.37 |
| per-replica slope of c_C on c_R, pair B (+i), Student t 95 % | 1.24 [-0.80, 3.28] | 1.27 [0.19, 2.35] | 1.73 [0.73, 2.74] |
| per-output visibility (signed mean of the 32 output contrasts), pair B complex vs real | 0.124 vs 0.122 | 0.170 vs 0.168 | 0.142 vs 0.139 |
| per-output nullity estimate (half-sum / visibility), e_1 + i e_26, e_1 - i e_26, e_1 + e_26 | 10.55, 9.84, 8.69 | degenerate (replica visibilities near 0) | 13.42, 12.24, 8.52 |
| readout-corrected selector contrast, e_1 + i e_26 / e_1 + e_26 | 0.0887 / 0.0675 | 0.1397 / 0.0850 | 0.1112 / 0.0462 |
| Aer model visibility (dry run) | 0.52 to 0.74 | | |

Ideal: c_C / c_R = 3 for pair B; c(e_1 + e_3) = 0. On kingston replicas 1 and 3 the pair-B contrast inverts (visibility -0.06, -0.32) while pair A stays at 0.61, 0.65.

## Two checks already run (computed from the retained per-replica values; verify, do not assume)

- Selector contrast divided by per-output visibility x N/16, per replica, Student t 95 % over non-void replicas:
  e_1 + i e_26: 0.86 [0.56, 1.15] fez, 1.07 [0.95, 1.18] kingston, 1.10 [0.97, 1.23] marrakesh;
  e_1 - i e_26: 0.80 [0.54, 1.06], 1.07 [0.96, 1.17], 1.10 [0.95, 1.25];
  e_1 + e_26 (real twin): 2.19 [1.67, 2.71], 1.84 [0.99, 2.69], 1.42 [0.77, 2.07].
- The Aer replay (`replayed_statistics`, the calibration at execution) reads both near 1 (1.03 to 1.08) and the pair-B ratio
  c_C/c_R at 2.89 to 2.94, so the modeled noise does not produce the effect.
- Reading under test: the anomaly is an excess in the real twin's selector contrast, not a deficit of the complex
  circuits; the merged readout (CASE-approval.md) frames it the other way.
- Caveat: per-output visibility is not a neutral yardstick; its response to data-register errors depends on the split of
  +1 and -1 output bins, 28/4 for the complex operands of pair B and 20/12 for its real twin (check these counts).

## Your task, in five roles, one section each

1. Red team: attack every reading above and in CASE-approval.md. Which numbers or inferences fail? Is "offset-like term" or "equal per-output visibility" wrong or ill-posed? Recompute what you can from the formulas.
2. Black team: the failure modes that would make any conclusion wrong (compilation differences between twins beyond CZ count, routing, measurement crosstalk, leakage, readout asymmetry by bit, T1 bias toward |0> data strings, packing crosstalk between replicas, calibration drift within the job, the void rule). Rank by plausibility given the data, each with the retained-data check that tests it.
3. White team: as referee, judge whether CASE-approval.md applied the preregistered rules of CASE.md faithfully, and which post-hoc statements must stay labeled post hoc.
4. Wizard: propose a mechanism that explains all of: pair A near 16, real twin e_1 + e_3 offset +-0.02 with sign varying by device, pair B slope 1.2 to 1.7 instead of 3, equal per-output visibility, readout correction not closing the gap. Derive its quantitative predictions for the retained data (outcome-law level) and state its falsifier.
5. Quantum wizard: at the circuit level (H on data, the diagonal orientation oracle, P(orientation) on qubit h, S gates, the SELECT built from X on bits of i and CX from the selector on the bits of i^j and a joint-sign diagonal, H on the selector), derive how a specific physical error (for example, amplitude damping of the data register during the SELECT, a coherent ZZ between selector and data, or readout bias) maps onto c(y) per output y and onto the selector contrast for pair B versus its twin. Identify which errors make c_C/c_R depart from 3 while keeping per-output visibility equal. Then design the cheapest decisive experiment (circuits, qubits per replica, shots, controls, preregistered readout), within about 30 s of IBM Heron time, that separates the surviving mechanisms. A design that needs no device time (a retained-data analysis or an Aer study with a named noise channel) ranks first if it suffices.

End with: the solution you recommend (analysis or experiment), its expected outcome under each surviving mechanism, and the one sentence the claim may state today.

Report: under 400 lines, each finding tied to a file:line or a retained value, each marked proved, computed, measured or hypothesis. Print it as your answer.
