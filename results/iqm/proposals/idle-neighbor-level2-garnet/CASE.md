# Does a gate send QB8 to level 2 through a neighbor that only waits?

Status: proposal. No job is approved. The job waits for the owner's approval of the digest of `cases.json`.

## Where the question comes from

After gates of QB8 with QB13, QB8 and the waiting leaf QB9 read wrong together in 0.0044 of the shots when QB8 should end in 0 and hardly when it should end in 1 ([record](../../../../docs/evidence/iqm-garnet-idle-leaf/README.md)). Level 2 explains it: 11 of QB8 and QB9 turns to 2 and 0, and the last pulse moves 0 and 1 alone. A last pulse that fails when QB9 fell explains it as well. The retained shots play one half turn or none and cannot part the two.

It matters for every circuit in which a neighbor of a working qubit waits in 1.

## Design

One job of 96 circuits, 5,500 shots each, in three blocks, the second reversed (`scripts/iqm_idle_neighbor_case.py`). Two stars play at the same time: QB13, QB3, QB8, QB9 around QB8, and QB15, QB17, QB16, QB20 around QB16. All four qubits go to 1, the center plays one CZ with one leaf, the leaves return to 0, and the center is read in four ways:

| Reading | Pulses on the center | Level 2 while the leaf fell | A pulse that fails while the leaf fell |
|---|---|---|---|
| stay | none | right | right |
| flip | half turn 01 | wrong | wrong |
| twice | two half turns 01 | right | **wrong** |
| second | half turn 12, then 01 | **wrong** | right |

17 of the 32 circuits of a block play this. The others wait in place of the gate (6), play four gates (3), or change one setting before the gate: the leaf of the gate in 0, the third leaf in 0, the center in 0 (2 each). They carry no verdict.

## Rule, for each star

C is the covariance of the errors of the center and of the waiting leaf in a circuit. Its error is the largest of the shot error, the spread within the cell and the mean spread of all cells.

1. **Void** if the turn 12 moves less than 0.65, or if second and twice part by more than 3 errors after a wait without a gate.
2. **The pattern does not recur** if flip less stay is below 3 errors.
3. **Level 2** if second less twice is above 0 by 3 errors; **a pulse that fails** if it is below 0 by 3 errors.
4. Undecided otherwise.

## Prediction

**On QB8: level 2.** Second less twice is then (2 m − 1) times flip less stay, with m the share that the turn 12 moves; m was 0.78 on 2026-12-27, which gives 0.56. A pulse that fails gives −1 times.

**What counts against it.** The verdict "a pulse that fails". If the pattern does not recur, the retained gap was a matter of its day or calibration set.

QB16 carries no prediction.

## Power

Share of 400 simulated jobs with the planted verdict, at m = 0.78:

| Planted | Quiet | Shared errors that vary by 0.0015 between circuits |
|---|---:|---:|
| level 2, 0.006 of the shots | 1.00 | 0.99 |
| level 2, 0.004 of the shots | 0.98 | 0.75 |
| level 2, 0.002 of the shots | 0.47 | 0.07 |
| a pulse that fails, 0.006 of the shots | 1.00 | 1.00 |
| a pulse that fails, 0.004 of the shots | 1.00 | 0.97 |
| a pulse that fails, 0.002 of the shots | 0.86 | 0.34 |

No simulated job named the other cause. Without a cause at most 0.0025 of the jobs get as far as "undecided" and none a cause.

## Limits

- **If both causes act, the sign names the larger one**, weighted by 0.56 for level 2. The size against the expectation then shows a mixture.
- A turn 12 that fails when the leaf fell, with a sound turn 01, would read as level 2 in second. It leaves flip right, so the pattern would not recur.
- The verdict is one day, one calibration set and one gate leaf for each star.
- Whether the leaf fell because the center rose or for another reason is not observed; the two errors come together, and that is all.
- With the waiting leaf in 0 the pattern cannot show, since a leaf in 0 has nothing to lose. The job does not test that remedy.

## Cost and guards

- Expected 7.8 s of runtime or 4.5 credits, ceiling 8 of the 10 credits that expire on 2027-01-01T00:00Z.
- The builder refuses a set in which a center reads with a contrast below 0.80 or a leaf below 0.85, or in which a center has no turn 12. On the present set QB8 has 0.83.
- The free mock has no turn 12 and refuses these circuits. The path ran with that pulse on 2026-12-27.
- One submission. No repeat without a new approval.
