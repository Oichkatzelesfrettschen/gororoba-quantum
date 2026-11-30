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
- Rule 5, reported: DD alone restores pair B (job 2); twirling then removes the remaining e_1 + e_3 offset and the
  twins' residual V(y) structure (job 3, correlation near 0 because V(y) is then flat).

## Reading

On this placement, the shared bin-dependent visibility of the complex map's twin pairs is a coherent error:
dynamical decoupling (XX) restores the twin estimator of pair B from 9.8 to 12.0 and pair A from 13.8 to 15.4, and Pauli
twirling on top removes the e_1 + e_3 offset (0.075 to 0.007) and brings pair A to 15.75. The larger part refocuses as
an idle-window phase; a smaller part behaves as a coherent gate error that twirling converts. The preregistered
premise (rule 2) held on the median replica but not on every replica, so the verdicts above are reported, not decided.
