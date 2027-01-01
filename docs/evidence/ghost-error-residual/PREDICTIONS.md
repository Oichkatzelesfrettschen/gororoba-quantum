# Predictions for the residual ghost-error fits

This file is committed before any fit of `scripts/ghost_residual.py`.

## Question and inputs

[ghost_error_scale](../ghost_error_scale/README.md) fits one CZ factor c and one readout factor r to each run.
Two runs stay 3.6 and 7.1 times the resample floor from hardware. The fits below test richer models on their
retained counts.

| Role | Run | Replicas | Calibration snapshot (ibm_kingston, history/) |
| --- | --- | --- | --- |
| subject | results/live/2026-10-11T152922.787095Z | 29 | 20261011T0757410700 |
| subject | results/live/2026-10-12T055624.091217Z | 16 | 20261011T2236250700 |
| positive control | results/live/2026-10-13T020454.599853Z | 4 | 20261012T1847310700 |

The inputs of each replica are the archived ISA circuit, the hardware distribution of `collect.json` times the
shot count (rounded, and required to sum to the shots) and the execution snapshot. Every model law is exact
(`dynamic_density.probabilities` after `scheduled_idle_replay.relaxed`), so the model carries no shot noise.

## Retained results already read

These values are baselines, not predictions.

- `ghost_event_scale.py` retains no output for any run.
- `ghost_error_scale` part a: mean TV 0.0334 (152922, c 5, r 1) and 0.0467 (055624, c 4, r 0.5); floors 0.0094 and
  0.0066.
- [local_idle_padding](../local_idle_padding/controls.json), full shots, one parameter at a time: 152922 reaches
  0.0329 with a CZ factor 5 and 0.0374 with the idle scale 5; 055624 reaches 0.0342 with the idle scale 3 and 0.0571
  with a CZ factor 3; 020454 reaches 0.0188 with the idle scale 3. An event flip reaches 0.0706, 0.0609 and 0.0474.
  Every value is several floors from hardware, so the gap is open.

## Split, floor and fit

- Each replica's counts split into a fit half of floor(shots / 2) draws without replacement (multivariate
  hypergeometric) and the held-out rest. One generator seeded with value 500 of
  `docs/evidence/anu_qrng/draw-2026-12-31T021035Z.json` serves the replicas in run, member and replica order.
- Parameters maximize the multinomial log-likelihood of the fit half, because it weights each outcome by its shot
  variance and stays smooth, while TV has kinks at every crossing. Reported distances are mean TV over replicas on
  the held-out half.
- The floor of a half is the expected TV between a multinomial draw at the held-out shot count and the fitted law.
  A model reaches the floor when its held-out mean TV is at most the 95th percentile of 2000 such mean distances,
  drawn with value 501 of the same record.
- Each fit is a coordinate search on log factors with steps halving from 1.0 to 0.03, within c in [0.25, 20],
  r, e01 and e10 factors in [0.1, 10], idle scale in [0, 8] and flip probability in [0, 0.3].

## Model ladder

| Rung | Change from rung 0 | Fitted parameters |
| --- | --- | --- |
| 0 | one CZ factor c, one readout factor r | c, r |
| 1 | idle padding from the executed schedule (`ghost_event_scale.pad`) | c, r |
| 1b | rung 1 with every inserted delay scaled by kappa (an addition to the brief's ladder) | c, r, kappa |
| 2 | separate e01 and e10 factors per measured qubit, c held at rung 0 | 2 per measured qubit |
| 3 | one CZ factor per coupler, r held at rung 0 | 1 per coupler |
| 4 | X flip of probability m before each mid-circuit measurement and after each reset | c, r, m |
| 5 | the combination of the rungs that pass alone | their union |

Rungs 2 and 3 fit each connected group of physical qubits on its own. A group whose parameter count reaches the
independent outcomes (2^bits - 1 per replica, over the replicas that carry the parameter) is unidentified: it keeps
the rung 0 values and the record names it.

| Run | Groups | Independent outcomes | Measured qubits | Couplers | Unidentified in rung 3 |
| --- | --- | --- | --- | --- | --- |
| 152922 | 9 | 87 | 22 | 36 | the 5 groups with one CZ replica: 3 outcomes, 4 couplers |
| 055624 | 1 | 40 | 3 | 5 | none |
| 020454 | 1 | 12 | 2 | 4 | none |

## Controls and what counts against a model

A rung counts for a run only when its held-out mean TV is below that of rung 0 and below that of its own shuffled
control. Any other outcome counts against it.

- Rungs 2 and 3: the fitted factors move cyclically among the measured qubits or couplers of their group, at every
  nonzero shift. The control is the shift with the lowest held-out mean TV.
- Rungs 1 and 1b: each qubit's inserted idle total moves to the next played qubit and lands in one delay after its
  first instruction (the `permuted` placebo of local_idle_padding).
- Rung 4: each flip lands on the next qubit of the replica instead of the measured or reset qubit.
- Rung 5: the shuffles above, applied together.
- A rung that passes also refits with one member left out of a group and scores that member's held-out half. It
  counts against the rung when the mean over members is not below rung 0 under the same leave-out. Groups with fewer
  than three CZ members are excluded.
- The factors fitted on 055624 (couplers, idle scale, flip, and readout on qubit 93) apply to 020454 without a
  refit. A transfer that does not lower 020454's rung 0 distance counts against reading them as device properties.

## Predictions

- Rung 0: held-out mean TV is within 20 percent of 3.6, 7.1 and 1.8 floors times the floor for the three runs, with
  055624 allowed to sit higher because its exact-law fit at full shots may differ from the sampled grid point.
- 152922 improves in the order rung 3, rung 2, rung 1b, rung 1, rung 4. No rung and no combination reaches the floor.
- 055624 improves in the order rung 1b (kappa near 3), rung 3, rung 2, rung 1, rung 4. No rung reaches the floor, and
  the combination does not either.
- 020454: the combination comes within 1.5 floors.
- Rungs 2 and 3 beat their shuffled controls on 055624. On 152922, rung 2 beats its control and rung 3 does not
  clearly beat it.
- The idle scale transfers from 055624 to 020454; the coupler factors do not.
