# Prediction: the history of a qubit predicts its next T1 better than its latest value

Written before [history_or_latest.py](history_or_latest.py) ran. It was prompted by the table of
[later-snapshots.json](later-snapshots.json): the typical qubit changes its T1 by 0.17 to 0.24 between two snapshots, 7 hours apart or
39 days. That reading is exploratory. The errors of the two predictors below were not computed before.

Two pictures give different answers. In a **redraw** each calibration reads a value scattered about a level that belongs to the
qubit; the latest value then carries its own scatter, and the median of the earlier ones less of it. In a **walk** the changes add
up, and the latest value is the best guess.

For each qubit the series holds its values at successive snapshots, a repeated value counted once. At each snapshot that follows at
least four values, the error of a predictor is the size of the log ratio of the new value to the predicted one. L predicts the latest
value, H the median of all earlier ones. The qubits are those that the policy admits at that snapshot and that changed.

| | Claim for ibm_kingston | Refuted by |
|---|---|---|
| H1 | For T1 the median error of H is below that of L at 8 of 10 snapshots or more | fewer |
| H2 | For T1 the error of H over that of L, pooled over snapshots and qubits, lies between 0.65 and 0.90 | a ratio outside; at 1 or above the walk is the better picture |
| H3 | For T2 the pooled ratio is below 1 | 1 or above |

For Gaussian scatter a redraw gives sqrt((1 + 1.57 / n) / 2), 0.84 at n = 4 and 0.71 for many values. **Control:** the same code on the
running sums of each qubit's log values about their mean, which is a walk, must give a pooled ratio above 1. If it does not, the
test is void. ibm_fez is reported beside it and decides nothing, since it has few snapshots.
