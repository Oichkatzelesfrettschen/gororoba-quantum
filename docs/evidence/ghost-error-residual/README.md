# Residual ghost error under richer models

Neither subject run reaches its floor. The lowest held-out mean TV is 0.0242 on 2026-10-11T152922
(rung 5, p95 0.0113) and 0.0245 on 2026-10-12T055624 (rung 5,
p95 0.0086). On the positive control 2026-10-13T020454, rungs 1b, 3 and 5 sit at or below p95.
The terms tested on the subjects are the idle padding and its scale, per-qubit readout factors, per-coupler CZ factors,
the mid-circuit flip and their combination.

With one member left out, every rung that passes on the fit half stays below rung 0 but one: the mid-circuit flip of
2026-10-11T152922 makes unseen members worse (0.0351 against 0.0346). The combination lowers the distance of an unseen
member from 0.0346 to 0.0258 there and from 0.0452 to 0.0262 on 2026-10-12T055624, so its gain is no fit to shot noise.
It is still two to four times the floor: a term is missing. On 055624 one fixed phase on
one qubit takes most of the rest (0.0099), and a test of it on 152922 fails: [coherent-phase.md](coherent-phase.md).

The fit half alone selects the passing rungs, the composition of rung 5 and the shift of each shuffled control. The held-out
half takes no part in those choices, and "held below rung 0 and control" is a reported outcome that selects nothing. Both
halves share one law, so the split bounds shot noise alone; the members left out test the transfer between members.

Method, inputs, seeds and controls are in [PREDICTIONS.md](PREDICTIONS.md), committed before any fit and unchanged.
[result.json](result.json) (sha256 3e85bab5e85bf96aaecf5162020c79bf55b7e1920fb3d4ff4d9a6f4bf0121dac) comes from
`scripts/ghost_residual.py`.

## Results

### 2026-10-11T152922.787095Z

87 independent outcomes.

| Rung | Change | Parameters | Fit TV | Control fit TV | Passes on fit | Held TV | Floor | p95 | Control held TV | Held below rung 0 and control |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | one CZ factor c, one readout factor r | 2 | 0.0325 | none | baseline | 0.0338 | 0.0097 | 0.0113 | none | baseline |
| 1 | executed-schedule idle padding | 2 | 0.0313 | 0.0422 | yes | 0.0321 | 0.0096 | 0.0112 | 0.0433 | yes |
| 1b | padding scaled by kappa | 3 | 0.0310 | 0.0494 | yes | 0.0316 | 0.0096 | 0.0112 | 0.0515 | yes |
| 2 | e01 and e10 per measured qubit | 43 | 0.0241 | 0.0406 | yes | 0.0275 | 0.0097 | 0.0112 | 0.0431 | yes |
| 3 | CZ factor per coupler | 18 | 0.0288 | 0.0420 | yes | 0.0297 | 0.0097 | 0.0112 | 0.0451 | yes |
| 4 | mid-circuit flip m | 3 | 0.0322 | 0.0327 | yes | 0.0334 | 0.0098 | 0.0114 | 0.0342 | yes |
| 5 (1b+2+3+4) | combination | 42 | 0.0231 | 0.0519 | yes | 0.0242 | 0.0098 | 0.0113 | 0.0543 | yes |

### 2026-10-12T055624.091217Z

40 independent outcomes.

| Rung | Change | Parameters | Fit TV | Control fit TV | Passes on fit | Held TV | Floor | p95 | Control held TV | Held below rung 0 and control |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | one CZ factor c, one readout factor r | 2 | 0.0464 | none | baseline | 0.0434 | 0.0071 | 0.0087 | none | baseline |
| 1 | executed-schedule idle padding | 2 | 0.0375 | 0.0523 | yes | 0.0344 | 0.0070 | 0.0086 | 0.0499 | yes |
| 1b | padding scaled by kappa | 3 | 0.0310 | 0.0637 | yes | 0.0281 | 0.0070 | 0.0086 | 0.0625 | yes |
| 2 | e01 and e10 per measured qubit | 7 | 0.0378 | 0.0514 | yes | 0.0361 | 0.0072 | 0.0088 | 0.0486 | yes |
| 3 | CZ factor per coupler | 6 | 0.0395 | 0.0475 | yes | 0.0370 | 0.0070 | 0.0087 | 0.0451 | yes |
| 4 | mid-circuit flip m | 3 | 0.0448 | 0.0449 | yes | 0.0419 | 0.0071 | 0.0086 | 0.0417 | no |
| 5 (1b+2+3+4) | combination | 13 | 0.0233 | 0.0657 | yes | 0.0245 | 0.0070 | 0.0086 | 0.0649 | yes |

On this run rung 4 passes on the fit half (0.044826 against control 0.044919, rung 0
0.046402) and not on the held-out half, so rung 5 includes the flip.

### 2026-10-13T020454.599853Z

12 independent outcomes.

