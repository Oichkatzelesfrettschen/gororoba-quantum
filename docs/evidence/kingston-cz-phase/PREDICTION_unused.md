# Readings of the job of 2026-12-29T20:59Z that the rule did not use

Written before these quantities were computed. The job itself had been read, with the turn and the length of the mean after 4 and
16 cz and the size of the wait correction seen for every coupler, so the first two readings below are not blind.

| Reading | Prediction | Counts against it |
|---|---|---|
| Length of the mean after 16 cz over that after 4 | 151-138 loses no more than the other eight couplers: its ratio lies within their range | a ratio below the least of the others by more than 3 errors |
| Turn during the wait, per center, and its change with each neighbor in 1 | an offset of at most 30 kHz at each center and at most 10 kHz by a neighbor at rest | a larger one by more than 3 errors |
| Neighbors that take no part in the gate, prepared in 0 | they read 1 as often after 16 cz as after none | a rise by more than 0.01 and more than 4 errors |
| Shots dropped since the neighbor of the gate reads wrong | their share does not rise from 0 to 16 cz by more than 0.01 | a larger rise by more than 4 errors |
| Order in the job | residuals of the same quantity show no trend with the place in the job | a rank correlation that fewer than 1 in 100 shuffles reach |

Five readings on nine couplers make chance findings likely: a single one between 2 and 3 errors counts as none.

## Added later on 2026-12-29: a part of each gate and a part that comes once

Another session of the owner proposed to split every reading into b n + a, with b = (r16 - r4)/12 and a = (4 r4 - r16)/3 for a
reading r that is 0 without a cz. For identical gates on a qubit apart from all else a phase has a = 0. The phases at 4 and 16 and the lengths
had been read by then; their split is arithmetic. A miscount of whole turns moves a by 2 pi/3 and nothing less.

| Reading | Prediction, before it was computed | Counts against it |
|---|---|---|
| Loss that comes once, from the logarithm of the length | not larger at 151-138 than at the other couplers, by 3 errors | larger |
| Dropped shots that come once, neighbor in 1 | zero within 3 errors at every coupler, since a decay grows with time | more than 3 errors |
| Center phase of the dropped shots against the kept ones after 16 cz | neighbor in 0: as the kept, since they are misread. Neighbor in 1: no test, too few shots | a difference of more than 3 errors |
| Whole turns at 151-138 | no count of whole turns brings a to zero in either state of 138 | one that does, within 3 errors |

## Added on 2026-12-30: the order of the shots

A reader of the next case asked whether the shot before leaves something behind that turns the center at the first gates. The raw shots of
each circuit are kept in order, and no reading had used the order. The machine resets the qubits before each shot, and 20 us
pass between shots.

| Reading | Prediction, before it was computed | Counts against it |
|---|---|---|
| Center phase at 151-138 after 4 and after 16 cz, split by what 151 read in the shot before | the same within 3 errors of the difference | more, in both states of 138 |
| The same, split by what any of the nine other qubits of the stars read in the shot before | no difference above 4 errors among all splits | one above |
| The same, first half of the shots against the second | the same within 3 errors | more |
| Length of the center in the two halves | the same within 3 errors | more |

All four held ([shots.json](shots.json)). Splits with fewer than 100 kept shots on a side are left out, which leaves five of the ten qubits.
The timing that the same script reads had no prediction.
