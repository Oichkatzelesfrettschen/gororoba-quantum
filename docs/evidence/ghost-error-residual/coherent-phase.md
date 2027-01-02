# One fixed phase on qubit 93

Exploratory. A reader of the fits saw the term on run 2026-10-12T055624 itself, so its score there proposes a mechanism
and confirms none. The one test on a run that was not read for it, 2026-10-11T152922 of the day before, fails.

The combination of [README.md](README.md) leaves two members of 055624 far off: the two phase-estimation circuits without
feed-forward whose ideal law is even (s1 and s3, 0.133 and 0.110). Every term there is a stochastic channel. This page
adds one unitary term, RZ(phi) on physical qubit 93 before its last sx, with one phi for all 16 members, and refits the
whole combination at each phi. A population that stands at 1/2 moves with phi to first order, and one at 0 or 1 to second
order, so the other 14 members bound the size of phi and these two give its sign.

## Result

[phase.json](phase.json) (sha256 fa8c82869598c7a5bac058224e8ddcd5308135a00929b99e7105ed10960cdcae) comes from
`scripts/ghost_phase.py` on the third split of README.md.

| phi (rad) | 055624: log-likelihood over phi = 0 | 055624: held TV | 055624: worst member | 020454: log-likelihood over phi = 0 | 020454: held TV |
|---|---|---|---|---|---|
| 0.35 | -622.0 | 0.0382 | 0.233 | | |
| 0 | 0 | 0.0237 | 0.133 | 0 | 0.0092 |
| -0.1 | 108.1 | 0.0205 | 0.104 | | |
| -0.2 | 188.8 | 0.0168 | 0.074 | | |
| -0.3 | 238.9 | 0.0127 | 0.045 | 0.2 | 0.0086 |
| -0.4 | 253.3 | 0.0101 | 0.028 | -0.1 | 0.0088 |
| -0.5 | 222.8 | 0.0142 | 0.046 | | |

- On 055624 the parabola through the three best angles has its maximum at -0.382 rad, with a standard error of 0.015
  from its curvature alone. The first two splits give -0.408 and -0.365, so the error of the angle is nearer 0.03. The held
  TV falls from 0.0237 to 0.0101. The 95th percentile of the floor is 0.0085, so the run still misses it.
- The idle scale kappa falls from 1.88 to 1.25 and the factor on e10 of qubit 93 from its upper bound of 10 to its lower
  bound of 0.1. Those two terms had stood in for the phase, so their values in the combination are no device properties.
- The refits move one parameter at a time and can stop short of the maximum. On this run the shortfall at phi = 0 is 2.7
  (README.md, "The maximum"), against a gain of 253.
- 020454 does not resolve the phase: its log-likelihood changes by less than 1.

## Predictions

The first five rows were written before the run on the first split, outside this repository, so its history cannot show
their date. The others stand in [PREDICTIONS-second-split.md](PREDICTIONS-second-split.md) and
[PREDICTIONS-third-split.md](PREDICTIONS-third-split.md).

| Prediction | Outcome |
|---|---|
| The maximum on 055624 lies in -0.5 to -0.2, held TV at most 0.012 there, no member above 0.03 | first split: holds (-0.408, 0.0099, 0.023) |
| phi = 0.35 stays at 0.022 or above | first split: holds (0.0420) |
| 020454 does not improve by more than 0.001 | first split: holds (0.0066 to 0.0076) |
| On 152922, with the retained parameters fixed, the four members that measure qubit 93 gain more than 10 in log-likelihood, with the maximum in -0.6 to -0.2 | first split: fails (best at -0.2 with a gain of 4.2, and -0.4 loses 5.3) |
| A phase in proportion to the delay (a static detuning of qubit 93) explains the same error | fails in a trial run on the first split that left no record and no script, so it counts as a lead |
| Second split: the maximum lies in -0.46 to -0.36, and the held TV at -0.4 is at most 0.012 | holds by a narrow margin on both counts: -0.365 and 0.01199 |
| Second split: on 152922, -0.4 stays below the best angle by 5 or more | holds: by 24.8, with the best angle at -0.1 and a gain of 0.1 |
| Third split: the maximum lies in -0.46 to -0.31, and the held TV at -0.4 is at most 0.0135 | holds: -0.382 and 0.0101 |
| Third split: on 152922, -0.4 stays below the best angle by 5 or more | holds: by 18.7, with the best angle at -0.1 and a gain of 0.6 |

The scan of 152922 (`scan` in phase.json) changes by 101 over -0.6 to 0, so it can reject large negative angles; it
gives no evidence of a phase there. The fits were made without one, which favors small angles. A constant phase near
-0.4 rad on this qubit over both days is disfavored in all three splits. A phase of that schedule or that hour is a hypothesis
without a test. Frame phases of this size have a known source on these
devices: fitted detunings of 5 to 60 kHz on ibm_fez ([atlas_detuning_map](../atlas_detuning_map/README.md)) and an idle
rotation of 1.13 rad in 4.4 us on ibm_kingston ([ghost-frequency](../ghost-frequency/README.md)).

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
