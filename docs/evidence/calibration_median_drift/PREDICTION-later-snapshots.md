# Prediction: later snapshots drift like the first ones

Written before the medians and snapshots after 2026-10-16 were read for this question. [result.json](result.json) found, on 17
snapshots, that the signed median of a quantity moves little between snapshots while the typical qubit moves much. The
[history](../calibration/history/) now holds 58 snapshots, to 2026-12-31. The pairs scored here are those of consecutive snapshots of a
backend of which at least one is not in `result.json` and in which the quantity changed.

| | Claim, over those pairs | Refuted by |
|---|---|---|
| D1 | The signed median of T1 moves by at most 0.10 in at least 9 of 10 pairs | fewer pairs |
| D2 | The median absolute change of T1 lies between 0.10 and 0.30 in at least 8 of 10 pairs | fewer pairs |
| D3 | For T1, T2, assignment error and CZ error alike, the median absolute change is at least twice the size of the signed median in at least 8 of 10 pairs | fewer pairs in any one of the four |

D3 is the one that matters: a change common to the device would make the two sizes equal. Snapshots follow the days on which jobs
ran, so the time between two of them varies, and the pairs of a backend share a snapshot.
