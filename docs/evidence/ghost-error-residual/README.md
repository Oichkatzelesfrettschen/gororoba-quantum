# Residual ghost error under richer models

Neither subject run reaches its floor. The combination leaves a held-out mean TV of 0.0243 on 2026-10-11T152922 (p95 0.0113)
and 0.0237 on 2026-10-12T055624 (p95 0.0085). On the positive control 2026-10-13T020454 rungs 1b and 5 sit below p95. The
terms tested on the subjects are the idle padding and its scale, per-qubit readout factors, per-coupler CZ factors, the
mid-circuit flip and their combination.

The distance left is the model's and not the search's: a joint climb from six starts per run ends at the same distances
("The maximum" below). With one member left out, the combination lowers the distance of an unseen member from 0.0333 to
0.0258 on 152922 and from 0.0458 to 0.0248 on 055624, so its gain carries over to circuits the refit did not read. It is
still two to four times the floor: a term is missing. On 055624 one fixed phase on one qubit takes more than half of the
rest (0.0101), and a test of it on 152922 fails: [coherent-phase.md](coherent-phase.md).

The fit half alone selects the passing rungs, the composition of rung 5 and the shift of each shuffled control. The held-out
half takes no part in those choices, and "held below rung 0 and control" is a reported outcome that selects nothing. Both
halves share one law, so the split bounds shot noise alone; the members left out test the transfer between members.

Method, inputs and controls are in [PREDICTIONS.md](PREDICTIONS.md), committed before any fit and unchanged. Its two seeds,
and the split seed of a second run, each went to another study that reached main first. Every number here
comes from a third split of the same shots, with the seeds and forecasts of
[PREDICTIONS-third-split.md](PREDICTIONS-third-split.md); "Three splits" below compares them.
[result.json](result.json) (sha256 3e9da1f37e3c2370e4bfa2cc8b42899e78c941a475c45b275bf5217e9340a75b) comes from
`scripts/ghost_residual.py`.

## Results

### 2026-10-11T152922.787095Z

87 independent outcomes.

| Rung | Change | Parameters | Fit TV | Control fit TV | Passes on fit | Held TV | Floor | p95 | Control held TV | Held below rung 0 and control |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | one CZ factor c, one readout factor r | 2 | 0.0347 | none | baseline | 0.0329 | 0.0097 | 0.0112 | none | baseline |
| 1 | executed-schedule idle padding | 2 | 0.0334 | 0.0447 | yes | 0.0310 | 0.0097 | 0.0112 | 0.0430 | yes |
| 1b | padding scaled by kappa | 3 | 0.0329 | 0.0518 | yes | 0.0310 | 0.0096 | 0.0112 | 0.0507 | yes |
| 2 | e01 and e10 per measured qubit | 43 | 0.0256 | 0.0614 | yes | 0.0283 | 0.0098 | 0.0113 | 0.0601 | yes |
| 3 | CZ factor per coupler | 18 | 0.0311 | 0.0475 | yes | 0.0293 | 0.0097 | 0.0112 | 0.0466 | yes |
| 4 | mid-circuit flip m | 3 | 0.0341 | 0.0344 | yes | 0.0329 | 0.0098 | 0.0113 | 0.0331 | no |
| 5 (1b+2+3+4) | combination | 42 | 0.0247 | 0.0703 | yes | 0.0243 | 0.0098 | 0.0113 | 0.0693 | yes |

### 2026-10-12T055624.091217Z

40 independent outcomes.

