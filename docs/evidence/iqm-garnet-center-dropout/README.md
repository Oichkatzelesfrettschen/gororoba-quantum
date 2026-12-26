# Where the shots of the first Garnet star go wrong

The coupler check of 2026-12-25 left a log loss of 0.28 on e_1 + i e_10 and 0.15 on e_1 + i e_18 that its model of
couplers, waiting and readout does not hold ([case](../../../results/iqm/proposals/a5-kernel-link-check-garnet/CASE.md)).
This record traces that remainder in the two retained jobs. No new shots were taken.

`result.json` is written by [`scripts/iqm_center_dropout.py`](../../../scripts/iqm_center_dropout.py) `--fit`;
`--check` recomputes every figure from the stored parameters.

## Finding

Three terms beside the couplers describe most of the loss in the 64 coupler and star circuits. They lower the deviance from
19,592, the first registered model, to 6,309 at 939 degrees of freedom. The fit stays 6.7 times above the counting error, so the terms are a description and no
complete account. Each model reaches the same deviance from four starts.

| Term | Fitted |
|---|---|
| QB8, the center, loses beside a CZ | 0.034 with QB13, 0.018 with QB9, 0.004 with QB3 |
| Shots in which QB8 leaves its qubit levels early, and then reads 1 in 0.75 of them, before the readout error | 0.110 |
| Shots whose four qubits end at random | 0.043 |
| Loss per CZ left to the couplers QB13, QB3, QB9 | 0.010, 0.014, 0.013 (published 0.006, 0.008, 0.006) |

- **Couplers.** The check reported 0.034, 0.018 and 0.029 per CZ, a figure that held the quarter turns beside the gate. Part of it
  belongs to QB8.
- **Dropout.** Such a shot ignores the pulses on QB8 and dephases a neighbor at each CZ. The loss therefore does not grow with the
  train and strikes several qubits at once. The models without it leave 8,594 to 19,592.
- **Scrambled shots.** All three leaves are wrong with QB8 right in 299 shots of the circuits on basis states; the models without this
  term expect 75 to 108, and the revised model expects 368, too many. One share per circuit and a share per CZ fit nearly alike (6,309 and 6,376).
- **Time of the event: open.** QB8 reads 1 for 0 in 0.008 of the shots of the readout circuits, but those circuits put no pulse on QB8. The
  event can come with the first pulse or the first CZ. The measurement that heralds each shot can act only through these, since QB8 at rest reads right.

## Test 1, framed kernel circuits

[PREDICTION.md](PREDICTION.md) entered git (6e04b26d0) before the distributions of the 80 framed kernel circuits were scored. It names three earlier
models with a loss per center pulse and a dropout that always reads 1. Pearson sums, 20 circuits per cell:

| Cell | Couplers | Center pulses | Center dropout | Couplers to dropout | Pulses to dropout |
|---|---|---|---|---|---|
| e_1 + i e_18, check-a | 1131 | 1218 | 894 | 238 ± 47 | 324 ± 56 |
| e_1 + i e_18, check-b | 1139 | 1209 | 869 | 270 ± 68 | 340 ± 79 |
| e_1 + i e_10, check-a | 1043 | 813 | 761 | 282 ± 151 | 52 ± 127 |
| e_1 + i e_10, check-b | 1249 | 965 | 828 | 421 ± 175 | 137 ± 147 |

The dropout model has the lowest sum in each cell. By the registered rule of two errors it is the lowest on e_1 + i e_18 alone; on e_1 + i e_10 the test does
not order it against the pulse model. The predicted order also fails on e_1 + i e_18, where the pulse term alone raises the sum. The contrast of
these circuits was known before the prediction.

## Test 2, compiled kernel circuits

[PREDICTION-compiled.md](PREDICTION-compiled.md) entered git (8ce8e1b3b) before the 32 compiled kernel circuits were scored. Fall of the deviance from each
model to the revised one, eight circuits per cell; a positive number favors the revised model:

| From | e_1 + i e_18, check-a | check-b | e_1 + i e_10, check-a | check-b |
|---|---|---|---|---|
| no dropout, loss per CZ | 329 ± 79 | 318 ± 84 | 46 ± 77 | 45 ± 79 |
| no dropout, loss per pulse | 392 ± 95 | 384 ± 101 | −92 ± 59 | −70 ± 48 |
| no dropout, scrambled | 218 ± 43 | 196 ± 48 | 66 ± 79 | 64 ± 83 |
| loss per pulse, dropout, scrambled | 32 ± 12 | 33 ± 11 | −126 ± 30 | −108 ± 36 |
| no scrambled shots | 9 ± 5 | 12 ± 4 | −8 ± 3 | −7 ± 3 |

- On e_1 + i e_18 the dropout and the loss per CZ hold. The scrambled share holds in one job and is undecided in the other.
- On e_1 + i e_10 the first point fails, so the revised model is refused as an account of that operand. A loss of QB8 per pulse
  fits it better than a loss per CZ taken from the coupler circuits. The scrambled share is refused there by two errors in both jobs.

One set of values does not carry both operands. A model with both losses of QB8, per pulse and per CZ, was added after this test. The coupler
circuits give the pulse 0.003 and the deviance 6,305, so they ask for no loss per pulse; on the compiled circuits it stays behind the
pulse model on e_1 + i e_10 (213 and 207 against 148 and 154) and behind the revised one on e_1 + i e_18. The difference between the operands is therefore
not a choice between the two forms. The two jobs repeat the same circuits, and each compiled circuit runs twice in a job, so the errors are
too small if anything.

## What remains of the kernel's loss

