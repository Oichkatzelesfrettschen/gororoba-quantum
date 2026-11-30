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
| 5 output signs, mean of 32 | e_1 + i e_3 32.0, e_1 + e_3 32.0, e_1 +- i e_26 26.9 and 27.1, e_1 + e_26 26.6 | 29.4, 29.9, 23.2, 23.5, 23.4 | void replica excluded: 31.6, 28.0, 27.9, 27.0, 27.9 |

## Correction to the case

`CASE.md` (approved bytes, kept) states that a complex operand and its real twin share one compiled CZ skeleton. The
records show otherwise for pair A on ibm_fez: e_1 + i e_3 routes to 136 CZ and e_1 + e_3 to 117. The other pairs match in
count (pair A 130 and 130, pair B 149 and 149 on fez, 155 and 155 on kingston and marrakesh), which does not by itself make
the ordered skeletons or the visibilities equal. The twin estimator N_C_hat = 16 c_C / (c_C + c_R) is unbiased only when
c_C = V N_C / 16 and c_R = V N_R / 16 with one V and no offset. With a shared offset delta it reads
N_C + 2 delta (8 - N_C) / (V + 2 delta), and with twin visibilities V_C and V_R it reads 16 N_C / (N_C + (V_R / V_C) N_R):
pair A (N_R = 0) is insensitive to the visibility ratio and moves only with the offset, and pair B (N_C = 12) reads low
when V_C < V_R or delta > 0.

## Mechanism: one bin-dependent visibility shared by the twins (post hoc)

The 32 outputs of each twin pair split into three sets (h the highest bit of i XOR j): U, the 16 outputs with y_h = 1,
where both twins have ideal output contrast +1; L_A, the N_R outputs with y_h = 0 on real-aligned pairs (+1 real, -1
complex); and L_M, the 16 - N_R outputs with y_h = 0 on real-misaligned pairs (-1 real, +1 complex). Pair B has
|U|, |L_M|, |L_A| = 16, 12, 4. If both twins share one per-output visibility V(y) with class means v_U, v_M, v_A
(v_0 the mean on y_h = 0), then the per-output visibilities of the twins are equal identically, c_C + c_R = v_U, and

    N_C_hat (pair B) = 8 + (6 v_M - 2 v_A) / v_U,   N_C_hat (pair A) = 8 (1 + v_0 / v_U),   c(e_1 + e_3) = (v_U - v_0) / 2.

The same V(y) reads as a 9:1 different shift on the two twins of pair B, so "a complex deficit" and "a real-twin excess"
are two readings of one mechanism; the earlier sections of this file that place the deficit in an offset-like term
of the complex circuits are superseded by this one.

Checks on the retained per-replica outcome laws (`docs/archive/reviews/pathion-complex-kernel-map/deep-dive/`):

- Shared V(y): per replica, the per-output visibilities of e_1 + i e_26 and e_1 + e_26 correlate at 0.77 to 0.99 on
  ibm_fez and 0.87 to 0.99 on ibm_kingston; on ibm_marrakesh the non-void replicas span 0.35 to 0.97, with three below
  0.77 (0.50, 0.35 on a replica whose pair-B visibility is near zero, and 0.68). Per output they differ by an rms of
  0.03 to 0.05 (0.08 on one marrakesh replica), and their class means v_U, v_M, v_A agree within about 0.02 on every
  device.
- Prediction: the class means solved from the retained summaries give N_C_hat for pair B of 9.34, 10.26 and 11.52 on
  ibm_fez, ibm_kingston and ibm_marrakesh against the measured 9.08, 9.96 and 11.40, and give c(e_1 + e_3) the sign
  measured on each device (v_U > v_0 on fez and kingston, v_U < v_0 on marrakesh).
- Bin dependence varies by placement: ibm_fez replica 1 reads v_M 0.03 against v_A 0.29; ibm_kingston replica 4 reads
  +0.20 on U against -0.23 on L_M, half the register inverted.
- The Aer replay under the calibration at execution (`replayed_statistics`) gives the twins a uniform visibility
  (contrast over visibility x N/16 at 1.03 to 1.08, pair-B ratio 2.89 to 2.94), so the modeled incoherent noise does not
  produce V(y).
- A logical model of the six-qubit circuits finds that a single selector-data ZZ phase lowers the visibility
  uniformly, while a correlated coherent phase from the selector onto all four SELECT targets of pair B gives the twins
  one V(y) with v_M < v_A and N_C_hat 10.1 at 0.6 rad; it leaves pair A exact, so the e_1 + e_3 offset needs a second,
  y_h-dependent component.

The runs used no dynamical decoupling and no twirling (`dd` null, `twirl` false in record.json), and on ibm_marrakesh
the packed-against-isolated reference flags a packing degradation (difference -0.0275, z = -8.4, collect.json
`packing_interpretation`), which this file did not report before.

## Reading

- Every twin pair resolves when pooled, with visibilities 0.14 to 0.54, above the 0.09 to 0.12 of the retained real map
  at 155 to 167 CZ.
- The complex strata order on every device by paired replica intervals (post hoc): N_A - N_B(+i) reads 6.8 [4.8, 8.8] on ibm_fez,
  4.0 [0.5, 7.4] on ibm_kingston and 6.2 [3.9, 8.6] on ibm_marrakesh (-i: 7.2, 4.0, 6.3, all intervals above 0).
- The two signs of e_1 +- i e_26 agree to 0.17 or better: no sign-dependent difference is resolved at this precision.
- The preregistered integer bands fail where the table shows: the real twin e_1 + e_3 reads 0.02 off zero, and pair B
  reads 1 to 3 below 12 on ibm_fez and ibm_kingston. Both follow from one bin-dependent visibility V(y) that each twin
  pair shares, which the twin estimator 16 c_C / (c_C + c_R) does not remove (the mechanism section above). The candidate
  physics is a coherent phase error with no dynamical decoupling; the Aer model with incoherent noise does not produce
  it, and its test is a paired run with and without dynamical decoupling and twirling.
