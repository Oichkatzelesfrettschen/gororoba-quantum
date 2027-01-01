# A short rest turns 151 back again; the turn is gone with a cz of 152 between, and depends on more than one rest

**Verdict by the rule fixed before the run: 151 with 138 "tips", so none of its parts is named.** One of the five readings along z that the rule checks, with 138 in 0, is 0.208 with an error of 0.016, over the bound of 0.2. The [case](../../../docs/evidence/kingston-cz-short-rests/case.md) asked what shape the swing back of the [last job](../2027-01-01T015934.681689Z/RESULT.md) has, whether it sits in the qubit or in the gate, and whether a gate knows only the rest just before it. One job, 608 circuits of 1,024 shots, 27 s charged, sent once on the owner's approval of 2027-01-01T19:57Z.

Everything below was read after that verdict ([after.json](../../../docs/evidence/kingston-cz-short-rests/after.json)) and is exploratory.

- **The swing is there again,** nearly rad for rad.
- **It is one smooth curve** from 2 to 17 dt, most of it over by 4 to 5 dt and deepest at 6 to 8.
- **With a cz of 152 behind the rest** and the next cz with 138 always 657 dt after the last, the swing is gone: 0.05 +- 0.05 of the dip is left and 0.00 +- 0.03 of the return.
- **Not expected: more than the rest just before a gate counts.** Short rests that alternate with long ones give half of what they give in a row, 0.49 +- 0.05 where 1 was forecast. A remainder of each cz that decays with one life, fitted to the other circuits, says 0.46.

## What a rest adds

G(R) in rad over seven cz, against seven in a row; errors 0.035, and 0.038 at 310 dt with 138 in 1; 1 dt is 4 ns.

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

| | Value | If any next gate ends what turns the qubit | If only the next cz with 138 does |
|---|---:|---:|---:|
| dip, 0 to 8 dt | 0.05 +- 0.05 | 1 | 0 |
| return, 8 to 310 dt | 0.00 +- 0.03 | 1 | 0 |

The six pairs of passes give 0.00 to 0.10 and -0.02 to 0.02. So a phase that any next gate ends, or a disturbed coupler to 152, does not make the main part. Four readings stay open:

- The next cz with 138 turns by another angle when it follows closely.
- A shift of 151 runs on through the cz with 152 and ends with the next cz with 138. Pulses see only -0.13 and -0.12 rad of phase between 4 and 12 dt, as in the last job, against a dip of -0.69 and -0.60. So most of it would have to fall within the first 4 dt.
- A row of close cz with 138 builds up something that turns the qubit in the rests. "Other" has no such row.
- The cz with 152 itself wipes out what the cz with 138 leaves. No circuit has the long time between two cz with 138 without it.

## How far back the turn depends

"Pairs" plays rests of 8, 310, 8, 310, 8, 310 dt where "plain" plays 8 six times. Were the rest just before a gate all that counts, three short rests would give half the swing of six. They give a quarter:

| 138 in | swing of six | of three | near |
|---|---:|---:|---:|
| 0 | -1.22 | -0.33 | 0.53 |
| 1 | -0.89 | -0.20 | 0.44 |

1 lies eleven errors away, and the six pairs of passes give 0.47 to 0.51. Loss of coherence is no cause: it shortens the mean and does not turn it, the match without cz waits equally long, and 138 in 0 shows the same. With 138 in 1, it had fallen to 0 in 7 to 15 percent of the shots by the readout, so those readings mix in a little of the other state; 0.53 with 138 in 0 is free of that.