| Rung | Change | Parameters | Fit TV | Control fit TV | Passes on fit | Held TV | Floor | p95 | Control held TV | Held below rung 0 and control |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | one CZ factor c, one readout factor r | 2 | 0.0459 | none | baseline | 0.0451 | 0.0070 | 0.0086 | none | baseline |
| 1 | executed-schedule idle padding | 2 | 0.0371 | 0.0513 | yes | 0.0368 | 0.0070 | 0.0085 | 0.0509 | yes |
| 1b | padding scaled by kappa | 3 | 0.0312 | 0.0621 | yes | 0.0301 | 0.0070 | 0.0086 | 0.0614 | yes |
| 2 | e01 and e10 per measured qubit | 7 | 0.0370 | 0.0510 | yes | 0.0348 | 0.0071 | 0.0088 | 0.0501 | yes |
| 3 | CZ factor per coupler | 6 | 0.0389 | 0.0461 | yes | 0.0389 | 0.0070 | 0.0086 | 0.0472 | yes |
| 4 | mid-circuit flip m | 3 | 0.0442 | 0.0442 | no | 0.0442 | 0.0070 | 0.0086 | 0.0441 | no |
| 5 (1b+2+3) | combination | 12 | 0.0233 | 0.0689 | yes | 0.0237 | 0.0070 | 0.0085 | 0.0660 | yes |

### 2026-10-13T020454.599853Z

12 independent outcomes.

| Rung | Change | Parameters | Fit TV | Control fit TV | Passes on fit | Held TV | Floor | p95 | Control held TV | Held below rung 0 and control |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | one CZ factor c, one readout factor r | 2 | 0.0236 | none | baseline | 0.0230 | 0.0081 | 0.0114 | none | baseline |
| 1 | executed-schedule idle padding | 2 | 0.0131 | 0.0790 | yes | 0.0147 | 0.0081 | 0.0114 | 0.0735 | yes |
| 1b | padding scaled by kappa | 3 | 0.0055 | 0.1259 | yes | 0.0094 | 0.0080 | 0.0114 | 0.1205 | yes |
| 2 | e01 and e10 per measured qubit | 4 | 0.0209 | 0.0294 | yes | 0.0203 | 0.0081 | 0.0117 | 0.0263 | yes |
| 3 | CZ factor per coupler | 5 | 0.0100 | 0.0628 | yes | 0.0132 | 0.0080 | 0.0113 | 0.0653 | yes |
| 4 | mid-circuit flip m | 3 | 0.0236 | 0.0236 | no | 0.0230 | 0.0081 | 0.0114 | 0.0230 | no |
| 5 (1b+2+3) | combination | 8 | 0.0052 | 0.1158 | yes | 0.0092 | 0.0080 | 0.0114 | 0.1103 | yes |

## Members left out

Each eligible member is scored on its held-out half under a refit without it. Groups with fewer than three members that
apply a CZ take no part. Rungs 2 and 3 keep the c and r of the full fit on both sides; the other rungs refit them, so the
baselines differ.

| Rung | 152922, 16 members: baseline, rung | 055624, 16 members: baseline, rung | 020454, 4 members: baseline, rung |
|---|---|---|---|
| 1 | 0.0333, 0.0310 | 0.0458, 0.0373 | 0.0230, 0.0147 |
| 1b | 0.0333, 0.0311 | 0.0458, 0.0309 | 0.0230, 0.0092 |
| 2 | 0.0321, 0.0278 | 0.0451, 0.0359 | 0.0230, 0.0205 |
| 3 | 0.0321, 0.0315 | 0.0451, 0.0405 | 0.0230, 0.0132 |
| 4 | 0.0333, 0.0339 | not a passing rung | not a passing rung |
| 5 | 0.0333, 0.0258 | 0.0458, 0.0248 | 0.0230, 0.0104 |

In the combination, 14 of 16 members of 152922 and 13 of 16 of 055624 improve. The largest loss is member folded_qpe_s3 of
152922 on qubits 138 to 153 (0.0206 to 0.0528): the readout factors that its four neighbors share do not fit it. On
055624 the two members without feed-forward, s1 and s3, keep 0.1391 and 0.1147 where the next worst keeps 0.0252. The
combination of 020454 ends below its p95 on members left out (0.0104 against 0.0114).

The refits start from the full fit, which read the member, and take the three finest steps. On the second split a rerun of
rung 0 and the combination from the plain start with every step size gave the same gain on 055624 and 020454
([plain-start.md](plain-start.md)), so the start carries no gain there. It was not run for 152922 or for the other rungs.

## The maximum

