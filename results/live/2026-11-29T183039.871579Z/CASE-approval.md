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
average the non-void replicas; standard errors are binomial over the pooled shots; replica intervals are Student t at
95 percent over per-replica N_C_hat.

| Rule | ibm_fez (7 replicas) | ibm_kingston (10) | ibm_marrakesh (8; replica 4 void) |
|---|---|---|---|
| 6 void (pair-A visibility at or below 0) | none | none | replica 4 |
| 1 resolution (c_C + c_R over 4 SE) | A 0.398 (198 SE), B 0.147 (71 SE): resolved | A 0.542, B 0.221: resolved | A 0.411, B 0.161: resolved |
| 2 pair A: N_C_hat in [14, 16.5] | 15.21 (replicas 14.51 to 16.21): pass | 15.39 (replica interval 7.99 to 19.14; one replica reads -7.29): pass | 16.76 (15.69 to 18.30): **fail** |
| 2 pair A: c_R (e_1 + e_3) within 3 SE of 0 | 0.0196 (13 SE): **fail** | 0.0205 (17 SE): **fail** | -0.0196 (13 SE): **fail** |
| 3 pair B: N_C_hat in [10, 14], +i and -i | 9.08 and 8.91: **fail** | 9.96 and 9.83: **fail** | 11.40 and 11.37: pass |
| 3 pair B: the two complex signs agree | difference 0.17, inside the replica intervals: pass | 0.13: pass | 0.03: pass |
| 4 visibility c_C + c_R (model 0.52 to 0.74) | A 0.398, B 0.147 | A 0.542, B 0.221 | A 0.411, B 0.161 |
| 5 output signs, mean of 32 | e_1 + i e_3 32.0, e_1 + e_3 32.0, e_1 +- i e_26 26.9 and 27.1, e_1 + e_26 26.6 | 29.4, 29.9, 23.2, 23.5, 23.4 | 27.6, 24.6, 27.1, 26.5, 27.0 |

## Reading

- The six-qubit map at 117 to 155 routed CZ resolves every twin pair on all three devices, with visibilities 0.15 to
  0.54, above the 0.09 to 0.12 of the retained real map at 155 to 167 CZ.
- The complex strata are ordered on every device: pair A reads 15.2 to 16.8 and pair B 8.9 to 11.4, against 16 and 12.
  The two signs of e_1 +- i e_26 agree to 0.17 or better, so the S and S-dagger forms carry no sign-dependent error.
- The twin-pair estimator is not visibility-free at the precision the rules ask. The real twin e_1 + e_3, whose ideal
  contrast is 0, reads +0.020, +0.021 and -0.020 (13 to 17 standard errors), so the selector contrast carries an
  additive offset of that size; and pair B reads 1 to 3 below 12 on ibm_fez and ibm_kingston, which an offset of 0.02
  alone does not explain (it moves fez to 9.5). The rules record these as failures; the complex reading holds as an
  ordering, not as the integer nullities.