**One remainder explains the return and this number, and not the dip.** Let every cz with 138 leave a remainder that turns the later ones and decays with one life. Fitted to plain from 8 dt on alone, the life is 81 dt, 0.32 us, with a chi squared of 27.5 for 15 degrees of freedom, so the curve is met roughly. It then says 0.46 for "pairs", which the fit never saw. From 0 to 8 dt the same remainder would turn the qubit the other way, so the dip needs a second cause. Two things stay open: whether a gate also depends on the rest behind it, which would read alike, and whether a tail of the coupler pulse reaches the next gates. [Li et al. 2024](https://arxiv.org/abs/2410.15041) measure such a distortion of coupler pulses on another device and correct it.

## Why the verdict was withheld

For the reading that tipped, relaxation may be enough; the job does not prove it. Carried on from plain by a line in time, z at the 17.1 us of "other" would be 0.18 +- 0.04 with 138 in 0 and 0.20 +- 0.04 in 1, a life of 151 near 110 us where the calibration said 279. Read were 0.208 and 0.142. The two readings differ by 0.065 +- 0.023, which relaxation of 151 cannot do, and a tilt by the cz with 152 could. No circuit reads z without cz and without pulses, so the two stay unparted.

**What pulses add along z.** The last job left open why z lifts with two pulses at once. Without any cz with 138 they lift it too, by 0.01 to 0.10 over plain at all four centers and in both states. With seven cz they lift it by 0.05 to 0.15 with the neighbor in 0 and not at all with it in 1, -0.01 to -0.06. That is what a small tilt of each pair gives: it adds up, unless each cz turns the qubit by half a turn in between. So the pulses make the lift, not the cz.

**The neighbors lost their state.** Two stars are void for it. 118 kept its 1 in 0.86 of the shots after the 1.3 us of the shortest wait without cz, 0.69 after 9 us and 0.59 after 17; that is no single life, and far from the calibrated 218 us. 66 kept 0.76 after 17 us.

## The predictions

| Prediction | Outcome |
|---|---|
| 1. The swing is there again at 8 dt in both states (0.75) | withheld, which had 0.1; both bounds are met in the table |
| 2. A slow curve (0.7) | in the table, yes |
| 3. The front is over by 2 to 5 dt in a state (0.55) | in the table, yes: 4 and 5 |
| 4. The dip in the gate (0.55) | in the table, yes |
| 5. The return in the gate (0.5) | in the table, yes |
| 6. Last rest (0.65) | in the table, no: longer memory |
| The lift of pulsed circuits stays without the cz, above 0.08 with 138 in 0 (0.5) | yes, 0.14 |
| 53 and 67 stay under 0.2 rad at every rest (0.7) | yes, 0.11 and 0.13 at the most; 67 is void |

## What it changes

- **151-138:** no advice for a compiler, since the verdict is withheld. If the reading holds, no single angle belongs to "a cz behind a rest of R" there.
- **The next case** reads z without the cz and without pulses at every length it uses, and bounds the difference. A floor on the calibrated T1 did not hold for the 17 us of this one.

**Open.** What makes the dip of the first 8 dt; how many gates back the turn depends, which rows of 2, 3 and 4 cz would show; whether the cz with 152 or the long time takes the swing away, which a gap of 657 dt without it would show; whether z rises by relaxation or by a tilt.

## Checks and limits

- The check passes on the submitted record. The rule and [after.py](../../../docs/evidence/kingston-cz-short-rests/after.py) recompute their files with `--check`.
- The planted angle came back within 0.031 rad at all four centers, the share of right readings moved by at most 0.010 between passes, and no watched quantity at 151 by more than 0.082 rad between pairs of passes, against 0.4.
- After the run the rule was changed for speed; it writes the same bytes, for the run and for the simulation.
- One job, one calibration, one coupler with the effect. 53 with 52 reads "not reproduced", as it had no swing before. 109 with 118 is void; a rest of 17 dt adds 0.52 and 0.29 rad there, as in the last job (0.51 and 0.27), and "other" shows none of it.
- Two outside readers recomputed the numbers from the counts with code of their own. The [record](../../../docs/archive/reviews/kingston-cz-short-rests-case/README.md) lists what they changed; the first text called the reading along z relaxation alone.
