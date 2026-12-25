# Loss on the center qubit of the first Garnet star

The coupler check of 2026-12-25 left a log loss of 0.28 on e_1 + i e_10 and 0.15 on e_1 + i e_18 that its model of
couplers, waiting and readout does not hold ([case](../../../results/iqm/proposals/a5-kernel-link-check-garnet/CASE.md)).
This record traces that remainder in the two retained jobs. No new shots were taken.

`result.json` is written by [`scripts/iqm_center_dropout.py`](../../../scripts/iqm_center_dropout.py) `--fit`;
`--check` recomputes every figure from the stored parameters.

## Finding

The extra loss sits on QB8, the center of the star and the qubit that carries the answer of a kernel circuit. Two terms
on it, fitted to the 64 coupler and star circuits alone, lower their Pearson sum from 26,481 to 16,259 (940 degrees of
freedom):

| Term | Fitted | Published or measured apart |
|---|---|---|
| Loss of QB8 per quarter turn | 0.010 | 0.00105 |
| Share of shots in which QB8 drops out early | 0.07 (0.10 with leakage per CZ) | 0.007 of the readout circuits read 1 for 0 |
| Loss per CZ, three couplers | 0.014 to 0.015 (0.008 to 0.009 with leakage per CZ) | 0.006 to 0.008 |

- **Pulses.** Each CZ of every circuit has about two quarter turns of QB8 beside it. A loss of 0.010 per turn and a loss
  of QB8 of 0.02 per CZ therefore fit alike, and the data do not separate them. The check reported 0.018 to 0.034 per
  CZ for the couplers; a large part of that belongs to QB8 beside the gate, not to the coupler.
- **Dropout.** In the model a dropped QB8 reads 1, ignores its pulses, and leaves a neighbor dephased by each CZ. That
  gives the marks of the loss: it does not grow with the train, strikes several qubits in one shot, and leans to the
  outcome 1. The event comes after the start of the circuit, since the readout circuits, which hold at most one half
  turn per qubit and no CZ, do not show it. The jobs do not place it closer in time.

## Held-out test

[PREDICTION.md](PREDICTION.md) entered git (6e04b26d0) before the outcome distributions of the 80 framed kernel
circuits were scored. Pearson sums at the parameters of the probes, 20 circuits per cell:

| Cell | Couplers | Center pulses | Center dropout | Fall by the pulses | Fall by the dropout |
|---|---|---|---|---|---|
| e_1 + i e_18, check-a | 1131 | 1218 | 894 | −87 ± 16 | 324 ± 56 |
| e_1 + i e_18, check-b | 1139 | 1209 | 869 | −70 ± 16 | 340 ± 79 |
| e_1 + i e_10, check-a | 1043 | 813 | 761 | 230 ± 41 | 52 ± 127 |
| e_1 + i e_10, check-b | 1249 | 965 | 828 | 284 ± 38 | 137 ± 147 |

- The dropout model has the lowest sum in all four cells, so it is not refused.
- The predicted order fails in part: on e_1 + i e_18 the pulse term alone raises the sum.
- On e_1 + i e_10 the step from pulses to dropout lies within its error, so that operand does not tell the two apart.

The errors are the spread between circuits times the root of their number, which is what the announced bootstrap
estimates. The two jobs hold the same circuits and are no independent tests.

## What remains of the kernel's loss

The contrast of the kernel circuits was read for many models during the search, so these figures are exploratory. The
log loss that the model leaves is −0.15 and −0.14 on e_1 + i e_18 and 0.10 and 0.13 on e_1 + i e_10 (with leakage −0.05,
−0.04, 0.10 and 0.13). All lie within the registered bound of 0.15. The negative sign says that the model takes too much
from e_1 + i e_18. The gap between the operands, 0.13 in the registered analysis, is 0.25 here and 0.15 with leakage, so the
terms move the common loss and do not explain why the operands differ.

## Open

- **Scatter between circuits.** The wrong readings of QB8 scatter by 0.032 and 0.037 from circuit to circuit at a counting
  error near 0.007. They follow neither the order of play (neighbor correlation −0.13 and −0.15) nor chance, since equal
  circuits agree, so they belong to the pulses of the circuit. Constant errors of angle, phase, detuning, tilted axis and
  drive crosstalk from the leaves, added in an unretained search, lowered the sum of the probes by at most 4 percent, and
  none of them lowered the sum of the kernel circuits on both operands by more than 1 percent.
- **Cause of the dropout.** The model is a description. A leak out of |11> alone, also when concentrated on the first CZ
  gates, fitted worse in that search.

## Meaning for the kernel readings

A dropped QB8 reads 1 in both signs of a circuit pair. Its share cancels in their difference, which every reading is a ratio
of. The dropout lowers the contrast and does not move a reading; the A_5 results stand on the same footing as before.

## Prior work

| Source | What it states | Bearing |
|---|---|---|
| Abdurakhimov et al., [arXiv:2408.12433](https://arxiv.org/abs/2408.12433) | Garnet plays a CZ as a flux pulse on the coupler, 20 to 40 ns, and rates it by interleaved randomized benchmarking | The published loss averages over random circuits; these trains repeat one star |
| IQM, [arXiv:2508.16437](https://arxiv.org/abs/2508.16437) | A CZ through a tunable coupler leaks to the second excited state of the qubit with the higher frequency | One qubit of a pair takes the leak. The records name no frequencies, so whether QB8 is that qubit is open |
| Varbanov et al., [arXiv:2002.07119](https://arxiv.org/abs/2002.07119) | A leaked qubit turns the phase of its neighbor at each CZ | The dephased neighbor of the dropout model |
| Miao et al., [arXiv:2211.04728](https://arxiv.org/abs/2211.04728) | Leakage builds up, spreads through CZ gates and makes correlated errors | Errors on several qubits in one shot |
| [arXiv:2304.09297](https://arxiv.org/abs/2304.09297) | A two-state discriminator files the second excited state under 1 | The lean to 1 |
| Wood and Gambetta, [arXiv:1704.03081](https://arxiv.org/abs/1704.03081) | Leakage and return rates, and a benchmark that reads them | The protocol for a direct measurement |
| Krinner et al., [arXiv:2005.05914](https://arxiv.org/abs/2005.05914) | Neighbors at rest change the phase of a CZ | A coherent error that depends on the circuit, as the scatter does |
| [arXiv:2503.04610](https://arxiv.org/abs/2503.04610) | Flux pulses distort on scales up to tens of microseconds | A frequency error that depends on the pulses before it, as the scatter does |
| Rudinger et al., [arXiv:1810.05651](https://arxiv.org/abs/1810.05651) | Tests for errors that depend on context | The frame of the comparison |

Leakage agrees with the marks. The jobs return 0 or 1 alone, so no shot shows the third level.

## Next discriminating measurement

Trains of 0, 1, 2 and 4 CZ gates with all four qubits in 0, on each coupler, with and without a wait of 1 microsecond before the first gate, and
the same with QB8 as a leaf of a neighboring star. An early dropout of QB8 predicts that it reads 1 in 0.07 to 0.10 of the shots after
the first CZ and hardly more after the fourth. A share below 0.03 after one CZ refuses it. A share that falls with the wait points to the
measurement that heralds each shot, which every one of these jobs used. The run needs its own case and approval.
