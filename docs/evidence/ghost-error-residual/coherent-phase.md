# One fixed phase on qubit 93

Exploratory. A reader of the fits saw the term on run 2026-10-12T055624 itself, so its score there proposes a mechanism
and confirms none. The one test on data not read before, the run of the day before, fails.

The combination of [README.md](README.md) leaves two members of that run far off: the two phase-estimation circuits without
feed-forward whose ideal law is even (s1 and s3, 0.124 and 0.112). Every term there is a stochastic channel. This page
adds one unitary term, RZ(phi) on physical qubit 93 before its last sx, with one phi for all 16 members, and refits the
whole combination at each phi. A population that stands at 1/2 moves with phi to first order, and one at 0 or 1 to second order, so the
other 14 members bound the size of phi and these two give its sign.

## Result

[phase.json](phase.json) (sha256 1b099c2c31106a1610b197832b23c4f7b19384cff68d7d1af08548ab5ecfc7ea) comes from
`scripts/ghost_phase.py`.

| phi (rad) | 055624: log-likelihood over phi = 0 | 055624: held TV | 055624: worst member | 020454: log-likelihood over phi = 0 | 020454: held TV |
|---|---|---|---|---|---|
| 0.35 | -623.2 | 0.0420 | 0.222 | | |
| 0 | 0 | 0.0245 | 0.124 | 0 | 0.0066 |
| -0.1 | 109.0 | 0.0210 | 0.095 | | |
| -0.2 | 191.5 | 0.0172 | 0.065 | | |
| -0.3 | 249.2 | 0.0132 | 0.034 | 3.5 | 0.0073 |
| -0.4 | 274.2 | 0.0099 | 0.023 | 3.9 | 0.0076 |
| -0.5 | 255.8 | 0.0148 | 0.043 | | |

- On 055624 the parabola through the three best angles has its maximum at -0.408 rad, with a standard error of 0.015
  from its curvature alone. The held TV falls from 0.0245 to 0.0099. The 95th percentile of the floor is 0.0086, so the run still misses it.
- The idle scale kappa falls from 2.16 to 1.44 and the factor on e10 of qubit 93 from its bound of 10 to 0.36. Those two
  terms had stood in for the phase, so their values in the combination are no device properties.
- 020454 does not resolve the phase: its log-likelihood changes by less than 4.

## Predictions

Each was written before its run and outside this repository.

| Prediction | Outcome |
|---|---|
| The maximum lies in -0.5 to -0.2, held TV at most 0.012 there, no member above 0.03 | holds: -0.408, 0.0099, 0.023 |
| phi = 0.35 stays at 0.022 or above | holds: 0.0420 |
| 020454 does not improve by more than 0.001 | holds: 0.0066 to 0.0076 |
| On 152922, with the retained parameters fixed, the four members that measure qubit 93 gain more than 10 in log-likelihood, with the maximum in -0.6 to -0.2 | fails: the best angle is -0.2 with a gain of 4.2, and -0.4 loses 5.3 |
| A phase in proportion to the delay (a static detuning of qubit 93) explains the same error | fails: held TV 0.0253 against 0.0230 for the combination without the flip; this run is not retained |

The first three ran on the combination without the flip and gave 0.0230 to 0.0098; the table above repeats them on the
combination that README.md selects.

The scan of 152922 (`scan` in phase.json) changes by 78 over -0.6 to 0, so those circuits see the phase. They were fitted
without it, which favors small angles. A constant -0.4 rad on this qubit over both days is disfavored. What remains is a phase
of that schedule or that hour. Frame phases of this size have a known source on these devices: fitted detunings of 5 to 60 kHz on
ibm_fez ([atlas_detuning_map](../atlas_detuning_map/README.md)) and an idle rotation of 1.13 rad in 4.4 us on ibm_kingston
([ghost-frequency](../ghost-frequency/README.md)).

## What would decide it

The two circuits without feed-forward, run again with the last rotation of qubit 93 set to four angles in steps of a
quarter turn, give the phase and the contrast at once, and a copy with an echo in the longest idle of qubit 93 tells a slow
detuning from a phase of the gates. Against the phase: a fitted angle within 0.1 rad of 0 on a day whose other terms match.
Such a run needs its own written case and approval.

## Replay

```sh
"$PYTHON" scripts/ghost_phase.py --check docs/evidence/ghost-error-residual/phase.json
```

`--check` recomputes each score at the retained parameters (gate core-787); it repeats no refit.
