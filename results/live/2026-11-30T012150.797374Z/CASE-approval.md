# Approval and readout of the coherent-phase test

`CASE.md` beside this file keeps the bytes the owner approved.

## Approval

The owner approved on 2026-11-30 (question tool, 01:37 UTC): "Approve and submit". Three jobs through
`scripts/approved_run.sh` on ibm_kingston, each exit 0, on one placement (8 identical replicas):

| Job | Options | Binding dry run | Run | Job id | Billed |
|---|---|---|---|---|---|
| 1 | none | 2026-11-30T013733.166221Z | 2026-11-30T013833.990255Z | dc6d7ithdvas73bs9r0g | 11 s |
| 2 | `--dd XX` | 2026-11-30T013922.181606Z | 2026-11-30T014017.250890Z | dc6d8einj2vs73dml9mg | 11 s |
| 3 | `--dd XX --twirl` | 2026-11-30T014116.791576Z | 2026-11-30T014308.566921Z | dc6da0ds2omc738hsga0 | 12 s |

## Readout

From `collect.json` `[1].measured_statistics.summary_per_replica` and the per-replica outcome laws; no replica is void in
any job; intervals are Student t at 95 percent over the 8 replicas.

| Quantity | Job 1 (baseline) | Job 2 (DD XX) | Job 3 (DD XX + twirl) |
|---|---|---|---|
| 1 resolution, pooled visibility pair A / pair B | 0.556 / 0.265 | 0.578 / 0.355 | 0.465 / 0.258 |
| 2 twin correlation of V(y), min / median over replicas | 0.59 / 0.91 | 0.68 / 0.86 | -0.29 / 0.08 |
| pair-B N_C_hat pooled, +i / -i (ideal 12) | 9.75 / 9.79 | 12.04 / 12.00 | 12.05 / 12.11 |
| pair-B N_C_hat replica interval, +i | [-29.8, 26.0] | [11.29, 12.70] | [11.78, 12.41] |
| pair-A N_C_hat pooled (ideal 16) | 13.83 | 15.38 | 15.75 |
| c(e_1 + e_3), replica mean and interval (ideal 0) | 0.075 [-0.024, 0.175] | 0.023 [0.003, 0.042] | 0.007 [-0.002, 0.017] |
| bin-dependence index B, mean and interval | 0.064 [-1.45, 1.57] | 0.216 [0.093, 0.339] | 0.118 [0.038, 0.197] |

Against the preregistered rules:

- Rule 1: every job resolves both pairs.
- Rule 2 (premise): in job 1 the twins' V(y) correlate at a median of 0.91 but a minimum of 0.59, so not every replica
  exceeds 0.8. As written, rules 3 to 5 are reported, not decided.
- Rule 3, reported: jobs 2 and 3 bring pair B to 12.0 and 12.1 with intervals inside [11, 13], and c(e_1 + e_3) to
  0.023 (2.8 replica standard errors) and 0.007 (within 1); the B criterion cannot be judged, because B in job 1 is
  undefined on replicas whose pair-B visibility is near zero (its interval spans -1.4 to 1.6).
- Rule 4, reported: B is not the discriminating quantity here; N_C_hat and c(e_1 + e_3) move as rule 3 predicts.
- Rule 5, reported: DD alone restores pair B (job 2); DD with gate and measurement twirling then removes the remaining
  e_1 + e_3 offset (job 3). The twins' V(y) correlation falls to a median of 0.08 in job 3, while its bin-dependence
  index stays nonzero (0.118 [0.038, 0.197]); whether the structure is gone or now lies below the shot-noise floor of
  the correlation is not determined here.
- The bin-dependence index B divides nonnegative differences by the signed visibility V_out, so it is singular and
  can change sign where a replica's pair-B visibility is near zero, as in job 1; a future case defines it on |V_out|
  with a preregistered visibility floor.

## Reading

On this placement, dynamical decoupling (XX) restores the twin estimator of pair B from 9.8 to 12.0 and pair A from
13.8 to 15.4, and twirling of gates and measurements on top removes the e_1 + e_3 offset (0.075 to 0.007) and brings
pair A to 15.75, while lowering the pooled visibilities (pair A 0.578 to 0.465, pair B 0.355 to 0.258). The data are
consistent with a dominant idle-window coherent component that DD refocuses and a smaller residual that the combined
twirl removes. They do not identify that residual: the case has no twirl-only arm and no gate-only or
measurement-only twirl arm. The readout-corrected e_1 + e_3 contrast of job 2 (`measured_summary_readout_corrected`,
which inverts every classical bit's calibrated assignment channel, the y_h bit included: 0.0230 against 0.0226 raw)
argues against calibrated assignment asymmetry as its source, though a measurement effect outside that calibrated
channel remains possible. The preregistered premise (rule 2) held on the median replica but not on every
replica, so none of these readings is a verdict of the case.

Discriminating follow-up: back-to-back arms on one placement under one calibration (DD only, DD with gate twirling
only, DD with measurement twirling only, and a fresh baseline). Zero-QPU first: the per-bin baseline-to-DD and
DD-to-twirl deltas, normalized by pooled visibility, regressed on the classes U, L_M, L_A and on each bin's scheduled
idle exposure in the retained submitted programs.

## Correction: compilation and schedule of the arms (post hoc record)

`scripts/pathion_complex_map_coherent_record.py` derives every reading above from the retained files
(`results/live/pathion_complex_map_coherent_phase.json`, gate `core-pathion-complex-map-coherent-phase`), and its two
zero-QPU checks narrow the reading:

- Each arm compiled in its own dry run under its own transpiler seed (QRNG draw indices 266, 268 and 270). The baseline
  and twirled arms share every qubit's CZ partner order on all 11 PUBs. The decoupling arm differs from both on the 8
  PUBs that carry pair B and the real twins, beyond a reordering of commuting CZ gates, at 157 against 149 CZ per
  replica (pair B and e_1 + e_26) and 125 against 117 (e_1 + e_3). The baseline-to-decoupling change therefore
  coincides with a recompiled, deeper circuit for exactly the members that moved.
- The twirled programs box each circuit into layers before decoupling pads it. On the three PUBs the decoupling and
  twirled arms compile alike, they carry 4.16 times the decoupling pulses (x gates beside a delay) at 0.25 to 0.42 of
  the total delay. The twirled arm thus changes the decoupling
  schedule as well as adding twirling, and "twirling removes the e_1 + e_3 offset" in the reading above is one of two
  candidates, the other being the denser decoupling.
- Per output bin, normalized by the replicas' mean pair-B visibility, the baseline-to-decoupling change loads on the
  twins' sign classes (F test p 0.028, R^2 0.22 against 0.18 for the output bits): L_A falls by 0.40 and L_M rises
  by 0.18 of the pooled visibility. Through N_C_hat(B) = 8 + (6 v_M - 2 v_A) / v_U these class means give 10.15 and
  12.03, so the loading restates the estimator's shift from 9.75 to 12.04 rather than adding evidence. Normalized
  replica by replica, one baseline replica whose pair-B visibility reads -0.06 dominates, and the change loads on
  neither model (p 0.53).

The discriminating follow-up therefore fixes the transpiler seed across its arms (one ISA circuit for every arm).
Proposed beside it, if the runtime can build one: an arm with the twirled program's layering and decoupling but no
randomization.
