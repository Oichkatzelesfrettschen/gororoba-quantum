# Prediction: the share of shots kept by the herald flags the scatter between circuits on Garnet

Written on 2026-12-27 before the runs named below were read for this question.

## Where it comes from

The run `2026-12-27T043837Z-garnet-qb8-level-check-garnet-levels` played every circuit in four copies. Copies of one star circuit differ by far more than their shots allow, and the copies of which the herald kept fewest shots read worst on QB3 and QB9. This was seen after the run was read. The coupler check of 2026-12-25 saw the wrong readings of QB8 scatter by 0.028 and 0.030 between circuits, which ran once each, and left the cause open.

## Claim

The scatter follows the moment and not the circuit. The herald stands before the circuit, so a circuit cannot set the share of shots that it keeps. If a low share goes with wrong readings, something that lasts about as long as a circuit's shots spoils both the reset and the circuit.

## Test

Runs `2026-12-25T183454Z` (check-a) and `2026-12-25T183907Z` (check-b) of the coupler check, all circuits with a definite noiseless outcome. For each circuit take the share h of shots that the herald kept and the share e of wrong readings on each of QB13, QB3, QB8 and QB9. Circuits that differ in the last number of their name alone form a group; groups of one are left out. Subtract the mean of the group from h and from e, and correlate over all circuits of a run. The p-value comes from 10,000 permutations of h within the groups, one-sided.

1. The mean wrong share of QB3 and QB9 falls with h: correlation at most −0.4 in both runs, and p below 0.01 with both runs pooled.
2. The wrong share of QB8 falls with h: pooled correlation below 0, p below 0.05.
3. A line in h takes away at least 0.25 of the variance of e on QB8 beyond the shots.

## What counts against it

A pooled correlation of QB3 and QB9 above −0.2, or p above 0.05, refutes the claim for the coupler check. If 1 holds and 2 or 3 fails, the herald flags a disturbance that does not carry the scatter of QB8, and the question of that record stays open.
