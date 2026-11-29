# Approval and readout of the complex kernel map case

`CASE.md` beside this file keeps the bytes the owner approved.

## Approval

The owner approved on 2026-11-29 (question tool, 18:42 UTC): "Approve and submit". Three jobs through
`scripts/approved_run.sh`, each exit 0:

| Device | Run | Job | Billed | Estimate |
|---|---|---|---|---|
| ibm_fez | 2026-11-29T184307.452373Z | dc674ols2omc738hk8u0 | 17 s | 14.2 s |
| ibm_kingston | 2026-11-29T184443.771480Z | dc675kmq4uuc73ab5vc0 | 19 s | 15.5 s |
| ibm_marrakesh | 2026-11-29T184621.210235Z | dc6768uq4uuc73ab6020 | 22 s | 15.4 s |

## Readout against the preregistered rules

From `collect.json` `[1].measured_statistics.summary_per_replica`, 32,768 shots per circuit and replica; pooled values
average the non-void replicas; standard errors are binomial over the pooled shots, as rule 2 states (they understate the
replica-to-replica spread of c_R); replica intervals are exact two-sided 95 percent Student t over per-replica values.

| Rule | ibm_fez (7 replicas) | ibm_kingston (10) | ibm_marrakesh (8; replica 4 void) |
|---|---|---|---|
| 6 void (pair-A visibility at or below 0) | none | none | replica 4 |
| 1 resolution (c_C + c_R over 4 SE) | A 0.398 (198 SE), B 0.147 (71 SE): resolved | A 0.542, B 0.221: resolved | A 0.411, B 0.161: resolved |
| 2 pair A: N_C_hat in [14, 16.5] | 15.21 (Student t 14.49 to 16.22): pass | 15.39 (8.31 to 18.82; replica 4 reads -7.29): pass | 16.76 (15.66 to 18.32): **fail** |
| 2 pair A: c_R (e_1 + e_3) within 3 SE of 0 | 0.0196 (13 SE): **fail** | 0.0205 (17 SE): **fail** | -0.0196 (13 SE): **fail** |
| 3 pair B: N_C_hat in [10, 14], +i and -i | 9.08 and 8.91: **fail** | 9.96 and 9.83: **fail** | 11.40 and 11.37: pass |
| 3 pair B: the two complex signs agree | difference 0.17, inside the replica intervals: pass | 0.13: pass | 0.03: pass |
| 4 visibility c_C + c_R, pooled (model 0.52 to 0.74) | A 0.398; B +i 0.147, -i 0.143 | A 0.542; B 0.221, 0.217 | A 0.411; B 0.161, 0.160 |
| 4 visibility per replica, pair A | 0.32 0.59 0.42 0.24 0.45 0.36 0.40 | 0.68 0.61 0.56 0.65 0.12 0.56 0.41 0.62 0.56 0.65 | 0.49 0.44 0.40 0.61 (-0.45 void) 0.37 0.12 0.46 |
| 4 visibility per replica, pair B +i | 0.10 0.09 0.18 0.04 0.25 0.17 0.20 | 0.44 **-0.06** 0.26 **-0.32** 0.21 0.29 0.24 0.37 0.34 0.46 | 0.14 0.22 0.17 0.27 (0.09 void) 0.17 -0.01 0.18 |
| 5 output signs, mean of 32 | e_1 + i e_3 32.0, e_1 + e_3 32.0, e_1 +- i e_26 26.9 and 27.1, e_1 + e_26 26.6 | 29.4, 29.9, 23.2, 23.5, 23.4 | 27.6, 24.6, 27.1, 26.5, 27.0 |

## Correction to the case

`CASE.md` (approved bytes, kept) states that a complex operand and its real twin share one compiled CZ skeleton. The
records show otherwise for pair A on ibm_fez: e_1 + i e_3 routes to 136 CZ and e_1 + e_3 to 117. The other pairs match in
count (pair A 130 and 130, pair B 149 and 149 on fez, 155 and 155 on kingston and marrakesh), which does not by itself make
the ordered skeletons or the visibilities equal. The twin estimator N_C_hat = 16 c_C / (c_C + c_R) is unbiased only when
c_C = V N_C / 16 and c_R = V N_R / 16 with one V and no offset. With a shared offset delta it reads
N_C + 2 delta (8 - N_C) / (V + 2 delta), and with twin visibilities V_C and V_R it reads 16 N_C / (N_C + (V_R / V_C) N_R):
pair A (N_R = 0) is insensitive to the visibility ratio and moves only with the offset, and pair B (N_C = 12) reads low
when V_C < V_R or delta > 0.

## Discriminating checks (post hoc, from the retained per-replica values)

- Slope: regressing the per-replica complex contrast of pair B on its real twin's gives, for +i, 1.24 [-0.80, 3.28]
  (ibm_fez), 1.27 [0.19, 2.35] (ibm_kingston) and 1.73 [0.73, 2.74] (ibm_marrakesh, void replica excluded), Student t
  95 percent; -i reads 1.42, 1.25 and 1.70. A shared visibility with a fixed offset predicts 3; ibm_kingston and
  ibm_marrakesh exclude it. On ibm_kingston without replicas 1 and 3 (the pair-B inversions) the slope reads -1.02
  [-3.22, 1.19] and N_C_hat 9.99 pooled, so those two replicas carry the slope there.
- Output visibility: the per-output visibility (`ckmap_*_visibility`, the signed mean of the 32 output contrasts) of
  e_1 +- i e_26 equals that of e_1 + e_26 within 0.01 on every device (differences 0.002, 0.003 and 0.003 for +i, each
  interval containing 0 or within 0.01 of it); pair B's complex circuits do not lose output contrast against their twin.
- Offset: c_C - 3 c_R, zero under a shared visibility, reads -0.107 [-0.168, -0.046] on ibm_fez and -0.113
  [-0.256, 0.029] and -0.024 [-0.067, 0.019] on ibm_kingston and ibm_marrakesh.

Together these place pair B's deficit in the selector contrast as an offset-like term that varies across placements, not
in a visibility loss of the complex circuits: equal output visibility, a slope below 3, and a negative offset on ibm_fez.

## Reading

- Every twin pair resolves when pooled, with visibilities 0.14 to 0.54, above the 0.09 to 0.12 of the retained real map
  at 155 to 167 CZ.
- The complex strata order on every device by paired replica intervals (post hoc): N_A - N_B(+i) reads 6.8 [4.8, 8.8] on ibm_fez,
  4.0 [0.5, 7.4] on ibm_kingston and 6.2 [3.9, 8.6] on ibm_marrakesh (-i: 7.2, 4.0, 6.3, all intervals above 0).
- The two signs of e_1 +- i e_26 agree to 0.17 or better: no sign-dependent difference is resolved at this precision.
- The preregistered integer bands fail where the table shows: the real twin e_1 + e_3 carries an offset of about 0.02
  (13 to 17 pooled standard errors), and pair B reads 1 to 3 below 12 on ibm_fez and ibm_kingston. The post-hoc checks
  put the pair-B deficit in an offset-like term of the selector contrast that varies across placements, which the twin
  estimator does not remove; the output visibility of the complex circuits matches their twin's.