The search moves one parameter at a time. `scripts/ghost_maximum.py` moves all of them at once by Fisher scoring, from the
retained fit and from five starts spread over the boxes ([maximum.json](maximum.json), sha256
34bd996502a9d1e220b4040cddded278631add51791a352e6408f3c994ac8db9).

| Run | Gain in log-likelihood over the search | Spread of the six ends | Held TV, search | Held TV, six ends | p95 |
|---|---|---|---|---|---|
| 152922 | 9.4 | 4.6 | 0.0243 | 0.0237 to 0.0242 | 0.0113 |
| 055624 | 2.7 | 0.1 | 0.0237 | 0.0238 to 0.0239 | 0.0085 |
| 020454 | 0.1 | 0.2 | 0.0092 | 0.0089 to 0.0093 | 0.0114 |

- No start finds a point of these terms and boxes that reaches the floor of a subject. Six starts are no proof of a global
  maximum.
- The counts do not fix every parameter. Among ends within 2.5 of the best, the factor of coupler (0, 1) on 152922 runs from 0.25 to
  20, that of (92, 93) on 020454 from 0.25 to 6.6, and kappa on 152922 from 0.93 to 1.59. On 055624 kappa stays within 2.34 to
  2.42, where the search stopped at 1.88. A value of the combination is therefore no calibration of its element.
- Control: on counts drawn from known rates (`tests/test_ghost_residual.py`) the search stops 6 to 20 below the likelihood of the true rates
  in seven of seven seeds tried, and the climb ends above it in all seven. The test keeps one seed.
- Predicted before the run on the third split: a gain above 5 on both subjects, and both above p95. The gain on 055624 is 2.7, so the first part
  fails; the second holds. That prediction stands in this page alone and in no earlier commit.

## Three splits

All splits divide the same counts, so their agreement bounds the noise of the division and adds no evidence on the
device. The records of the first two are `result.json` of commits c6bda4e41 and 0c55d7191. The splits replaced each other for their
seeds alone.

| Quantity | First | Second | Third | Forecast for the third |
|---|---|---|---|---|
| Passing rungs, 152922 | 1, 1b, 2, 3, 4 | the same | the same | the same, 4 open: holds |
| Passing rungs, 055624 | 1, 1b, 2, 3, 4 | the same | 1, 1b, 2, 3 | the same, 4 open: holds |
| Passing rungs, 020454 | 1, 1b, 2, 3 | the same | the same | the same: holds |
| Held TV of the combination (152922, 055624, 020454) | 0.0242, 0.0245, 0.0066 | 0.0228, 0.0263, 0.0061 | 0.0243, 0.0237, 0.0092 | 0.0235, 0.0254, 0.0064, each within 0.003: holds, narrowly for 020454 |
| Gain of the combination on members left out | 0.0088, 0.0190, 0.0164 | 0.0073, 0.0206, 0.0155 | 0.0074, 0.0209, 0.0126 | at least 0.006, 0.014, 0.012: holds, narrowly for 020454 |
| Flip on members left out, 152922 | 0.0346 to 0.0351 | 0.0320 to 0.0326 | 0.0333 to 0.0339 | no gain above 0.001: holds |
| CZ factors on members left out, 152922 | 0.0333 to 0.0314 | 0.0309 to 0.0310 | 0.0321 to 0.0315 | between 0.001 worse and 0.003 better: holds |
| Best phase of qubit 93, 055624 | -0.408 rad; held TV 0.0099 at -0.4 | -0.365 rad; 0.0120 | -0.382 rad; 0.0101 | -0.46 to -0.31 and at most 0.0135: holds |
| Phase of -0.4 rad on 152922 against the best angle | 9.5 below in log-likelihood | 24.8 below | 18.7 below | 5 or more below: holds |

The flip gains nothing for an unseen member of 152922 in any split, and it passes on 055624 in two of three by 0.0001: it is not
supported. PREDICTIONS-second-split.md gives 14:50Z as its time of writing; its commit, fa6286f06, is of 14:46:34Z.

## Parameters

