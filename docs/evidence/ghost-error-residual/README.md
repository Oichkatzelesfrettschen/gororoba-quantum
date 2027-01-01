# Residual ghost error under richer models

Neither subject run reaches its floor. The lowest held-out mean TV is 0.0242 on 2026-10-11T152922
(rung 5, p95 0.0113) and 0.0230 on 2026-10-12T055624 (rung 5,
p95 0.0086). On the positive control 2026-10-13T020454, rungs 3, 5, 1b sit at or below p95.
The terms tested on the subjects are the idle padding and its scale, per-qubit readout factors, per-coupler CZ factors,
the mid-circuit flip and their combination.

Leave-one-member-out is not run, so no rung meets the full acceptance rule of [PREDICTIONS.md](PREDICTIONS.md). The
"beats" column holds the shot split and the shuffled control alone. Both halves share one law, so the split bounds
shot noise and does not test transfer between members.

Method, inputs, seeds and controls are in [PREDICTIONS.md](PREDICTIONS.md), committed before any fit and unchanged.
[result.json](result.json) (sha256 abb9f0f7efacd87f1521bd1394a50f9c50b15772dc5589e14c54f1a7b5532a72) comes from `scripts/ghost_residual.py` on aarch64.

## Held-out results

### 2026-10-11T152922.787095Z

87 independent outcomes.

| Rung | Change | Parameters | Held TV | Floor | p95 | Shuffled control | Beats rung 0 and control | Leave-one-out |
|---|---|---|---|---|---|---|---|---|
| 0 | one CZ factor c, one readout factor r | 2 | 0.0338 | 0.0097 | 0.0113 | none | baseline |  |
| 1 | executed-schedule idle padding | 2 | 0.0321 | 0.0096 | 0.0112 | 0.0433 | yes | not run |
| 1b | padding scaled by kappa | 3 | 0.0316 | 0.0096 | 0.0112 | 0.0515 | yes | not run |
| 2 | e01 and e10 per measured qubit | 42 | 0.0275 | 0.0097 | 0.0112 | 0.0437 | yes | not run |
| 3 | CZ factor per coupler | 16 | 0.0297 | 0.0097 | 0.0112 | 0.0417 | yes | not run |
| 4 | mid-circuit flip m | 3 | 0.0334 | 0.0098 | 0.0114 | 0.0342 | yes | not run |
| 5 (1b+2+3+4) | combination | 42 | 0.0242 | 0.0098 | 0.0113 | 0.0600 | yes | not run |

### 2026-10-12T055624.091217Z

40 independent outcomes.

| Rung | Change | Parameters | Held TV | Floor | p95 | Shuffled control | Beats rung 0 and control | Leave-one-out |
|---|---|---|---|---|---|---|---|---|
| 0 | one CZ factor c, one readout factor r | 2 | 0.0434 | 0.0071 | 0.0087 | none | baseline |  |
| 1 | executed-schedule idle padding | 2 | 0.0344 | 0.0070 | 0.0086 | 0.0499 | yes | not run |
| 1b | padding scaled by kappa | 3 | 0.0281 | 0.0070 | 0.0086 | 0.0625 | yes | not run |
| 2 | e01 and e10 per measured qubit | 6 | 0.0361 | 0.0072 | 0.0088 | 0.0533 | yes | not run |
| 3 | CZ factor per coupler | 5 | 0.0370 | 0.0070 | 0.0087 | 0.0467 | yes | not run |
| 4 | mid-circuit flip m | 3 | 0.0419 | 0.0071 | 0.0086 | 0.0417 | no | not run |
| 5 (1b+2+3) | combination | 14 | 0.0230 | 0.0070 | 0.0086 | 0.0774 | yes | not run |

### 2026-10-13T020454.599853Z

12 independent outcomes.

| Rung | Change | Parameters | Held TV | Floor | p95 | Shuffled control | Beats rung 0 and control | Leave-one-out |
|---|---|---|---|---|---|---|---|---|
| 0 | one CZ factor c, one readout factor r | 2 | 0.0222 | 0.0081 | 0.0114 | none | baseline |  |
| 1 | executed-schedule idle padding | 2 | 0.0122 | 0.0080 | 0.0113 | 0.0739 | yes | not run |
| 1b | padding scaled by kappa | 3 | 0.0068 | 0.0080 | 0.0113 | 0.1209 | yes | not run |
| 2 | e01 and e10 per measured qubit | 4 | 0.0175 | 0.0081 | 0.0113 | 0.0328 | yes | not run |
| 3 | CZ factor per coupler | 4 | 0.0103 | 0.0080 | 0.0114 | 0.0677 | yes | not run |
| 4 | mid-circuit flip m | 3 | 0.0222 | 0.0081 | 0.0114 | 0.0222 | no | not run |
| 5 (1b+2+3) | combination | 11 | 0.0066 | 0.0080 | 0.0114 | 0.1174 | yes | not run |

Unidentified groups keep rung 0 values: in rung 3 and the combination, the five groups of 152922 with one CZ replica.

## Transfer from 055624 to 020454

| Transferred term | Held TV on 020454 (rung 0: 0.0222) |
|---|---|
| coupler factors | 0.1115 (does not lower 0.0222) |
| idle scale | 0.0769 (does not lower 0.0222) |
| mid-circuit flip | 0.0267 (does not lower 0.0222) |
| readout on the shared qubit | 0.0230 (does not lower 0.0222) |

## Predictions and outcomes

| Prediction | Outcome |
|---|---|
| Rung 0 within 20 percent of 3.6, 7.1, 1.8 floors | 3.50, 6.12, 2.75: holds for the subjects, fails for the control |
| 152922 order 3, 2, 1b, 1, 4; nothing reaches the floor | order 2, 3, 1b, 1, 4: order fails (2 and 3 swap); no rung under p95: holds |
| 055624 order 1b, 3, 2, 1, 4 with kappa near 3; nothing reaches the floor | order 1b, 1, 2, 3, 4, kappa 1.94: order fails (1b first and 4 last hold); no rung under p95: holds |
| 020454 combination within 1.5 floors | 0.0066, 0.83 floors: holds |
| Rungs 2 and 3 beat controls on 055624; on 152922 rung 2 does, rung 3 not clearly | 055624 both beat; 152922 rung 2 0.0275 against 0.0437, rung 3 0.0297 against 0.0417: the rung 3 part fails |
| Idle scale transfers from 055624 to 020454, coupler factors do not | kappa 0.0769 (does not lower 0.0222); couplers 0.1115 (does not lower 0.0222): fails for kappa, holds for couplers |

## Deviations from the predictions file

- kappa and m step linearly (units 1.0 and 0.08 times the step), not in log factor.
- A branch sum within 1e-6 of 1 is rescaled: one channel conversion gave 1 - 2.9e-8 against a 1e-9 test.
- The combination fits the global parameters first, then the per-element factors.
- The run stops once after four rungs of 152922 on that branch sum and resumes with those rungs kept.
- The run is ended before the leave-one-member-out refits. The same `--out` command on this result file runs them.
  The script holds c and r at the full fit for rungs with per-element factors alone, which PREDICTIONS.md does not
  state.

## Replay

```sh
"$PYTHON" scripts/ghost_residual.py --check docs/evidence/ghost-error-residual/result.json
"$PYTHON" scripts/ghost_residual.py --self-test
```

On x86_64 `--check` passes: every retained distance agrees within 1e-9. `--self-test` exits 0.
