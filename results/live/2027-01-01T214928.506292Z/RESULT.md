# What turns 151 back after a short rest: close cz with 138, and more than the last of them

**Verdict by the rule fixed before the run: 151 with 138 "tips", so none of its parts is named.** One of the five readings along z that the rule checks, with 138 in 0, is 0.208, over the bound of 0.2, with an error of 0.016. The [case](../../../docs/evidence/kingston-cz-short-rests/case.md) asked what shape the swing back of the [last job](../2027-01-01T015934.681689Z/RESULT.md) has, whether it sits in the qubit or in the gate, and whether a gate knows only the rest just before it. One job, 608 circuits of 1,024 shots, 27 s charged, sent once on the owner's approval of 2027-01-01T19:57Z.

The reading that withheld the verdict is what relaxation gives, and no tilt by the cz. Everything below was read after that verdict ([after.json](../../../docs/evidence/kingston-cz-short-rests/after.json)) and is exploratory.

- **The swing is there again,** nearly rad for rad.
- **It is one smooth curve** from 2 to 17 dt, most of it over by 4 to 5 dt and deepest at 6 to 8.
- **It needs two cz with 138 close to each other.** With a cz of another coupler behind the rest, and the next cz with 138 always 657 dt later, the swing is gone: 0.05 +- 0.05 of the dip is left and 0.00 +- 0.03 of the return.
- **Not expected: the gate knows more than the rest just before it.** Short rests that alternate with long ones give half of what they give in a row, 0.49 +- 0.05 where 1 was forecast.

## What a rest adds

G(R) in rad over seven cz, against seven in a row; errors 0.035; 1 dt is 4 ns.

| Rest, dt | 138 in 0 | last job | 138 in 1 | last job |
|---:|---:|---:|---:|---:|
| 2 | -0.47 | | -0.34 | |
| 3 | -0.52 | | -0.43 | |
| 4 | -0.61 | | -0.47 | |
| 5 | -0.67 | | -0.51 | |
| 6 | -0.72 | | -0.53 | |
| 7 | -0.69 | | -0.55 | |
| 8 | -0.69 | -0.71 | -0.60 | -0.53 |
| 9 | -0.67 | | -0.53 | |
| 10 | -0.69 | | -0.52 | |
| 11 | -0.67 | | -0.53 | |
| 12 | -0.66 | | -0.52 | |
| 14 | -0.58 | | -0.45 | |
| 17 | -0.55 | -0.51 | -0.42 | -0.47 |
| 24 | -0.38 | | -0.29 | |
| 34 | -0.13 | -0.12 | -0.13 | -0.13 |
| 310 | 0.53 | 0.47 | 0.29 | 0.24 |

A quartic meets the rests from 2 to 17 dt with a chi squared of 10.9 for both states, against a bound of 39 and 6 to 18 in the simulation. Ripples of 0.01 rad for each rest would not show.

## Where the swing sits

| | Value | If the qubit turns in the rest | If only the next cz with 138 brings it out |
|---|---:|---:|---:|
| dip, 0 to 8 dt | 0.05 +- 0.05 | 1 | 0 |
| return, 8 to 310 dt | 0.00 +- 0.03 | 1 | 0 |

The six pairs of passes give -0.00 to 0.10 and -0.02 to 0.02. Pulses see -0.13 and -0.12 rad of phase between 4 and 12 dt, as in the last job (-0.14 and -0.11), against a dip of -0.69 and -0.60. So this refutes a phase that any next gate ends, and a disturbed coupler to 152, as the main cause. A shift of 151 that lives through the cz with 152 and ends with the next cz with 138 stays possible for what falls within the first 4 dt.

## How far back a gate knows

"Pairs" plays rests of 8, 310, 8, 310, 8, 310 dt where "plain" plays 8 six times. Were the rest just before a gate all that counts, three short rests would give half the swing of six. They give a quarter:

| 138 in | swing of six | of three | one short rest behind a long one | one behind a short one |
|---|---:|---:|---:|---:|
| 0 | -1.22 | -0.33 | -0.11 | -0.22 |
| 1 | -0.89 | -0.20 | -0.07 | -0.17 |

The ratio "near" is 0.53 and 0.44 in the two states and 0.47 to 0.51 in the six pairs of passes; 1 lies eleven errors away. The last two columns assume that the first short rest of a row counts as one behind a long one. The job does not tell whether a short rest counts less behind a long one, or the long rest behind a short one takes a part back. Either way the turn of a cz with 138 depends on at least the last two rests. A remainder that close pulses pile up on the coupler would do that, as [Li et al. 2024](https://arxiv.org/abs/2410.15041) describe for another device; it is a guess here.

## Why the verdict was withheld

z rises in the circuits without any cz with 138 as well: 0.138 after 9.4 us with 138 in 0 and in 1. A line through those and the short circuits gives 151 a life of about 90 us in this job, where the calibration of the day said 279. Carried on to the 17.7 us of "other" it gives 0.21 +- 0.03; read were 0.208 and 0.142. The check before the send asked for 160 us and passed on the calibrated value.

The same loss took two other stars. 118 kept its 1 in 0.53 of the shots after 17.7 us, which means about 30 us against the calibrated 218, and 66 in 0.74. Both stars are void.

## The predictions

| Prediction | Outcome |
|---|---|
| 1. The swing is there again at 8 dt in both states (0.75) | withheld, which had 0.1; both bounds are met in the table |
| 2. A slow curve (0.7) | in the table, yes |
| 3. The front is over by 2 to 5 dt in a state (0.55) | in the table, yes: 4 and 5 |
| 4. The dip in the gate (0.55) | in the table, yes |
| 5. The return in the gate (0.5) | in the table, yes |
| 6. Last rest (0.65) | in the table, no: longer memory |
| The lift of pulsed circuits stays without the cz, above 0.08 with 138 in 0 (0.5) | yes, 0.14; most of it is relaxation |
| 53 and 67 stay under 0.2 rad at every rest (0.7) | yes, 0.11 and 0.13 at the most; 67 is void |

## What it changes

- **For a compiler at 151-138:** no single angle for "a cz behind a rest of R" exists. The angle depends on at least two rests. Where the cz with 138 stand 657 dt apart, with a cz of another coupler between, the place of that other gate does not matter.
- **For the next job:** a floor on the calibrated T1 protects no circuit of 17 us. A reading along z without the cz in the same length does.

**Open.** How many gates back the memory goes; which of two neighboring gates turns; whether it is the coupler that remembers.

## Checks and limits

- The check passes on the submitted record. The rule and [after.py](../../../docs/evidence/kingston-cz-short-rests/after.py) recompute their files with `--check`.
- The planted angle came back within 0.032 rad at all four centers, the share of right readings moved by at most 0.010 between passes, and no watched quantity at 151 by more than 0.083 rad between pairs of passes, against 0.4.
- One job, one calibration, one coupler with the effect. 53 with 52 reads "not reproduced", as it had no swing before.