The parameter column counts the fitted parameters that enter a law. A factor on a calibrated rate of 0 is left out
(e10 of qubit 93 on 020454), as is c or r where no replica uses it. c and r count where a replica uses them, in
rungs 2 and 3 too: their global stage fits c and r as rung 0 does and arrives at the same values. Rung 1 holds kappa at 1, which is not counted.

Fitted parameters at a bound of their box (`at_bounds` in result.json):

- 152922: 0: 0 of 2, 1: 0 of 2, 1b: 0 of 3, 2: 20 of 43, 3: 5 of 18, 4: 0 of 3, 5: 16 of 42.
- 055624: 0: 1 of 2, 1: 1 of 2, 1b: 0 of 3, 2: 4 of 7, 3: 2 of 6, 4: 1 of 3, 5: 3 of 12.
- 020454: 0: 1 of 2, 1: 1 of 2, 1b: 1 of 3, 2: 2 of 4, 3: 1 of 5, 4: 2 of 3, 5: 2 of 8.

A coupler factor on the thermal-relaxation floor gives the same channel as factor 0. The counts cannot tell apart any
factor from 0 to the point where depolarizing starts, which lies at or above the value listed, so the value is no
measurement and no bound (`cz_on_relaxation_floor` in result.json).

- 152922: rung 3: (0, 1) 0.250, (1, 2) 0.366, (105, 106) 0.316, (152, 153) 0.306, (2, 3) 0.250; rung 5: (105, 106) 0.316, (2, 3) 0.250, (92, 93) 0.262.
- 055624: rung 3: (73, 79) 0.250, (79, 93) 0.432; rung 5: (73, 79) 0.316, (79, 93) 0.316, (92, 93) 0.279.
- 020454: rung 3: (73, 79) 0.358, (93, 94) 0.505.

## Unidentified groups

The five groups of 152922 with one CZ replica (groups 4 to 8) have no local factor in rung 3 and rung 5. In rung 3
they carry the rung 0 values of c and r. In rung 5 they carry rung 5's global c, r, kappa and m with padding.

## Controls

Rungs 2 and 3 move the fitted effective rates (factor times calibrated error) cyclically among the elements of a group
with the group's rate sum kept; an element of calibrated rate 0 stays out of the cycle. A moved rate can ask for a
factor outside the box that bounds the fit. On the second split, with those factors cut to the box, the best shift still stays above its rung on
the fit half in all nine cases (the cut matters most on rung 2 of 152922, 0.0500 to 0.0410, against 0.0257 for the rung; [plain-start.md](plain-start.md)).
The control scores the channel that each factor gives, so a rate moved onto or off a coupler on the relaxation floor
changes the channel less than the sum of rates says. The moved-idle and moved-flip
placebos of rungs 1, 1b and 4, and so of rung 5, separate less (`control.limit` in result.json):

- Rungs 1 and 1b: the moved idle changes the qubit that idles and the time it idles at once, since it lands in one
  delay after the first instruction. No unshifted front placebo separates timing from qubit identity.
- Rung 4: the moved flip changes the channel as well as its place. A flip moved onto a qubit with no later instruction
  does nothing, and the flips around a measurement and its reset become two flips on an unreset neighbor.

## Transfer from 055624 to 020454

Rung 0 of 020454 has held TV 0.0230.

| Term from 055624 | Term alone, no refit | Whole (c, r, term), no refit | Term held, c and r refit on 020454's fit half |
|---|---|---|---|
| coupler factors | 0.1145 (does not lower) |  |  |
| readout on the shared qubit | 0.0276 (does not lower) |  |  |
| idle scale kappa | 0.0738 (does not lower) | 0.0208 (lowers) | 0.0104 (lowers) |
| mid-circuit flip m | 0.0252 (does not lower) | 0.0489 (does not lower) | 0.0256 (does not lower) |

The last entry of the flip lowered the distance in the second split (0.0229 against 0.0239) and in neither of the others.

The "term alone" column substitutes the source's term into 020454's rung 0 fit. That fit's c and r were fitted without
the term, so for kappa c already absorbs idle error and the substitution counts it twice. The column measures the term
placed on top of this run's own unpadded fit.