| Rung | Change | Parameters | Fit TV | Control fit TV | Passes on fit | Held TV | Floor | p95 | Control held TV | Held below rung 0 and control |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | one CZ factor c, one readout factor r | 2 | 0.0250 | none | baseline | 0.0222 | 0.0081 | 0.0114 | none | baseline |
| 1 | executed-schedule idle padding | 2 | 0.0152 | 0.0786 | yes | 0.0122 | 0.0080 | 0.0113 | 0.0739 | yes |
| 1b | padding scaled by kappa | 3 | 0.0102 | 0.1256 | yes | 0.0068 | 0.0080 | 0.0113 | 0.1209 | yes |
| 2 | e01 and e10 per measured qubit | 4 | 0.0226 | 0.0271 | yes | 0.0175 | 0.0081 | 0.0113 | 0.0217 | yes |
| 3 | CZ factor per coupler | 5 | 0.0123 | 0.0636 | yes | 0.0103 | 0.0080 | 0.0114 | 0.0630 | yes |
| 4 | mid-circuit flip m | 3 | 0.0250 | 0.0250 | no | 0.0222 | 0.0081 | 0.0114 | 0.0222 | no |
| 5 (1b+2+3) | combination | 8 | 0.0096 | 0.1145 | yes | 0.0066 | 0.0080 | 0.0114 | 0.1098 | yes |

## Members left out

Each eligible member is scored on its held-out half under a refit without it. Groups with fewer than three members that
apply a CZ take no part. Rungs 2 and 3 keep the c and r of the full fit on both sides; the other rungs refit them, so the
baselines differ.

| Rung | 152922, 16 members: baseline, rung | 055624, 16 members: baseline, rung | 020454, 4 members: baseline, rung |
|---|---|---|---|
| 1 | 0.0346, 0.0318 | 0.0452, 0.0364 | 0.0229, 0.0128 |
| 1b | 0.0346, 0.0315 | 0.0452, 0.0284 | 0.0229, 0.0062 |
| 2 | 0.0333, 0.0286 | 0.0434, 0.0370 | 0.0222, 0.0192 |
| 3 | 0.0333, 0.0314 | 0.0434, 0.0387 | 0.0222, 0.0101 |
| 4 | 0.0346, 0.0351 | 0.0452, 0.0438 | not a passing rung |
| 5 | 0.0346, 0.0258 | 0.0452, 0.0262 | 0.0229, 0.0065 |

In the combination, 13 of 16 members of 152922 and 14 of 16 of 055624 improve. The largest loss is member folded_qpe_s3 of
152922 on qubits 138 to 153 (0.0195 to 0.0508): the readout factors that its four neighbors share do not fit it. On
055624 the two members without feed-forward, s1 and s3, keep 0.1307 and 0.1175 where the next worst keeps 0.0315. The
combination of 020454 reaches its floor on members left out (0.0065).

## Parameters

The parameter column counts the fitted parameters that enter a law. A factor on a calibrated rate of 0 is left out
(e10 of qubit 93 on 020454), as is c or r where no replica uses it. c and r count where a rung holds them at their
rung 0 values and a replica uses them. Rung 1 holds kappa at 1, which is not counted.

Fitted parameters at a bound of their box (`at_bounds` in result.json):

- 152922: 0: 0 of 2, 1: 0 of 2, 1b: 0 of 3, 2: 21 of 43, 3: 5 of 18, 4: 0 of 3, 5: 18 of 42.
- 055624: 0: 1 of 2, 1: 1 of 2, 1b: 0 of 3, 2: 4 of 7, 3: 2 of 6, 4: 1 of 3, 5: 4 of 13.
- 020454: 0: 1 of 2, 1: 1 of 2, 1b: 0 of 3, 2: 2 of 4, 3: 1 of 5, 4: 2 of 3, 5: 2 of 8.

A coupler factor on the thermal-relaxation floor gives the same channel as factor 0, so its value is an upper bound
and not a measurement (`cz_upper_bounds` in result.json).

- 152922: rung 3: (0, 1) 0.250, (1, 2) 0.366, (105, 106) 0.316, (152, 153) 0.326, (2, 3) 0.250; rung 5: (105, 106) 0.316, (2, 3) 0.250, (92, 93) 0.262.
- 055624: rung 3: (73, 79) 0.250, (79, 93) 0.419; rung 5: (73, 79) 0.250, (92, 93) 0.279.
- 020454: rung 3: (73, 79) 0.358, (93, 94) 0.505.

## Unidentified groups

The five groups of 152922 with one CZ replica (groups 4 to 8) have no local factor in rung 3 and rung 5. In rung 3
they carry the rung 0 values of c and r. In rung 5 they carry rung 5's global c, r, kappa and m with padding.

## Controls

Rungs 2 and 3 move the fitted effective rates (factor times calibrated error) cyclically among the elements of a group
with the group's rate sum kept; an element of calibrated rate 0 stays out of the cycle. The moved-idle and moved-flip
placebos of rungs 1, 1b and 4, and so of rung 5, separate less (`control.limit` in result.json):