The revised model leaves a log loss in the framed kernel contrast of −0.11 and −0.10 on e_1 + i e_18 and 0.11 and 0.14 on e_1 + i e_10, in
the two jobs. These lie within the registered bound of 0.15. They were read during the search and are exploratory. The gap between the operands is 0.21 to 0.23
here against 0.13 in the registered analysis, so the terms do not explain why the operands differ.

## Refused in this search

The checks were made on the same shots. The figures of the last are in `result.json`; the code of the others is not retained, so they are leads, and no claim rests on them.

- **Shots filed under a neighboring circuit.** The share explained by the circuits one or two places before or after is no larger than that of any other circuit.
- **A coherent exchange of |11> with the second excited state of QB8 at each CZ**, with free angles and phases from nine starts. It lowers the deviance of the coupler circuits to 8,654
  with 30 parameters, raises that of the framed e_1 + i e_10 circuits, and gives a correlation of 0.01 between the errors of two leaves where 0.07 to 0.10 is seen.
- **A dropout that builds up.** The revised model leans too little to 1 on the compiled circuits with 29 CZ (0.020 ± 0.003) and slightly too much on those with 9 (−0.008 ± 0.006). QB8 leaving
  from 1 at each CZ (0.024) and returning (0.17) lowers the deviance of the coupler circuits to 5,852 and keeps an early dropout of 0.094; without the early part it is 6,728 at best. On the
  compiled e_1 + i e_10 circuits it stays behind the pulse model (258 and 246 against 148 and 154), so it does not join the operands either.
- **Constant errors** of angle, phase, detuning, tilted axis and drive crosstalk. Seventeen parameters lower the sum by at most 4 percent.
- **Drift.** The wrong readings of QB8 scatter by 0.028 and 0.030 between circuits, at a counting error near 0.007, and the
  correlation between neighbors in time is −0.18 and −0.03, where 32 independent circuits per job allow about 0.35 at two errors. Equal kernel circuits agree between the jobs. The scatter therefore belongs to the pulses of each circuit and stays unexplained.

## Meaning for the kernel readings

A share of shots that is the same in all four selector circuits of an operand adds one offset to both signs. It cancels in their difference and
scales both contrasts alike, so the reading, a ratio of contrasts, does not move. The dropout and the scrambled share have this form as fitted. They still cost precision, since the
contrast falls. A share that differs between the circuits would move a reading; the scatter above shows that such terms exist, and this record does not bound them.

## Prior work

| Source | What it states | Bearing |
|---|---|---|
| Abdurakhimov et al., [arXiv:2408.12433](https://arxiv.org/abs/2408.12433) | Garnet plays a CZ as a flux pulse on the coupler, 20 to 40 ns, and rates it by interleaved randomized benchmarking | The published loss averages over random circuits; these trains repeat one star |
| Marxer et al., [arXiv:2508.16437](https://arxiv.org/abs/2508.16437) | A CZ through a tunable coupler leaks to the second excited state of the qubit with the higher frequency | A path by which QB8 leaves its qubit levels. The records name no frequencies, so whether QB8 is that qubit is open |
| Varbanov et al., [arXiv:2002.07119](https://arxiv.org/abs/2002.07119) | A leaked qubit turns the phase of its neighbor at each CZ | The dephased neighbor of the dropout |
| Miao et al., [arXiv:2211.04728](https://arxiv.org/abs/2211.04728) | Leakage builds up, spreads through CZ gates and makes correlated errors | Errors on several qubits in one shot |
| Haupt and Egger, [arXiv:2304.09297](https://arxiv.org/abs/2304.09297) | The two-state discriminator of their setup files the second excited state under 1 | A dropout that reads 1 more often than 0 |
| Wood and Gambetta, [arXiv:1704.03081](https://arxiv.org/abs/1704.03081) | Leakage and return rates, and a benchmark that reads them | The protocol for a direct measurement |
| Krinner et al., [arXiv:2005.05914](https://arxiv.org/abs/2005.05914) | Neighbors at rest change the phase of a CZ | An error that depends on the circuit, as the scatter does |
| Hellings et al., [arXiv:2503.04610](https://arxiv.org/abs/2503.04610) | Flux pulses distort on scales up to tens of microseconds | An error that depends on the pulses before it, as the scatter does |
| Rudinger et al., [arXiv:1810.05651](https://arxiv.org/abs/1810.05651) | Tests for errors that depend on context | The frame of the comparison |

The jobs return 0 or 1 alone, so no shot shows a third level. Leakage agrees with the dropout and is not shown.

## Next discriminating measurement

Short circuits on this star, heralded in 0 as the two jobs were, each read as it stands and again after a half turn on QB8. The half turn exchanges 0 and 1 and leaves a third
level where it is, so the share that keeps its reading in both members of a pair is outside the qubit levels or ignores its pulses. The readout error sets the floor; QB8 reads 1 for 0 in 0.008 of the shots.

| Circuit | Share that keeps its reading |
|---|---|
| no pulse before the half turn, no CZ | the floor, unless a single pulse on QB8 already fails |
| two quarter turns on QB8 that cancel, no CZ | about 0.11 if a pulse causes it, the floor if a CZ does |
| all qubits in 0, then 1, 2 and 4 CZ | about 0.11 from the first CZ on if the flux pulse causes it whatever the state |
| QB8 and one leaf in 1, then 1, 2 and 4 CZ | above the row before it if the exchange of \|11> causes it, growing with the count |
| the second row after a wait of 10 microseconds | less than without the wait if what the heralding measurement leaves behind spoils the first pulse |

A share below 0.03 in all of them refuses the dropout. The run needs its own case and approval.