## Predictions and outcomes

020454 has 12 independent outcomes against 8 parameters in
rung 5.

| Prediction | Outcome | Limit |
|---|---|---|
| Rung 0 within 20 percent of 3.6, 7.1, 1.8 floors | 3.39, 6.42, 2.83: holds for the subjects, fails for the control | three splits of one run each |
| 152922 order 3, 2, 1b, 1, 4; nothing reaches the floor | order 2, 3, 1 level with 1b, 4: order fails (2 and 3 swap); no rung under p95: holds | rung 4 gains nothing on members left out |
| 055624 order 1b, 3, 2, 1, 4 with kappa near 3; nothing reaches the floor | order 1b, 2, 1, 3, 4, kappa 1.88: order fails (1b first and 4 last hold), kappa near 3 fails; no rung under p95: holds | one run; 1.88 is where the search stops in rung 1b, and in the combination the joint climb gives 2.34 to 2.42 |
| 020454 combination within 1.5 floors | 0.0092, 1.15 floors: holds | 8 parameters on 12 outcomes |
| Rungs 2 and 3 beat controls on 055624; on 152922 rung 2 does, rung 3 not clearly | 055624 both beat; 152922 rung 2 0.0283 against 0.0601, rung 3 0.0293 against 0.0466: the rung 3 part fails on the held-out shots | rung 3 gains 0.0007 or less on members left out in two of three splits |
| Idle scale transfers from 055624 to 020454, coupler factors do not | kappa alone 0.0738: fails for kappa; couplers 0.1145: holds for couplers. Read as the whole (c, r, kappa) of 055624 without a refit, 0.0208: holds for kappa | 12 outcomes; one source and one target |

## Deviations from the predictions file

- kappa and m step linearly (units 1.0 and 0.08 times the step), not in log factor.
- A branch sum within 1e-6 of 1 is rescaled: one channel conversion gave 1 - 2.9e-8 against a 1e-9 test.
- The combination fits the global parameters first, then the per-element factors.
- Selection reads the fit half, where PREDICTIONS.md states the rule on the held-out mean TV.
- The shuffled controls of rungs 2 and 3 move effective rates, where PREDICTIONS.md moves the fitted factors.
- Rung 5 tests identification on the readout and coupler factors of a group together, so groups 4 to 8 of 152922 lose
  the readout factors that rung 2 fits alone. Their held TV is 0.0441, 0.0112, 0.0157, 0.0168, 0.0162 in rung 2 and
  0.0447, 0.0127, 0.0108, 0.0140, 0.0123 in rung 5.
- Rungs 1 and 1b both pass, and rung 5 keeps the one with the lower fit-half TV, where PREDICTIONS.md takes the union.
- Rung 5's shuffled control runs the diagonal shifts (every group by the same shift, wrapping in smaller groups) with
  one placebo shift, not the product of shifts.
- PREDICTIONS.md gives 22 measured qubits for 152922; the inputs hold 21.
- PREDICTIONS.md names values 500 and 501 of the draw as seeds; this record uses 900 and 901.
- The refits without a member hold c and r at the full fit for rungs with per-element factors alone, which
  PREDICTIONS.md does not state.

## Replay

```sh
"$PYTHON" scripts/ghost_residual.py --check docs/evidence/ghost-error-residual/result.json
"$PYTHON" scripts/ghost_residual.py --self-test
"$PYTHON" scripts/ghost_maximum.py --check docs/evidence/ghost-error-residual/maximum.json
```

`--check` recomputes every retained field but the platform at the retained parameters, with floats within 1e-9 (gate
core-786). It refits c and r for the two refit entries of the transfer table and repeats no other fit, so it tests the
scores of the retained parameters and not that they are the best ones. A factor on a calibrated rate of 0 enters no law, and
a change to it inside its box passes. `tests/test_ghost_residual.py` runs the whole procedure on counts drawn from a stand-in law
with known rates: the search brings the combination within two floors there, the joint climb reaches the likelihood of the true rates, and twelve
corruptions of that record are rejected.