- Rungs 1 and 1b: the moved idle changes the qubit that idles and the time it idles at once, since it lands in one
  delay after the first instruction. No unshifted front placebo separates timing from qubit identity.
- Rung 4: the moved flip changes the channel as well as its place. A flip moved onto a qubit with no later instruction
  does nothing, and the flips around a measurement and its reset become two flips on an unreset neighbor.

## Transfer from 055624 to 020454

Rung 0 of 020454 has held TV 0.0222.

| Term from 055624 | Term alone, no refit | Whole (c, r, term), no refit | Term held, c and r refit on 020454's fit half |
|---|---|---|---|
| coupler factors | 0.1115 (does not lower) |  |  |
| readout on the shared qubit | 0.0230 (does not lower) |  |  |
| idle scale kappa | 0.0769 (does not lower) | 0.0177 (lowers) | 0.0068 (lowers) |
| mid-circuit flip m | 0.0267 (does not lower) | 0.0446 (does not lower) | 0.0237 (does not lower) |

The "term alone" column substitutes the source's term into 020454's rung 0 fit. That fit's c and r were fitted without
the term, so for kappa c already absorbs idle error and the substitution counts it twice. The column measures the term
placed on top of this run's own unpadded fit.

## Predictions and outcomes

020454 has 12 independent outcomes against 8 parameters in
rung 5.

| Prediction | Outcome | Limit |
|---|---|---|
| Rung 0 within 20 percent of 3.6, 7.1, 1.8 floors | 3.50, 6.12, 2.75: holds for the subjects, fails for the control | one split |
| 152922 order 3, 2, 1b, 1, 4; nothing reaches the floor | order 2, 3, 1b, 1, 4: order fails (2 and 3 swap); no rung under p95: holds | rung 4 fails on members left out |
| 055624 order 1b, 3, 2, 1, 4 with kappa near 3; nothing reaches the floor | order 1b, 1, 2, 3, 4, kappa 1.94: order fails (1b first and 4 last hold), kappa near 3 fails; no rung under p95: holds | one run |
| 020454 combination within 1.5 floors | 0.0066, 0.83 floors: holds | 8 parameters on 12 outcomes |
| Rungs 2 and 3 beat controls on 055624; on 152922 rung 2 does, rung 3 not clearly | 055624 both beat; 152922 rung 2 0.0275 against 0.0431, rung 3 0.0297 against 0.0451: the rung 3 part fails | rung 3 gains 0.002 on members left out |
| Idle scale transfers from 055624 to 020454, coupler factors do not | kappa alone 0.0769: fails for kappa; couplers 0.1115: holds for couplers. Read as the whole (c, r, kappa) of 055624 without a refit, 0.0177: holds for kappa | 12 outcomes; one source and one target |

## Deviations from the predictions file

- kappa and m step linearly (units 1.0 and 0.08 times the step), not in log factor.
- A branch sum within 1e-6 of 1 is rescaled: one channel conversion gave 1 - 2.9e-8 against a 1e-9 test.
- The combination fits the global parameters first, then the per-element factors.
- The run stops once after four rungs of 152922 on that branch sum and resumes with those rungs kept.
- Selection reads the fit half, where PREDICTIONS.md states the rule on the held-out mean TV.
- The shuffled controls of rungs 2 and 3 move effective rates, where PREDICTIONS.md moves the fitted factors.
- Rung 5 tests identification on the readout and coupler factors of a group together, so groups 4 to 8 of 152922 lose
  the readout factors that rung 2 fits alone. Their held TV is 0.0422, 0.0093, 0.0110, 0.0130, 0.0087 in rung 2 and
  0.0419, 0.0115, 0.0097, 0.0127, 0.0123 in rung 5.
- Rungs 1 and 1b both pass, and rung 5 keeps the one with the lower fit-half TV, where PREDICTIONS.md takes the union.
- Rung 5's shuffled control runs the diagonal shifts (every group by the same shift, wrapping in smaller groups) with
  one placebo shift, not the product of shifts.
- PREDICTIONS.md gives 22 measured qubits for 152922; the inputs hold 21.
- The parameters of rungs 0 to 4 and of rung 5 on 152922 and 020454 were fitted on aarch64. Their scores, rung 5 of
  055624 and the transfer refits are computed on x86_64.
- The refits without a member hold c and r at the full fit for rungs with per-element factors alone, which
  PREDICTIONS.md does not state. Each runs in one process; 93 of their scores equal those of an earlier run of the same
  refits in lockstep.

## Replay

```sh
"$PYTHON" scripts/ghost_residual.py --check docs/evidence/ghost-error-residual/result.json
"$PYTHON" scripts/ghost_residual.py --self-test
```

`--check` recomputes every retained field but the platform at the retained parameters, with floats within 1e-9 (gate
core-786); it repeats no refit. `tests/test_ghost_residual.py` runs the whole procedure on counts drawn from a stand-in law
with known rates: the combination reaches its floor there, on shots held out and on members left out, and twelve
corruptions of that record are rejected.
